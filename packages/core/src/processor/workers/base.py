from abc import ABC, abstractmethod
from typing import BinaryIO, Dict, Any, List
from pydantic import BaseModel

class IntermediateRepresentation(BaseModel):
    """Internal standardized representation of document content."""
    raw_text: str
    metadata: Dict[str, Any]
    structure: List[Dict[str, Any]]

class BaseWorker(ABC):
    """
    Abstract base class for all extraction strategies.
    (Strategy Pattern)
    """
    @abstractmethod
    def extract(self, file_stream: BinaryIO) -> IntermediateRepresentation:
        """Extracts content from a file stream."""
        pass
