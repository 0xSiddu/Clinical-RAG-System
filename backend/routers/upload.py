import os
import uuid
from fastapi import APIRouter, UploadFile, File, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from models.database import get_db, Document, Chunk
from services.chunking import extract_text_and_chunk
from services.embeddings import get_embedding

router = APIRouter()


@router.post("/upload")
async def upload_document(
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db),
):
    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are supported")

    # 1. Read the uploaded file bytes
    contents = await file.read()
    if len(contents) == 0:
        raise HTTPException(status_code=400, detail="Uploaded file is empty")

    file_id = str(uuid.uuid4())
    storage_path = f"{file_id}_{file.filename}"

    # 2. Extract text chunks from the PDF
    try:
        chunks_data, page_count = extract_text_and_chunk(contents)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to parse PDF: {str(e)}")

    if not chunks_data:
        raise HTTPException(
            status_code=422,
            detail="No text could be extracted from this PDF. Make sure it is not a scanned image-only PDF.",
        )

    # 3. Create Document record in DB
    new_doc = Document(
        id=uuid.UUID(file_id),
        filename=file.filename,
        storage_path=storage_path,
        page_count=page_count,
        status="processing",
    )
    db.add(new_doc)
    await db.commit()

    # 4. Generate embeddings and save Chunk records
    try:
        for c_data in chunks_data:
            embedding = get_embedding(c_data["text"])
            db_chunk = Chunk(
                document_id=new_doc.id,
                chunk_index=c_data["chunk_index"],
                page_number=c_data["page_number"],
                text=c_data["text"],
                char_start=c_data["char_start"],
                char_end=c_data["char_end"],
                embedding=embedding,
            )
            db.add(db_chunk)

        new_doc.status = "ready"
        await db.commit()

    except Exception as e:
        # Roll back the document record so the DB stays clean
        await db.delete(new_doc)
        await db.commit()
        raise HTTPException(
            status_code=500, detail=f"Failed to process embeddings: {str(e)}"
        )

    return {
        "document_id": str(new_doc.id),
        "filename": file.filename,
        "page_count": page_count,
        "chunks_created": len(chunks_data),
        "status": "success",
    }
