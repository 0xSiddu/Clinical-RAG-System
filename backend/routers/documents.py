from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from models.database import get_db, Document
from services.supabase_client import get_supabase
import uuid

router = APIRouter()

@router.get("/documents")
async def list_documents(db: AsyncSession = Depends(get_db)):
    stmt = select(Document).order_by(Document.upload_date.desc())
    result = await db.execute(stmt)
    documents = result.scalars().all()
    
    return [
        {
            "id": str(doc.id),
            "filename": doc.filename,
            "upload_date": doc.upload_date,
            "page_count": doc.page_count,
            "status": doc.status
        }
        for doc in documents
    ]

@router.delete("/documents/{document_id}")
async def delete_document(document_id: str, db: AsyncSession = Depends(get_db)):
    try:
        doc_uuid = uuid.UUID(document_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid document ID format")
        
    stmt = select(Document).where(Document.id == doc_uuid)
    result = await db.execute(stmt)
    doc = result.scalar_one_or_none()
    
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")
        
    storage_path = doc.storage_path
    
    # Cascade delete in DB (chunks are cascade deleted because of ForeignKey constraint)
    await db.delete(doc)
    await db.commit()
    
    # Delete from Supabase Storage
    if storage_path:
        try:
            supabase = get_supabase()
            supabase.storage.from_("pdfs").remove([storage_path])
        except Exception as e:
            # We don't fail the request if storage deletion fails, as DB record is already gone.
            print(f"Warning: Failed to delete file {storage_path} from storage: {e}")

    return {"status": "success", "message": "Document deleted"}
