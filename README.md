# AccuKnox AI Security Engineer Assignment

**Candidate Name:** Adil S R  
**Role:** AI Security Engineer (Trainee)  
**Resume:** Attached with submission (Adil S R — B.Tech CSE & Cyber Security, KTU 2026)

---

## Repository Structure

```text
.
├── README.md
├── requirements.txt
├── task1_books_api/
│   └── books_ingest.py
├── task2_scores_chart/
│   ├── sample_scores.json
│   ├── scores_visualization.py
│   └── student_scores.png
└── task3_csv_import/
    ├── csv_to_sqlite.py
    └── users.csv
```

### Setup & Running Locally

```bash
pip install -r requirements.txt
python task1_books_api/books_ingest.py
python task2_scores_chart/scores_visualization.py
python task3_csv_import/csv_to_sqlite.py
```

---

## Problem Statement 1

### 1. API Data Retrieval and Storage (`task1_books_api/books_ingest.py`)
**Assumptions:**
- The REST API returns JSON book records with `title`, `author`, and `publication_year`. As a live public endpoint, the script uses the Open Library Subjects API (`https://openlibrary.org/subjects/computer_security.json?limit=10`), normalizing `first_publish_year` and `authors` into `(title, author, publication_year)`.
- Missing author or year fields are stored as `"Unknown"` / `NULL` rather than dropping the record.
- A `UNIQUE(title, author, publication_year)` constraint with `INSERT OR IGNORE` keeps repeated runs idempotent without duplicate rows.

### 2. Data Processing and Visualization (`task2_scores_chart/scores_visualization.py`)
**Assumptions:**
- The API returns a JSON array of objects containing `name` and `score`.
- When `EXTERNAL_API_URL` is left empty, the script starts a local HTTP server serving `sample_scores.json` at `http://127.0.0.1:<port>/scores` so it fetches over HTTP end-to-end and can be run anywhere without external dependencies.
- Records with missing names or non-numeric scores are skipped.
- Outputs the average score to stdout and saves the bar chart (with a red dashed line for the average) to `task2_scores_chart/student_scores.png`.

![Student Test Scores Bar Chart](task2_scores_chart/student_scores.png)

### 3. CSV Data Import to SQLite (`task3_csv_import/csv_to_sqlite.py`)
**Assumptions:**
- The input CSV (`task3_csv_import/users.csv`) is UTF-8 encoded with `name` and `email` headers.
- Names and emails are trimmed, emails are lowercased for consistent deduplication, and rows with blank names or malformed emails are skipped.
- `email` has a `UNIQUE` constraint and uses `INSERT OR IGNORE` so duplicate emails do not crash the import.

### 4. Most Complex Python Code Written
- **Link:** https://github.com/adilsr-sec/Arjuna-s-Astra/tree/main/backend/app
- **Summary:** Python backend (`main.py`, `arss.py`, `steg.py`, `security.py`) that handles AES encryption and ARSS spectrogram steganography to embed and extract encrypted audio inside images.

### 5. Most Complex Database Code Written
- **Link:** https://github.com/adilsr-sec/Ajaia.aii
- **Summary:** PostgreSQL (Neon) and Prisma database setup (`neon.ts`, `prisma/seed.ts`) supporting user authentication, document import/export, and per-user document sharing routes.

---

## Problem Statement — Assignment 2

### 1. Self-Rating (`A` = code independently | `B` = code under supervision | `C` = little or no understanding)

| Domain | Rating |
| :--- | :--- |
| LLM | C |
| Deep Learning | C |
| AI | A |
| ML | C |

---

### 2. Key Architectural Components of an LLM-Based Chatbot

Sending user text directly to an LLM API works for a prototype, but a production chatbot needs several layers around the model so it stays accurate, remembers conversation context, and handles security safely.

```text
[User UI] ---> [Backend / API] ---> [Input Safety Check]
                                           |
                                           v
[Output Safety Check] <--- [LLM] <--- [Prompt Builder]
                                        ^     ^     ^
                                        |     |     |
                         [Chat History]--+    |    +--[Tools / APIs]
                                              |
                                     [Knowledge Base / RAG]
```

1. **User Interface (Frontend):** Web, Slack, or CLI client that collects input and streams tokens back (via SSE or WebSockets) so the user sees replies immediately rather than waiting for the full completion.
2. **Backend / Orchestrator:** Handles authentication, rate limiting, and routing between user requests, memory, retrieval, tools, and the model.
3. **Input Safety Checks (Guardrails):** Scans incoming prompts before they reach the model to catch prompt-injection attempts and strip or mask sensitive data (passwords, API keys, PII).
4. **Conversation Memory:** LLMs are stateless, so recent messages are stored (in Redis or a database) and passed back with each turn. Older turns are trimmed or summarized when approaching the context window limit.
5. **Knowledge Retrieval / RAG:** Documents are split into chunks, converted into embeddings, and stored in a vector database. Relevant chunks are retrieved at query time and added to the prompt so the model answers from real, up-to-date data rather than guessing.
6. **Prompt Builder & LLM:** Combines system instructions, retrieved context, recent chat history, and the user's question, then sends the payload to a hosted LLM API or a self-hosted inference server.
7. **Tool / Function Calling (Optional):** Allows the model to request structured actions (checking a database, fetching ticket status, etc.) executed safely by the backend under least-privilege permissions.
8. **Output Checks & Logging:** Checks responses for leaked secrets or formatting issues before returning them, and logs latency, token usage, and errors for debugging and monitoring.

---

### 3. Vector Databases: Explanation & Selection for a Hypothetical Problem

#### What is a Vector Database?
Traditional databases search for exact matches (exact strings, IDs, or numbers). A **vector database** searches by **meaning**:
1. An embedding model turns text (or code/images) into an **embedding**—a list of numbers (for example, 768 or 1,536 floats).
2. Items with similar meanings sit close together in vector space.
3. Queries are embedded the same way and compared using distance metrics like **Cosine Similarity** or **Euclidean Distance**.
4. To avoid slow brute-force scans over millions of rows, vector databases use Approximate Nearest Neighbor (ANN) indexes such as **HNSW** (Hierarchical Navigable Small World) to find near-exact matches in milliseconds.
5. They also store metadata (like `team`, `date`, or `severity`) alongside each vector for filtered search.

#### Hypothetical Problem
Suppose a security team has **500,000+ internal documents** covering vulnerability advisories, cloud/Kubernetes hardening guides, company policies, and past incident notes. Engineers need an internal assistant where they can ask plain-English questions (*"How do we block unauthorized outbound traffic from a container?"*) as well as search exact identifiers (*"CVE-2024-3094"*), while ensuring teams only see documents they have permission to access and keeping sensitive incident data on internal servers.

#### Choice & Justification: **Qdrant**
I would choose **Qdrant** for this problem:
1. **Self-Hostable:** Unlike cloud-only SaaS options (such as Pinecone), Qdrant is open-source and runs in Docker or Kubernetes inside the company's own network, keeping sensitive security records private.
2. **Accurate Filtered Search:** Naive post-filtering can drop too many matches when access-control filters (like `team_id`) are strict. Qdrant integrates payload filtering directly inside its HNSW graph traversal so filtered queries stay fast and accurate.
3. **Hybrid Search Support:** Qdrant supports both dense semantic vectors and sparse keyword vectors in the same collection, which handles both natural-language questions and exact CVE/config lookups.
4. **Memory Efficiency:** Built-in quantization compresses vectors to reduce RAM usage without major accuracy loss.

*(Alternatives: **pgvector** is a good fit for smaller datasets if the team already runs PostgreSQL and wants simpler operations; **Pinecone** works well when managed SaaS is allowed; **Milvus** fits very large multi-hundred-million-vector deployments.)*

---

## Problem Statement — Assignment 3

### 1. Project I Built That I'm Proud Of
- **Link:** https://github.com/adilsr-sec/Arjuna-s-Astra

### 2. Three Lines on Why It Was Hard
1. Embedding encrypted audio inside images with ARSS spectrogram steganography without creating visible distortion or breaking audio recovery.
2. Combining the AES encryption layer cleanly with the steganography pipeline so encrypted payloads survive image encoding and decoding intact.
3. Integrating the TypeScript frontend with the Python backend (`arss.py`, `steg.py`, `security.py`) and database storage for reliable end-to-end file processing.
