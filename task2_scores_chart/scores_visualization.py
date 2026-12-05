import json
import os
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
import matplotlib.pyplot as plt
import requests

# Replace with an external REST API URL if you have one; if left empty,
# the script serves sample_scores.json over a local HTTP endpoint for testing.
EXTERNAL_API_URL = ""
SAMPLE_JSON_PATH = os.path.join(os.path.dirname(__file__), "sample_scores.json")
CHART_FILE = os.path.join(os.path.dirname(__file__), "student_scores.png")


def start_local_mock_api():
    """Start a lightweight local REST endpoint serving sample_scores.json."""
    with open(SAMPLE_JSON_PATH, "r", encoding="utf-8") as f:
        payload = f.read().encode("utf-8")

    class ScoresHandler(BaseHTTPRequestHandler):
        def do_GET(self):
            if self.path == "/scores":
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.end_headers()
                self.wfile.write(payload)
            else:
                self.send_response(404)
                self.end_headers()

        def log_message(self, format, *args):
            pass  # Suppress noisy HTTP server logs

    server = HTTPServer(("127.0.0.1", 0), ScoresHandler)
    port = server.server_address[1]
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    return server, f"http://127.0.0.1:{port}/scores"


def fetch_scores(api_url):
    """Fetch student scores from the REST API and validate fields."""
    response = requests.get(api_url, timeout=10)
    response.raise_for_status()
    data = response.json()

    students = []
    for item in data:
        name = item.get("name")
        score = item.get("score")
        if name and isinstance(score, (int, float)):
            students.append((str(name).strip(), float(score)))
    return students


def save_bar_chart(students, average_score, output_path):
    """Plot a bar chart of student scores with an average score reference line."""
    names = [s[0] for s in students]
    scores = [s[1] for s in students]

    plt.figure(figsize=(9, 5))
    bars = plt.bar(names, scores, color="steelblue")

    plt.axhline(
        y=average_score,
        color="red",
        linestyle="--",
        linewidth=1.5,
        label=f"Average ({average_score:.2f})",
    )

    for bar, score in zip(bars, scores):
        plt.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height() + 1,
            f"{score:.1f}",
            ha="center",
            fontsize=9,
        )

    plt.title("Student Test Scores")
    plt.xlabel("Student")
    plt.ylabel("Score")
    plt.ylim(0, max(105, max(scores) + 10))
    plt.xticks(rotation=25, ha="right")
    plt.legend()
    plt.tight_layout()

    plt.savefig(output_path, dpi=150)
    plt.close()


if __name__ == "__main__":
    mock_server = None
    try:
        if EXTERNAL_API_URL:
            url = EXTERNAL_API_URL
        else:
            mock_server, url = start_local_mock_api()

        student_data = fetch_scores(url)
        if not student_data:
            print("No valid student scores found.")
        else:
            avg_score = sum(score for _, score in student_data) / len(student_data)
            print(f"Total Students: {len(student_data)}")
            print(f"Average Score: {avg_score:.2f}")
            save_bar_chart(student_data, avg_score, CHART_FILE)
            print(f"Saved bar chart to {CHART_FILE}")
    finally:
        if mock_server is not None:
            mock_server.shutdown()
            mock_server.server_close()
