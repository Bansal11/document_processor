# PLAN.md - Development Roadmap (Monorepo)

## Project Vision
To build a production-grade Document Processor Monorepo that showcases advanced software engineering, DSA, and a full-stack interactive experience.

---

## Phase 1: Architecture & Scaffolding (Complete)
- [x] Project Structure Setup.
- [x] HLD/LLD Documentation.
- [x] Basic Workers (Text, PDF) & Trie-based extraction.

## Phase 2: Monorepo Transition (Complete)
- [x] **Restructure:** Move core logic to `packages/core`.
- [x] **API Inception:** Initialize `apps/api` using **FastAPI**.
- [x] **Web Inception:** Initialize `apps/web` using **Next.js** and **Tailwind CSS**.

## Phase 3: Backend API & Persistence (Complete)
- [x] **Upload Endpoint:** `POST /upload` for immediate processing.
- [x] **Database Integration:** Setup **SQLite** with **SQLAlchemy** (async) to store processing history.
- [x] **Background Tasks:** Used FastAPI `BackgroundTasks` for asynchronous document processing.
- [x] **Security:** Implemented file size validation (10MB) and extension checks.
- [x] **Logging:** Implemented structured logging using **Loguru**.

## Phase 4: Frontend UI Enhancement (Complete)
- [x] **Basic Uploader:** Functional file selection and upload logic.
- [x] **Processing Dashboard:** List of previously processed documents with real-time polling.
- [x] **JSON Viewer:** Interactive view to explore extracted structured data.
- [x] **Responsive Design:** Polished UI using Tailwind CSS.

## Phase 5: Advanced Logic & DSA Optimization
- [ ] **Aho-Corasick:** Implement for simultaneous multi-pattern matching in `packages/core`.
- [ ] **Boyer-Moore:** Implement for fast single-pattern searching (as specified in HLD).
- [ ] **OCR Worker:** Adding image support via Tesseract and `pytesseract`.
- [ ] **Schema Evolution:** Support for custom extraction templates via JSON schemas.

## Phase 6: Testing & Quality Assurance
- [ ] **TDD for Core:** Unit tests for new DSA implementations.
- [ ] **API Integration Tests:** Using `TestClient` to verify endpoints.
- [ ] **Frontend Tests:** Component tests for the dashboard and uploader.
- [ ] **Load Testing:** Benchmark extraction speed with large (100MB+) PDF files.

## Phase 7: DevOps & Deployment (Complete)
- [x] **Dockerization:** Multi-stage Dockerfiles for `api` and `web`.
- [x] **Orchestration:** `docker-compose.yml` for local full-stack environment.
- [x] **Deployment Strategy:** Documented minimal-cost, on-demand strategy using Google Cloud Run.
