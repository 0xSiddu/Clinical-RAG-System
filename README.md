# Clinical Document RAG System

> Upload medical PDFs. Ask questions. Get answers grounded in the source -- with citations.

---

## What it does

A Retrieval-Augmented Generation (RAG) system built for clinical documents. Upload a Discharge Summary, Lab Report, or any medical PDF -- then ask questions about it in plain English. The system retrieves the exact passages that answer your question and surfaces them alongside the AI-generated response, so you always know where the answer came from.

---

## Stack

| Layer | Technology |
|---|---|
| Frontend | Next.js 14, React, Tailwind CSS |
| Backend | FastAPI, Python, SQLAlchemy, asyncpg |
| AI / Embeddings | Google Gemini (`gemini-2.5-flash`, `gemini-embedding-001`) |
| Database | Supabase PostgreSQL + `pgvector` |
| PDF Parsing | PyMuPDF, tiktoken |
| Deployment | Docker, Docker Compose |

---

## Features

- **Vector similarity search** -- chunks are embedded and stored in `pgvector`; retrieval is fast and semantically accurate
- **Source citations** -- every answer links back to the exact paragraph it was drawn from
- **Dark mode** -- full light/dark support out of the box
- **Instant ingestion** -- PDFs are chunked and embedded on upload, no manual preprocessing

---

## Getting started

### Prerequisites

- Python 3.11+
- Node.js 18+
- A [Supabase](https://supabase.com) project with `pgvector` enabled
- A Google Gemini API key

### 1. Configure environment

Create `backend/.env`:

```env
GOOGLE_API_KEY=your_gemini_api_key_here
DATABASE_URL=postgresql+asyncpg://postgres:[YOUR-PASSWORD]@aws-1-ap-southeast-2.pooler.supabase.com:5432/postgres
FRONTEND_URL=http://localhost:3000
```

### 2. Run locally

```bash
chmod +x run_local.sh
./run_local.sh
```

Open [http://localhost:3000](http://localhost:3000).

---

## Deployment

The system is fully Dockerized for deployment to any Linux VPS (DigitalOcean, EC2, etc.).

```bash
# 1. Clone the repo
git clone <your-repo-url>
cd rag_system

# 2. Set environment variables
touch .env
# Add GOOGLE_API_KEY and DATABASE_URL

# 3. Build and start
docker-compose up -d --build
```

- Frontend → `localhost:3000`
- Backend API → `localhost:8000`

For production, place an Nginx reverse proxy with SSL (Let's Encrypt) in front of port 3000.

---

## Project structure

```
.
├── backend/
│   ├── main.py                  # API entrypoint
│   ├── routers/                 # Upload, ask, documents
│   ├── services/                # Chunking, embeddings, retrieval
│   ├── models/                  # SQLAlchemy models
│   └── Dockerfile
├── frontend/
│   ├── app/                     # React pages & components
│   ├── tailwind.config.ts
│   └── Dockerfile
├── scripts/
│   └── setup_sample_data.py     # Generates a sample medical PDF
├── docker-compose.yml
├── run_local.sh
└── README.md
```

---

## License

MIT
