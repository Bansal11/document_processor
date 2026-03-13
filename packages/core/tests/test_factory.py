import pytest
from src.processor.factory import WorkerFactory
from src.processor.workers.text_worker import TextWorker
from src.processor.workers.pdf_worker import PDFWorker

def test_factory_returns_text_worker():
    worker = WorkerFactory.get_worker(".txt")
    assert isinstance(worker, TextWorker)

def test_factory_returns_pdf_worker():
    worker = WorkerFactory.get_worker(".pdf")
    assert isinstance(worker, PDFWorker)

def test_factory_invalid_extension():
    with pytest.raises(ValueError):
        WorkerFactory.get_worker(".exe")
