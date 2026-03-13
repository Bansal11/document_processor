import os
import sys
import time
import uuid
from datetime import datetime
from typing import List, Dict, Any, Optional
from fastapi import FastAPI, UploadFile, File, HTTPException, BackgroundTasks, Depends, Request
from fastapi.middleware.cors import CORSMiddleware
from loguru import logger
from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker

# Project structure setup
BASE_DIR = os.path.dirname(__file__)
CORE_SRC_DIR = os.path.abspath(os.path.join(BASE_DIR, "../../packages/core/src"))
sys.path.append(CORE_SRC_DIR)

from main import DocumentProcessor
from models import Base, DocumentRecord

# Configuration
DATABASE_URL = "sqlite+aiosqlite:///./documents.db"
MAX_FILE_SIZE_MB = 10
SUPPORTED_EXTENSIONS = {".pdf", ".txt"}
LOG_FILE = "logs/api_{time}.log"

# Logging setup with rotation and custom format
logger.remove()  # Remove default handler
# Use {extra[request_id]} with a fallback or ensure it's always there
logger.add(sys.stdout, format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{extra[request_id]}</cyan> - <level>{message}</level>", level="INFO", filter=lambda record: "request_id" in record["extra"])
logger.add(sys.stdout, format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>GLOBAL</cyan> - <level>{message}</level>", level="INFO", filter=lambda record: "request_id" not in record["extra"])

logger.add(LOG_FILE, rotation="500 MB", retention="10 days", format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {extra[request_id]} - {message}", level="INFO", filter=lambda record: "request_id" in record["extra"])
logger.add(LOG_FILE, rotation="500 MB", retention="10 days", format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | GLOBAL - {message}", level="INFO", filter=lambda record: "request_id" not in record["extra"])

# Database initialization
engine = create_async_engine(DATABASE_URL)
AsyncSessionLocal = async_sessionmaker(engine, expire_on_commit=False)

# FastAPI initialization
app = FastAPI(title="Document Processor API")

# Middleware for Request ID and Logging
@app.middleware("http")
async def log_requests(request: Request, call_next):
    """
    Middleware to inject a request ID and log incoming request/outgoing response.
    """
    request_id = str(uuid.uuid4())
    with logger.contextualize(request_id=request_id):
        start_time = time.time()
        logger.info(f"Incoming {request.method} {request.url.path}")
        
        response = await call_next(request)
        
        process_time = (time.time() - start_time) * 1000
        logger.info(f"Completed {request.method} {request.url.path} in {process_time:.2f}ms - Status: {response.status_code}")
        
        return response

# CORS setup
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global processor instance
processor = DocumentProcessor(keywords=["invoice", "total", "date", "balance", "tax", "amount"])

async def get_db():
    """Database session dependency."""
    async with AsyncSessionLocal() as session:
        yield session

@app.on_event("startup")
async def startup():
    """Create database tables on startup."""
    with logger.contextualize(request_id="STARTUP"):
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
        logger.info("Database initialized.")

async def process_document_task(record_id: int, file_path: str, filename: str, request_id: str):
    """Background task for heavy document processing with contextual logging."""
    with logger.contextualize(request_id=request_id):
        start_time = time.time()
        logger.info(f"Task started: processing document ID {record_id} ({filename}).")
        
        async with AsyncSessionLocal() as db:
            try:
                # Execute processing
                result = processor.process_file(file_path)
                
                # Extract metadata for easy DB access
                metadata = result.get("metadata", {})
                page_count = metadata.get("page_count")
                char_count = metadata.get("char_count")
                
                # Update record in DB
                stmt = (
                    update(DocumentRecord)
                    .where(DocumentRecord.id == record_id)
                    .values(
                        status="completed",
                        result=result,
                        processing_time=time.time() - start_time,
                        page_count=page_count,
                        char_count=char_count
                    )
                )
                await db.execute(stmt)
                await db.commit()
                logger.success(f"Task completed: document ID {record_id} processed successfully.")
                
            except Exception as e:
                logger.error(f"Task failed: processing ID {record_id}. Error: {str(e)}")
                stmt = (
                    update(DocumentRecord)
                    .where(DocumentRecord.id == record_id)
                    .values(status="failed")
                )
                await db.execute(stmt)
                await db.commit()
            finally:
                if os.path.exists(file_path):
                    os.remove(file_path)

@app.get("/")
async def root():
    return {"message": "Document Processor API v1.0", "status": "online"}

@app.post("/upload")
async def upload_document(
    request: Request,
    background_tasks: BackgroundTasks, 
    file: UploadFile = File(...), 
    db: AsyncSession = Depends(get_db)
):
    """
    Validates file, creates a pending DB record, and schedules a background task for processing.
    """
    request_id = request.scope.get("loguru_context", {}).get("request_id", "UPLOAD")
    
    filename = file.filename
    _, ext = os.path.splitext(filename)
    if ext.lower() not in SUPPORTED_EXTENSIONS:
        logger.warning(f"Rejected file with invalid extension: {filename}")
        raise HTTPException(status_code=400, detail=f"Unsupported file format: {ext}")

    temp_file_path = f"temp_{int(time.time())}_{filename}"
    
    try:
        # Save file temporarily to disk for processing
        with open(temp_file_path, "wb") as buffer:
            content = await file.read()
            if len(content) > MAX_FILE_SIZE_MB * 1024 * 1024:
                raise HTTPException(status_code=413, detail="File size exceeds limit (10MB).")
            buffer.write(content)

        # Create record in database
        new_record = DocumentRecord(
            filename=filename,
            format=ext.lower()[1:],  # Remove dot
            status="pending"
        )
        db.add(new_record)
        await db.commit()
        await db.refresh(new_record)

        # Schedule background task (Passing current request_id for trace persistence)
        background_tasks.add_task(process_document_task, new_record.id, temp_file_path, filename, request_id)
        
        logger.info(f"Upload received: document ID {new_record.id} ({filename}) queued.")
        return {"id": new_record.id, "status": "queued", "filename": filename}

    except Exception as e:
        if os.path.exists(temp_file_path):
            os.remove(temp_file_path)
        logger.error(f"Upload failed: {str(e)}")
        raise HTTPException(status_code=500, detail="Could not initiate document processing.")

@app.get("/history", response_model=List[Dict[str, Any]])
async def get_history(db: AsyncSession = Depends(get_db)):
    """Fetch processing history from the database."""
    result = await db.execute(select(DocumentRecord).order_by(DocumentRecord.processed_at.desc()))
    records = result.scalars().all()
    return [r.to_dict() for r in records]

@app.get("/results/{record_id}")
async def get_results(record_id: int, db: AsyncSession = Depends(get_db)):
    """Fetch processing result for a specific document."""
    stmt = select(DocumentRecord).where(DocumentRecord.id == record_id)
    result = await db.execute(stmt)
    record = result.scalar_one_or_none()
    
    if not record:
        raise HTTPException(status_code=404, detail="Document result not found.")
    
    return record.to_dict()

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
