import PyPDF2
from typing import BinaryIO
from .base import BaseWorker, IntermediateRepresentation

class PDFWorker(BaseWorker):
    """
    Concrete strategy for extracting content from PDF files.
    """
    def extract(self, file_stream: BinaryIO) -> IntermediateRepresentation:
        """
        Reads a PDF file stream and returns standardized IR.
        """
        reader = PyPDF2.PdfReader(file_stream)
        text = ""
        for page in reader.pages:
            text += page.extract_text() + "\n"
        
        # Basic structural analysis (pages)
        structure = [{"type": "page", "number": i+1, "content": page.extract_text()} 
                     for i, page in enumerate(reader.pages)]
        
        return IntermediateRepresentation(
            raw_text=text,
            metadata={
                "format": "pdf",
                "page_count": len(reader.pages),
                "info": dict(reader.metadata or {})
            },
            structure=structure
        )
