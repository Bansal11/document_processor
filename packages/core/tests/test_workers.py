import io
import pytest
from src.processor.workers.text_worker import TextWorker

def test_text_worker_extract():
    worker = TextWorker()
    content = b"This is a test document. It has two sentences."
    stream = io.BytesIO(content)
    
    ir = worker.extract(stream)
    
    assert ir.raw_text == "This is a test document. It has two sentences."
    assert ir.metadata["format"] == "txt"
    assert len(ir.structure) == 2
    assert ir.structure[0]["content"] == "This is a test document"
    assert ir.structure[1]["content"] == "It has two sentences"

def test_text_worker_empty_stream():
    worker = TextWorker()
    stream = io.BytesIO(b"")
    
    ir = worker.extract(stream)
    
    assert ir.raw_text == ""
    assert len(ir.structure) == 0
