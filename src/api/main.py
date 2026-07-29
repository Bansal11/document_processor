from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.responses import JSONResponse
import os
import shutil
import uuid
from typing import List
from src.processor.document_processor import DocumentProcessor

app = FastAPI(title="Smart Doc Scanner API", description="AI-powered OCR for Aadhaar, PAN, and Vouchers")
processor = DocumentProcessor(server_url=os.getenv("OCR_SERVER_URL", "http://127.0.0.1:10000"))

TEMP_DIR = "temp_uploads"
os.makedirs(TEMP_DIR, exist_ok=True)

@app.post("/scan")
async def scan_document(files: List[UploadFile] = File(...)):
    """
    Upload one or more images (or pages of a document) to scan and extract information.
    """
    saved_paths = []
    try:
        for file in files:
            file_extension = os.path.splitext(file.filename)[1].lower()
            if file_extension not in [".jpg", ".jpeg", ".png", ".webp"]:
                continue
            
            file_id = str(uuid.uuid4())
            temp_path = os.path.join(TEMP_DIR, f"{file_id}{file_extension}")
            
            with open(temp_path, "wb") as buffer:
                shutil.copyfileobj(file.file, buffer)
            saved_paths.append(temp_path)

        if not saved_paths:
            raise HTTPException(status_code=400, detail="No valid images uploaded.")

        # Process document using Hierarchical Contextual Parsing
        # If multiple files, pass as list
        input_arg = saved_paths[0] if len(saved_paths) == 1 else saved_paths
        result = processor.process_hierarchical(input_arg)
        return JSONResponse(content=result)
    
    except Exception as e:
        return JSONResponse(status_code=500, content={"error": str(e)})
    finally:
        # Cleanup
        for path in saved_paths:
            if os.path.exists(path):
                os.remove(path)

@app.get("/health")
async def health_check():
    return {"status": "healthy"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
