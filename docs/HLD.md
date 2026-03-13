# High-Level Design (HLD) - Document Processor

## 1. Overview
The Document Processor is a modular application designed to extract structured information from unstructured documents (PDF, Images, Text). The primary goal is to provide a clean, JSON-based output representing the document's content, structure, and identified entities.

## 2. System Architecture
The system follows a **Pipes and Filters** architectural pattern, where each stage transforms the data and passes it to the next.

### 2.1. Component Diagram
```
[User/CLI] -> [Ingestion Layer] -> [Orchestrator]
                                      |
         +----------------------------+-------------------------+
         |                            |                         |
 [PDFWorker (Strategy)]      [OCRWorker (Strategy)]    [TextWorker (Strategy)]
         |                            |                         |
         +----------------------------+-------------------------+
                                      |
                              [Refinement Layer]
                                      |
                              [Schema Validator] -> [JSON Output]
```

## 3. Layered Design

### 3.1. Ingestion Layer
- Responsibilities: File validation, MIME type detection, and initial preprocessing.
- Logic: Validates if the file exists and is within supported size/format limits.

### 3.2. Extraction Layer (Strategy Strategy)
- Responsibilities: Format-specific data extraction.
- Pattern: **Strategy Pattern** is used to encapsulate extraction logic for different file formats.
- Data Flow: Converts the raw file stream into a standardized internal representation (Intermediate Representation - IR).

### 3.3. Refinement Layer (DSA Integration)
- Responsibilities: Data cleaning, entity recognition, and structural mapping.
- Data Structures: Uses **Tries** for O(k) keyword lookups (where k is the length of the keyword).
- Algorithms: Implements **Boyer-Moore** for efficient substring search within extracted text.

### 3.4. Output Layer
- Responsibilities: Serializes the IR into a structured JSON object.
- Validation: Uses **Pydantic** models to ensure the output adheres to a strict schema.

## 4. Key Design Considerations
- **Scalability:** The pipeline can be easily extended with new workers (e.g., MarkdownWorker, OfficeWorker) by implementing the base worker interface.
- **Maintainability:** Separation of concerns between extraction, processing, and output formatting.
- **Performance:** Stream-based processing where possible to minimize memory footprint.
- **Extensibility:** A plugin-like architecture for custom processing rules.

## 5. Security
- **File Sanitization:** All incoming files are checked for malicious content.
- **Resource Limits:** Maximum file size and processing time limits are enforced to prevent DoS.
