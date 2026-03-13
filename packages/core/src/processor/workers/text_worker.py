from typing import BinaryIO, Dict, Any
from .base import BaseWorker, IntermediateRepresentation

class TextWorker(BaseWorker):
    """
    Concrete strategy for extracting content from plain text files.
    """
    def extract(self, file_stream: BinaryIO) -> IntermediateRepresentation:
        """
        Reads a plain text file stream and returns standardized IR.
        """
        raw_text = file_stream.read().decode("utf-8")
        
        # Simple structural analysis (sentences)
        sentences = [s.strip() for s in raw_text.split(".") if s.strip()]
        structure = [{"type": "sentence", "content": s} for s in sentences]
        
        return IntermediateRepresentation(
            raw_text=raw_text,
            metadata={"format": "txt", "char_count": len(raw_text)},
            structure=structure
        )
