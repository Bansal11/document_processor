from sqlalchemy import Column, Integer, String, JSON, DateTime, Float
from sqlalchemy.orm import DeclarativeBase
from datetime import datetime

class Base(DeclarativeBase):
    pass

class DocumentRecord(Base):
    """
    SQLAlchemy model to store document processing history.
    """
    __tablename__ = "document_records"

    id = Column(Integer, primary_key=True, index=True)
    filename = Column(String, index=True)
    format = Column(String)
    status = Column(String, default="pending")  # pending, completed, failed
    processed_at = Column(DateTime, default=datetime.utcnow)
    
    # Stores the full extraction result as JSON
    result = Column(JSON, nullable=True)
    
    # Performance metrics
    processing_time = Column(Float, nullable=True)
    page_count = Column(Integer, nullable=True)
    char_count = Column(Integer, nullable=True)

    def to_dict(self):
        return {
            "id": self.id,
            "filename": self.filename,
            "format": self.format,
            "status": self.status,
            "processed_at": self.processed_at.isoformat(),
            "result": self.result,
            "processing_time": self.processing_time,
            "page_count": self.page_count,
            "char_count": self.char_count
        }
