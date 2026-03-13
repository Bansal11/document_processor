# Document Processor Monorepo

An enterprise-grade, high-performance document analysis system designed to extract structured JSON data from unstructured documents (PDF, Text). Built with a focus on **High-Level Design (HLD)**, **Low-Level Design (LLD)**, and optimized **Data Structures and Algorithms (DSA)**.

## 🚀 Features

- **Monorepo Architecture**: Clean separation between core processing logic, REST API, and Frontend.
- **Asynchronous Pipeline**: Scalable background processing using FastAPI `BackgroundTasks`.
- **Strategy & Factory Patterns**: Extensible worker system to support multiple file formats (PDF, TXT).
- **DSA Optimized**: Trie (Prefix Tree) for O(N) multi-keyword extraction.
- **Persistence**: Full processing history tracked via SQLite with SQLAlchemy (Async).
- **Docker Ready**: Fully containerized backend and frontend with multi-stage builds.
- **CI/CD Pipelines**: Automated GitHub Actions for unit testing, linting, Docker image building, and deployment to Google Cloud Run / Vercel.
- **Structured Logging**: Contextual logging with `request_id` tracing across API and background tasks using **Loguru**.
- **Modern UI**: Next.js 14 frontend with Tailwind CSS and a real-time history dashboard.

---

## 🏗️ Project Structure

```text
.
├── .github/          # GitHub Actions CI/CD workflows
├── apps/
│   ├── api/          # FastAPI Backend (Port 8000/8002)
│   └── web/          # Next.js Frontend (Port 3000/3001)
├── packages/
│   └── core/         # Core Processing Engine (Shared Package)
├── docs/             # Comprehensive Documentation
│   ├── HLD.md        # High-Level Design
│   ├── LLD.md        # Low-Level Design
│   └── PRODUCT.md    # Product Vision & User Guide
├── docker-compose.yml # Docker Orchestration
└── GEMINI.md         # Context for AI Agents
```

---

## 🚦 Getting Started (Docker - Recommended)

### 1. Build and Run
```bash
docker compose up --build -d
```
*   **Frontend**: `http://localhost:3001`
*   **Backend API**: `http://localhost:8002`

---

## 📖 Documentation

- **Product & Vision**: See [docs/PRODUCT.md](docs/PRODUCT.md)
- **Technical Design**: See [docs/HLD.md](docs/HLD.md) and [docs/LLD.md](docs/LLD.md)
- **Interactive API Docs**: 
    - Swagger UI: `http://localhost:8002/docs`
    - ReDoc: `http://localhost:8002/redoc`

---

## 🌍 Deployment Strategy (Minimal Cost)

- **Backend (FastAPI)**: Deploy via **Google Cloud Run** (Scales to zero, $0 when idle).
- **Frontend (Next.js)**: Deploy via **Vercel** (Excellent free tier).
- **Persistence**: SQLite in a persistent volume or Google Cloud Storage for assets.

---

## 📝 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/` | Health check. |
| `POST` | `/upload` | Upload PDF/TXT for background processing. |
| `GET` | `/history` | Fetch list of all processed documents. |
| `GET` | `/results/{id}` | Get structured JSON result for a specific doc. |

---

## 🛠️ Development

### Logging Standards
We use **Loguru** for structured logging. Every request is assigned a unique `request_id` which is propagated to background tasks for end-to-end traceability.

```python
from loguru import logger
with logger.contextualize(request_id=request_id):
    logger.info("Processing document...")
```

## 📈 Roadmap
Refer to [PLAN.md](PLAN.md) for implementation phases.

## 📄 License
MIT
