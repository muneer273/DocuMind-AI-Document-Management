# DocuMind AI — Document Intelligence

A portfolio prototype for searching and managing internal company documents with source-backed question answering. It is built with React, TypeScript, Python, FastAPI and SQLite.

## Features

- Upload PDF (text-based), Word DOCX, UTF-8 TXT and Markdown; split text into overlapping passages with page, paragraph or section locators.
- Document library with metadata, categories, search filters, extracted summaries and passage inspection.
- TF-IDF cosine similarity search with English/Norwegian stopwords and a small transparent lexical expansion for deadlines.
- Extractive question answering with numbered citations and exact quotations. Default mode runs without an AI service or API key.
- Optional **local generative RAG** via a separately installed and configured Ollama model. It receives only the retrieved passages; invalid citation numbers or connection failures fall back to extractive output.
- Manager/Analyst permissions, private/shared documents, salted password hashing, expiring sessions, SQLite persistence.
- Fictional sample documents in English and Norwegian.
- Separate public read-only demonstration mode with no sign-in, uploads, editing, deletion or model calls.

## Start on Windows

1. Extract the ZIP (do not run from inside the archive).
2. Install Python 3.12 if needed.
3. Double-click `run-windows.cmd`. Initial installation requires internet for Python dependencies. The ZIP includes the compiled UI, so Node is not required for that copy.
4. Wait for the server to start, then open **http://localhost:5098**. Keep the terminal open.
5. Select **Manager** or **Analyst** to explore the fictional workspace.

Demo credentials: `manager@documind.test` / `analyst@documind.test`, both use `DocuDemo123!`. These intentionally public credentials are for a local demo only.

## Run from GitHub source

Requirements: Python 3.12, Node.js 24, npm.

```bash
python -m venv .venv
# Windows CMD: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
npm --prefix client ci
npm --prefix client run build
python run.py
```

Open http://localhost:5098. For frontend development, run `npm --prefix client run dev` separately while the API is running; Vite proxies /api to port 5098. The API documentation is at http://localhost:5098/api/docs in local mode. Run tests with `python -m unittest discover -s tests -v`.

## Optional local model

Install Ollama separately, obtain an appropriate model, and start its local service on port 11434. Set `DOCUMIND_OLLAMA_MODEL` to the name of an installed model before starting the app. On Windows CMD, for example:

```cmd
set DOCUMIND_OLLAMA_MODEL=YOUR_INSTALLED_MODEL_NAME
run-windows.cmd
```

Select the local model checkbox on Ask AI. Default remains extractive. The optional model is not supplied; output can be inaccurate, even when citation numbers are valid. No live model was tested for this release.

## Public demonstration (Docker)

```bash
docker build -t documind-demo .
docker run --rm -p 8080:8080 documind-demo
```

Open http://localhost:8080. This image starts in read-only mode using a fresh fictional database. Do not mount a private database into a public instance. A Docker-based hosting provider may deploy the image; external hosting and Docker execution have not been verified for this release. GitHub stores the code but does not run this server.

## Architecture

```
React UI -> same-origin FastAPI REST endpoints -> SQLite
                               |
                               +-> file extraction -> overlapping passages
                               +-> permission-scoped TF-IDF search
                               +-> exact sentence selection and source references
                               +-> optional local Ollama generation
```

Key files: `server/app.py` (API, access control and storage), `server/extract.py` (parsers), `server/retrieval.py` (ranking and citations), `server/seed.py` (fictional data), `client/src/main.tsx` (UI), `tests/test_api.py` (automated API tests).

## Limits and safety

This is a demonstration, not a production-grade document management service. Do not upload real personal, confidential or regulated data. The extracted text is stored locally in SQLite, unencrypted; deleting a document removes its active database rows, not necessarily recoverable disk remnants. The original file is not stored. Encrypted or scanned/image-only PDFs are not supported; no OCR, embeddings, document versioning or external identity provider is included. File limit 8 MB, 100 PDF pages, 180,000 extracted characters and 100 documents. Retrieval is lexical and can miss synonyms or return incomplete answers. Similarity is not confidence. Generative output is not verified for factual entailment. Local upload mode is intentionally loopback-only; public read-only mode is for fictional sample data. Production would require hardened parsers, authentication, request limits, monitoring and secure infrastructure.

See [Norwegian start guide](docs/START_HER_NO.md), [test report](docs/TEST_RESULTS.md), and [CV wording](docs/CV_NO.md).
