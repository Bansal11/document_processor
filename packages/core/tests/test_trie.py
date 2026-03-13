import pytest
from src.utils.trie import KeywordExtractor

def test_trie_extract_keywords():
    extractor = KeywordExtractor()
    extractor.add_keyword("invoice")
    extractor.add_keyword("total")
    
    text = "The total for this invoice is $100."
    found = extractor.find_all(text)
    
    assert "invoice" in found
    assert "total" in found
    assert len(found) == 2

def test_trie_case_insensitivity():
    extractor = KeywordExtractor()
    extractor.add_keyword("INVOICE")
    
    text = "the invoice is here"
    found = extractor.find_all(text)
    
    assert "INVOICE" in found

def test_trie_empty_text():
    extractor = KeywordExtractor()
    extractor.add_keyword("test")
    
    assert extractor.find_all("") == []
    assert extractor.find_all(None) == []

def test_trie_no_matches():
    extractor = KeywordExtractor()
    extractor.add_keyword("payment")
    
    text = "Hello world"
    assert extractor.find_all(text) == []
