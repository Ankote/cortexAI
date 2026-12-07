<p align="center">
  <img src="frontend/public/logo-mark.svg" alt="CortexAI logo" width="72" />
</p>

<h1 align="center">CortexAI</h1>

<p align="center">
  Ask questions about your PDFs and get answers with citations.<br/>
  A Retrieval-Augmented Generation (RAG) backend built from scratch in plain Python, with a React frontend.
</p>

<p align="center">
  <img src="docs/screenshot.png" alt="CortexAI workspace" width="800" />
</p>

## What it does

1. You sign up, verify your email and log in.
2. You upload a PDF. The app extracts the text (with OCR for scanned pages), splits it into chunks and stores an embedding for each chunk.
3. You ask a question. The app finds the most relevant chunks and sends them to an LLM.
4. You get a short answer with numbered citations `[1] [2]`. Each citation points to the document title and page.
5. If the documents do not contain the answer, the app says so instead of guessing.

## Demo

![CortexAI demo: upload a PDF, ask a question, get an answer with citations](docs/demo.gif)

## How it works

```
PDF ──► extract text (PyMuPDF, Tesseract OCR for scans)
    ──► chunk (300 tokens, 50 overlap)
    ──► embed (BAAI/bge-base-en-v1.5, 768 dimensions)
    ──► store in PostgreSQL + pgvector (HNSW index)

Question ──► embed ──► cosine search ──► distance cut (0.5)
         ──► prompt with top chunks ──► LLM ──► answer + sources
```

No LangChain or LlamaIndex. Every step is plain Python, so each one can be read, tested and measured on its own.

## Design decisions

| Decision | Why |
|---|---|
| Chunks of 300 tokens with 50 overlap | Small enough to be precise, with overlap so a sentence cut at a border is not lost. |
| `bge-base-en-v1.5` embeddings (768 dims) | Good quality for English, runs locally, so documents are not sent to an embedding API. |
| pgvector with an HNSW index | One database for users, documents and vectors. No extra vector service to run. |
| Distance cut at 0.5 | Chunks that are too far from the question are dropped before the LLM sees them. |
| A refusal rule in the prompt | Second guard. If the context does not answer the question, the model must reply with a fixed sentence. |
| Sources come from the database | Citations are built from the retrieved chunks, not from text the LLM writes, so they cannot be invented. |
| LLM errors become HTTP 503 | The LLM call retries only on 429 and 5xx errors, with backoff. A bad request (400) is not retried. |

## Evaluation

The project includes a small golden set with questions the documents can answer and questions they cannot.

| Metric | Result |
|---|---|
| Hit rate (right page in the retrieved chunks) | 1.0 |
| MRR | 1.0 |
| Answerable questions answered | 1.0 |
| Unanswerable questions refused by the distance cut alone | 3 of 9 |

The distance cut alone stops only part of the unanswerable questions. The prompt rule catches the rest, so both guards are needed.

Run it from the Django shell:

```python
from documents.evaluation.run_eval import evaluate
evaluate(user, max_distance=0.5)
```

The set is small, so these numbers show that the pipeline works, not that it is perfect.

## Tech stack

- **Backend:** Django, Django REST Framework, SimpleJWT
- **Database:** PostgreSQL with pgvector
- **Extraction:** PyMuPDF, Tesseract OCR
- **Embeddings:** sentence-transformers (`BAAI/bge-base-en-v1.5`)
- **LLM:** Gemini through an OpenAI-compatible endpoint (the model name is a setting)
- **Frontend:** React, Vite, react-markdown
- **Infrastructure:** Docker Compose

## Run it locally

1. Copy the example environment file and fill in your values.

   ```bash
   cp .env.example .env
   ```

   Never commit `.env`. Keep your API key only there.

2. Start the backend and the database.

   ```bash
   docker compose up -d --build
   docker compose exec backend python manage.py migrate
   ```

3. Start the frontend.

   ```bash
   cd frontend
   npm install
   npm run dev
   ```

4. Open the address that Vite prints (usually `http://localhost:5173`). In development, the verification email is printed in the backend console.

5. Run the tests.

   ```bash
   docker compose exec backend python manage.py test
   ```

## API

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/api/accounts/register/` | Create an account (sends a verification email) |
| GET | `/api/accounts/verify/<user_id>/<token>/` | Verify the email |
| POST | `/api/token/` | Log in with email and password |
| GET | `/api/accounts/me/` | Current user |
| GET / POST | `/api/documents/` | List and upload PDFs |
| POST | `/api/documents/ask/` | Ask a question, get an answer with sources |

Registration and the ask endpoint are rate limited.

## Known limits

- A question that needs several pages can lose a page to the distance cut.
- PDF processing runs inside the request flow. A background worker (Celery + Redis) is the next step.
- The evaluation set is small.
- The free Gemini tier may use prompts to improve the product, so do not send private documents with a free key.

## Roadmap

- [done] Background ingestion with Celery + Redis
- [ ] Larger evaluation set
- [ ] Hybrid search or a reranker, only if the evaluation shows a real need
- [ ] Deployment