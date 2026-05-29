from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, text
from models.database import Chunk
import uuid


async def get_relevant_chunks(
    session: AsyncSession,
    document_id: str,
    query_embedding: list[float],
    limit: int = 5,
):
    """
    Retrieves the most relevant chunks for a given query embedding using
    pgvector's cosine distance operator (<=>) via raw SQL.
    """
    # pgvector expects the vector formatted as '[0.1,0.2,...]' (no spaces after commas)
    vector_str = "[" + ",".join(str(x) for x in query_embedding) + "]"
    doc_uuid = uuid.UUID(document_id)

    stmt = text(
        """
        SELECT id, document_id, chunk_index, page_number, text, char_start, char_end
        FROM chunks
        WHERE document_id = :doc_id
        ORDER BY embedding <=> CAST(:vec AS vector(3072))
        LIMIT :lim
        """
    )

    result = await session.execute(
        stmt,
        {"doc_id": doc_uuid, "vec": vector_str, "lim": limit},
    )
    rows = result.mappings().all()

    # Convert rows to simple objects the router can consume
    class ChunkResult:
        def __init__(self, row):
            self.id = row["id"]
            self.document_id = row["document_id"]
            self.chunk_index = row["chunk_index"]
            self.page_number = row["page_number"]
            self.text = row["text"]
            self.char_start = row["char_start"]
            self.char_end = row["char_end"]

    return [ChunkResult(r) for r in rows]
