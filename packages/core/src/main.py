import os
import json
from typing import List, Dict, Any
from loguru import logger
from processor.factory import WorkerFactory
from utils.trie import KeywordExtractor

class DocumentProcessor:
    """
    Main orchestrator for document processing.
    """
    def __init__(self, keywords: List[str] = None):
        self.extractor = KeywordExtractor()
        if keywords:
            for kw in keywords:
                self.extractor.add_keyword(kw)
        logger.info(f"DocumentProcessor initialized with {len(keywords) if keywords else 0} keywords.")

    def process_file(self, file_path: str) -> Dict[str, Any]:
        """
        Process a file and return structured data.
        """
        if not os.path.exists(file_path):
            logger.error(f"File not found: {file_path}")
            raise FileNotFoundError(f"File not found: {file_path}")

        filename = os.path.basename(file_path)
        _, ext = os.path.splitext(file_path)
        
        try:
            logger.info(f"Selecting worker for extension: {ext}")
            worker = WorkerFactory.get_worker(ext)
            
            logger.info(f"Starting extraction for: {filename}")
            with open(file_path, "rb") as f:
                ir = worker.extract(f)
            
            # Refinement: Keyword extraction
            logger.info(f"Refining data: performing keyword extraction on {len(ir.raw_text)} characters.")
            found_keywords = self.extractor.find_all(ir.raw_text)

            # Combine results into structured output
            output = {
                "file": filename,
                "metadata": ir.metadata,
                "entities": {
                    "keywords": found_keywords
                },
                "content": ir.structure
            }
            
            logger.success(f"Successfully processed: {filename}")
            return output
            
        except Exception as e:
            logger.exception(f"Failed to process file {filename}: {str(e)}")
            raise

if __name__ == "__main__":
    # Example usage
    keywords = ["invoice", "balance", "total", "payment", "due"]
    processor = DocumentProcessor(keywords)
    
    # Create a dummy txt file for testing
    test_file = "test_document.txt"
    with open(test_file, "w") as f:
        f.write("Invoice for Services.\nTotal balance is $1000. Please make the payment by the due date.")

    try:
        result = processor.process_file(test_file)
        print(json.dumps(result, indent=2))
    except Exception as e:
        print(f"Error: {e}")
    finally:
        if os.path.exists(test_file):
            os.remove(test_file)
