# GEMINI.md - Document Processor Monorepo

## Project Overview
**Document Processor** is a high-performance monorepo for automated document analysis and structured data extraction. It follows a modular architecture, exposing both a **FastAPI** backend and a **Next.js** frontend to provide an interactive document processing experience.

### Core Architecture (Monorepo)
- **`packages/core`:** The extraction engine (PDF/Text workers, DSA-focused refinement).
- **`apps/api`:** FastAPI-powered REST API for document ingestion and JSON output.
- **`apps/web`:** Next.js frontend with Tailwind CSS for drag-and-drop file processing.

### Tech Stack
- **Backend API:** Python 3.12+, **FastAPI**, **Pydantic**, `PyPDF2`.
- **Frontend:** **Next.js**, **TypeScript**, **Tailwind CSS**.
- **Logging:** **Loguru** for structured and contextual tracing.
- **Persistence:** **SQLite** with **SQLAlchemy** (async).
- **Infrastructure:** **Docker**, **Docker Compose**, **GitHub Actions (CI/CD)**.

## Roadmap
Refer to [PLAN.md](PLAN.md) for detailed phases and technical milestones.

## Documentation Structure
- `README.md`: Entry point for developers and quick setup.
- `docs/PRODUCT.md`: Vision, problem statement, and user guide.
- `docs/HLD.md`: High-Level architectural design.
- `docs/LLD.md`: Low-Level design, patterns, and DSA details.
- `PLAN.md`: Active development roadmap.

## CI/CD Pipelines
- **CI**: Automated linting (`ruff`, `eslint`) and testing (`pytest`) runs on PRs and pushes to `main`.
- **CD**: Automated building and deployment to **Google Cloud Run** and **Vercel** when merged to `main`.

## Logging & Tracing Standards
We utilize **Loguru** for all logging.
1.  **Request ID**: Every incoming request must be assigned a `request_id`.
2.  **Contextualization**: Use `logger.contextualize(request_id=...)` to ensure logs are traced through background tasks.
3.  **Rotation**: Logs are stored in `apps/api/logs/` and rotated at 500MB.

## Building and Running (Docker)
1. `docker compose up --build -d`
2. Access Frontend: `http://localhost:3001`
3. Access API: `http://localhost:8002`

## Development Conventions
- **Monorepo Separation:** Keep UI logic in `apps/web` and heavy processing in `packages/core`.
- **API First:** All frontend interactions should happen via documented API endpoints in `apps/api`.
- **Type Safety**: Use TypeScript for the frontend and Pydantic for the backend.
- **Testing**: Always add unit tests for any new extraction logic in `packages/core/tests`.
