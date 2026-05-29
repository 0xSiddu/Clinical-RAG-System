import os
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.orm import declarative_base, relationship, mapped_column, Mapped
from sqlalchemy import Column, String, Integer, DateTime, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import func
import uuid

DATABASE_URL = os.getenv("DATABASE_URL")
if not DATABASE_URL:
    raise ValueError("DATABASE_URL environment variable is not set")

engine = create_async_engine(DATABASE_URL, echo=False)
AsyncSessionLocal = async_sessionmaker(
    engine, class_=AsyncSession, expire_on_commit=False
)

Base = declarative_base()

from sqlalchemy.types import UserDefinedType
class Vector(UserDefinedType):
    def get_col_spec(self, **kw):
        return "vector"
    def bind_processor(self, dialect):
        def process(value):
            return str(value)
        return process
    def result_processor(self, dialect, coltype):
        def process(value):
            if value is None:
                return None
            return [float(x) for x in value.strip('[]').split(',')]
        return process

class Document(Base):
    __tablename__ = "documents"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    filename = Column(String, nullable=False)
    storage_path = Column(String)
    upload_date = Column(DateTime(timezone=True), server_default=func.now())
    page_count = Column(Integer)
    status = Column(String, default="processing")

    chunks = relationship("Chunk", back_populates="document", cascade="all, delete-orphan")


class Chunk(Base):
    __tablename__ = "chunks"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    document_id = Column(UUID(as_uuid=True), ForeignKey("documents.id", ondelete="CASCADE"))
    chunk_index = Column(Integer)
    page_number = Column(Integer)
    text = Column(String, nullable=False)
    char_start = Column(Integer)
    char_end = Column(Integer)
    embedding = Column(Vector)

    document = relationship("Document", back_populates="chunks")

async def get_db():
    async with AsyncSessionLocal() as session:
        yield session
