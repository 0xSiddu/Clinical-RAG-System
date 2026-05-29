# Clinical Document RAG System 🏥

A production-ready Retrieval-Augmented Generation (RAG) system specifically designed for clinical and medical documents. This application allows users to upload medical PDFs (like Discharge Summaries, Lab Reports, etc.) and ask questions about them. The AI uses precise vector similarity search to find the exact text chunks that answer the question, citing its sources automatically.

![Clinical RAG Preview](https://via.placeholder.com/800x450.png?text=Clinical+RAG+Interface)

## ✨ Features
- **Accurate Medical Retrieval:** Built with Supabase `pgvector` to accurately retrieve clinical text.
- **Source Citations:** AI answers are grounded in the document. Every answer includes a clickable "Source Card" showing exactly which paragraph the AI used.
- **Beautiful UI:** A modern, clean interface built with Next.js and Tailwind CSS, featuring full **Dark Mode** support.
- **Fast Processing:** Uploaded PDFs are instantly chunked, embedded using Google's `gemini-embedding-001`, and stored in the vector database.
- **Smart Generation:** Powered by `gemini-2.5-flash` for high-speed, highly accurate medical reasoning.

## 🛠️ Technology Stack
- **Frontend:** Next.js 14, React, Tailwind CSS, Lucide Icons, React Markdown.
- **Backend:** FastAPI, Python, SQLAlchemy, asyncpg.
- **AI/ML:** Google Gemini API (Embeddings & Text Generation), PyMuPDF (PDF parsing), tiktoken.
- **Database:** Supabase PostgreSQL with `pgvector`.
- **Deployment:** Docker & Docker Compose.

---

## 🚀 Quick Start (Local Development)

### Prerequisites
- Python 3.11+
- Node.js 18+
- Supabase Project (PostgreSQL database with `pgvector` enabled)
- Google Gemini API Key

### 1. Configure Environment Variables
You need to set up the environment variables for the backend.
Create a `.env` file in the `backend/` directory:
```env
GOOGLE_API_KEY=your_gemini_api_key_here
DATABASE_URL=postgresql+asyncpg://postgres:[YOUR-PASSWORD]@aws-1-ap-southeast-2.pooler.supabase.com:5432/postgres
FRONTEND_URL=http://localhost:3000
```

### 2. Run Locally
We have provided a convenient shell script to start both the frontend and backend simultaneously.
```bash
chmod +x run_local.sh
./run_local.sh
```
The application will be available at `http://localhost:3000`.

---

## ☁️ Deployment (Cloud Droplet / VPS)

The system is fully Dockerized and ready to be deployed to a DigitalOcean Droplet, AWS EC2, or any Linux VPS.

### 1. Clone the repository on your server
```bash
git clone <your-github-repo-url>
cd rag_system
```

### 2. Set up environment variables
Create a `.env` file in the root directory for Docker to use:
```bash
touch .env
```
Populate it with your production keys:
```env
GOOGLE_API_KEY=your_gemini_api_key_here
DATABASE_URL=postgresql+asyncpg://postgres:[YOUR-PASSWORD]@aws-1-ap-southeast-2.pooler.supabase.com:5432/postgres
```

### 3. Build and run with Docker Compose
Ensure you have Docker and Docker Compose installed on your server, then run:
```bash
docker-compose up -d --build
```

The application will now be running in detached mode. 
- The Frontend is mapped to port `3000`.
- The Backend is mapped to port `8000`.

*Note: For a production environment, it is recommended to set up an Nginx reverse proxy with SSL (Let's Encrypt) pointing to port 3000.*

---

## 📁 Repository Structure
```text
.
├── backend/               # FastAPI Python Server
│   ├── main.py            # API Entrypoint
│   ├── routers/           # API Routes (upload, ask, documents)
│   ├── services/          # Business logic (chunking, embeddings, retrieval)
│   ├── models/            # SQLAlchemy Database Models
│   └── Dockerfile         # Backend Docker config
├── frontend/              # Next.js Application
│   ├── app/               # React Components & Pages
│   ├── tailwind.config.ts # Styling configuration
│   └── Dockerfile         # Frontend Docker config
├── scripts/
│   └── setup_sample_data.py # Helper script to generate a sample medical PDF
├── docker-compose.yml     # Cloud deployment configuration
├── run_local.sh           # Local development runner
└── README.md
```

## 📝 License
This project is open-source and available under the MIT License.
