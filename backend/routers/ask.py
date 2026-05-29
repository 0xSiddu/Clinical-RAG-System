from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession
from models.database import get_db
from services.embeddings import get_query_embedding, generate_answer
from services.retrieval import get_relevant_chunks

router = APIRouter()

class AskRequest(BaseModel):
    document_id: str
    question: str

class Source(BaseModel):
    chunk_id: str
    text: str
    page_number: int

class AskResponse(BaseModel):
    answer: str
    sources: list[Source]

GROUNDING_PROMPT = """
You are a clinical document assistant. Answer ONLY using the context below.
If the answer is not present, say: 'This information is not found in the document.'

FORMATTING RULES:
1. Always format your answer beautifully using Markdown (bolding, bullet points, or numbered lists where appropriate).
2. DO NOT include raw chunk IDs (e.g., [Chunk 123...]) anywhere in your response. The user interface already handles citations automatically.
3. Keep the layout clean and easy to read for a clinician.

Context:
{chunks}

Question: {question}
"""

@router.post("/ask", response_model=AskResponse)
async def ask_question(request: AskRequest, db: AsyncSession = Depends(get_db)):
    try:
        query_embedding = get_query_embedding(request.question)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to generate query embedding: {str(e)}")

    relevant_chunks = await get_relevant_chunks(db, request.document_id, query_embedding, limit=5)
    
    if not relevant_chunks:
        return AskResponse(
            answer="No relevant information found in the document.",
            sources=[]
        )

    context_texts = []
    sources = []
    for chunk in relevant_chunks:
        # Format the context block
        context_texts.append(f"--- Chunk {chunk.id} ---\n{chunk.text}\n")
        sources.append(Source(
            chunk_id=str(chunk.id),
            text=chunk.text,
            page_number=chunk.page_number
        ))

    context_str = "\n".join(context_texts)
    
    prompt = GROUNDING_PROMPT.format(
        chunks=context_str,
        question=request.question
    )

    try:
        answer = generate_answer(prompt)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to generate answer: {str(e)}")

    return AskResponse(answer=answer, sources=sources)
