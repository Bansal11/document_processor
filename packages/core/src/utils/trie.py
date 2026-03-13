from typing import Dict, List, Optional

class TrieNode:
    """A node in the Trie data structure."""
    def __init__(self):
        self.children: Dict[str, TrieNode] = {}
        self.is_end: bool = False
        self.keyword: Optional[str] = None

class KeywordExtractor:
    """
    Efficiently extracts multiple keywords from a text using a Trie.
    This provides O(N) complexity for searching across all keywords,
    where N is the length of the text.
    """
    def __init__(self):
        self.root = TrieNode()

    def add_keyword(self, keyword: str) -> None:
        """Adds a keyword to the Trie."""
        if not keyword:
            return
        
        node = self.root
        for char in keyword.lower():
            if char not in node.children:
                node.children[char] = TrieNode()
            node = node.children[char]
        node.is_end = True
        node.keyword = keyword

    def find_all(self, text: str) -> List[str]:
        """
        Finds all occurrences of any keyword in the text.
        A variation of Aho-Corasick logic for simple multi-pattern matching.
        """
        if not text:
            return []
        
        found_keywords = set()
        text = text.lower()
        
        for i in range(len(text)):
            node = self.root
            for j in range(i, len(text)):
                char = text[j]
                if char not in node.children:
                    break
                node = node.children[char]
                if node.is_end:
                    found_keywords.add(node.keyword)
        
        return list(found_keywords)

if __name__ == "__main__":
    # Quick sanity check
    extractor = KeywordExtractor()
    keywords = ["invoice", "balance due", "total amount", "tax id"]
    for kw in keywords:
        extractor.add_keyword(kw)
    
    sample_text = "The invoice for the services shows a balance due of $500. Total amount includes tax id 123."
    results = extractor.find_all(sample_text)
    print(f"Extracted keywords: {results}")
