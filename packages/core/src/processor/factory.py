from typing import Dict, Type
from .workers.base import BaseWorker
from .workers.text_worker import TextWorker
from .workers.pdf_worker import PDFWorker

class WorkerFactory:
    """
    Factory for creating workers based on file extensions.
    (Factory Pattern)
    """
    _workers: Dict[str, Type[BaseWorker]] = {
        ".txt": TextWorker,
        ".pdf": PDFWorker,
    }

    @staticmethod
    def get_worker(file_extension: str) -> BaseWorker:
        """
        Returns a concrete worker instance for a given file extension.
        """
        worker_class = WorkerFactory._workers.get(file_extension.lower())
        if not worker_class:
            raise ValueError(f"No worker registered for extension: {file_extension}")
        
        return worker_class()
