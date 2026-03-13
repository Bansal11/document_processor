# Low-Level Design (LLD) - Document Processor

## 1. Class Diagram
```mermaid
classDiagram
    class DocumentProcessor {
        -ingestion_layer
        -orchestrator
        +process(file_path: str) JSON
    }

    class WorkerFactory {
        +get_worker(file_extension: str) BaseWorker
    }

    class BaseWorker {
        <<interface>>
        +extract(file_stream: BinaryIO) IntermediateRepresentation
    }

    class PDFWorker {
        +extract(file_stream: BinaryIO) IntermediateRepresentation
    }

    class TextWorker {
        +extract(file_stream: BinaryIO) IntermediateRepresentation
    }

    class IntermediateRepresentation {
        +raw_text: str
        +metadata: dict
        +structure: list
    }

    class TrieNode {
        +children: dict
        +is_end: bool
    }

    class KeywordExtractor {
        -trie: TrieNode
        +add_keyword(keyword: str)
        +find_all(text: str) list
    }

    DocumentProcessor --> WorkerFactory
    WorkerFactory ..> BaseWorker
    BaseWorker <|-- PDFWorker
    BaseWorker <|-- TextWorker
    PDFWorker ..> IntermediateRepresentation
    TextWorker ..> IntermediateRepresentation
    DocumentProcessor --> KeywordExtractor
```

## 2. Design Patterns

### 2.1. Strategy Pattern
The `BaseWorker` interface defines the `extract` method, which is implemented by concrete worker classes (`PDFWorker`, `TextWorker`, etc.). The `DocumentProcessor` uses these strategies interchangeably.

### 2.2. Factory Pattern
The `WorkerFactory` encapsulates the logic for selecting the appropriate `BaseWorker` based on the file extension. This keeps the `DocumentProcessor` decoupled from specific worker implementations.

### 2.3. Singleton (Optional)
The `KeywordExtractor` could be implemented as a Singleton if a global entity list is used across multiple document processing requests.

## 3. Data Structures & Algorithms

### 3.1. Trie (Prefix Tree)
- **Use Case:** Efficiently identifying predefined keywords (e.g., "Invoice", "Balance", "Due Date") within the extracted text.
- **Complexity:**
  - Insertion: O(L), where L is the length of the keyword.
  - Search: O(L), independent of the number of keywords stored.

### 3.2. Boyer-Moore Search
- **Use Case:** Finding specific patterns or substrings that aren't fixed keywords (e.g., regex-like matches for IDs).
- **Complexity:** Best case O(n/m), where n is text length and m is pattern length.

## 4. Sequence Diagram
```mermaid
sequenceDiagram
    participant U as User
    participant DP as DocumentProcessor
    participant WF as WorkerFactory
    participant BW as BaseWorker
    participant KE as KeywordExtractor

    U->>DP: process("document.pdf")
    DP->>WF: get_worker(".pdf")
    WF-->>DP: PDFWorker
    DP->>BW: extract(file_stream)
    BW-->>DP: IntermediateRepresentation
    DP->>KE: find_all(ir.raw_text)
    KE-->>DP: list of keywords
    DP->>DP: refine & format
    DP-->>U: JSON output
```
