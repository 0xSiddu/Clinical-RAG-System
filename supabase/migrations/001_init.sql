-- Enable pgvector extension
CREATE EXTENSION IF NOT EXISTS vector;

-- Documents table: stores metadata about each uploaded PDF
CREATE TABLE documents (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  filename TEXT NOT NULL,
  storage_path TEXT,
  upload_date TIMESTAMPTZ DEFAULT NOW(),
  page_count INTEGER,
  status TEXT DEFAULT 'processing'
);

-- Chunks table: stores text chunks with embeddings for vector search
CREATE TABLE chunks (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  document_id UUID REFERENCES documents(id) ON DELETE CASCADE,
  chunk_index INTEGER,
  page_number INTEGER,
  text TEXT NOT NULL,
  char_start INTEGER,
  char_end INTEGER,
  embedding vector(768)          -- 768 dims for text-embedding-004
);

-- IVFFlat index for fast approximate nearest neighbor cosine search
CREATE INDEX ON chunks USING ivfflat (embedding vector_cosine_ops)
  WITH (lists = 100);
