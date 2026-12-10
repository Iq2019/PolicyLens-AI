# PolicyLens AI

### An Advanced Multi-Agent Policy Intelligence and Legislative Analysis System

PolicyLens AI is an AI-powered policy analysis platform designed to help users examine policy documents, legislation, government reports, white papers, and related materials.

It combines document processing, multi-agent analysis, evidence retrieval, comparative analysis, and report generation in one application.

## Key Features

### Document Processing
- Upload and process PDF, DOCX, and TXT documents.
- Extract text from supported documents.
- OCR support for scanned documents.
- Generate document-processing metadata.

### Standard Policy Analysis
The primary LangGraph workflow coordinates:
- Document processing
- Policy analysis
- Stakeholder impact
- Evidence verification
- Comparative policy analysis
- Recommendations
- Report generation

### Extended Policy Intelligence
The specialist workflow includes 13 analytical agents:

1. Executive Summary
2. Policy Objectives
3. Key Provisions
4. Strengths and Weaknesses
5. Risk Assessment
6. Bias Assessment
7. SDG Alignment
8. Implementation Challenges
9. Monitoring Indicators
10. Priority Recommendations
11. Policy Themes
12. Economic Impact
13. Social Impact

### Additional Capabilities
- Semantic document question answering using FAISS.
- External evidence retrieval using Tavily.
- Academic reference integration through Crossref.
- SQLite document-upload metadata persistence.
- FastAPI document-processing endpoints.
- Interactive Streamlit dashboard.
- Specialist output metrics and visualizations.
- Report generation.

## Technology Stack

| Component | Technology |
|---|---|
| Frontend | Streamlit |
| API | FastAPI |
| Workflow orchestration | LangGraph |
| AI models | OpenAI |
| Semantic search | FAISS |
| Data processing | Python, Pandas, NumPy |
| Database | SQLite, SQLAlchemy |
| Evidence retrieval | Tavily |
| Academic references | Crossref |
| Document processing | PyMuPDF, python-docx |
| OCR | Tesseract, pytesseract |
| Visualization | Plotly, Streamlit |
| Deployment configuration | Docker, Docker Compose |

## Project Structure

```text
PolicyLensAI/
├── backend/
│   ├── agents/
│   ├── api/
│   ├── services/
│   ├── main.py
│   ├── database.py
│   ├── workflow.py
│   └── intelligence_workflow.py
├── frontend/
│   └── app.py
├── config/
├── data/
│   ├── uploads/
│   ├── vector_store/
│   └── intelligence_outputs/
├── logs/
├── notebooks/
├── reports/
├── tests/
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
├── .env.example
└── README.md
```

Some directories are created or populated when the application runs.

## Requirements

- Python 3.11
- pip
- An OpenAI API key for AI-powered analysis
- A Tavily API key for external evidence retrieval
- Tesseract OCR installed for scanned-document OCR

## Local Installation

### 1. Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd PolicyLensAI
```

Replace the placeholder with your actual repository URL.

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate it:

Windows:
```bash
.venv\Scripts\activate
```

Linux/macOS:
```bash
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Configure environment variables

Copy `.env.example` to `.env` and add your own API keys.

Never commit `.env` or expose API keys in source code.

### 5. Start the Streamlit dashboard

From the project root:

```bash
streamlit run frontend/app.py
```

The dashboard normally opens at:

`http://localhost:8501`

### 6. Start the FastAPI backend

Open another terminal from the project root:

```bash
uvicorn backend.main:app --host 0.0.0.0 --port 8000
```

API base URL:

`http://localhost:8000`

Interactive API documentation:

`http://localhost:8000/docs`

Health endpoint:

`http://localhost:8000/health`

Document endpoints are registered under `/api/documents`. Refer to the interactive API documentation for their exact operations and request formats.

## Environment Variables

| Variable | Purpose |
|---|---|
| `OPENAI_API_KEY` | OpenAI model access |
| `TAVILY_API_KEY` | External evidence retrieval |
| `DATABASE_URL` | Database connection string |

See `.env.example` for the configuration template.

## Docker Deployment

The project includes a Dockerfile and Docker Compose configuration.

### 1. Configure environment variables

Create a `.env` file in the project root and configure the required API keys.

### 2. Build and start services

```bash
docker compose up --build
```

### 3. Access the application

- Streamlit dashboard: `http://localhost:8501`
- FastAPI backend: `http://localhost:8000`
- API documentation: `http://localhost:8000/docs`

Stop the services:

```bash
docker compose down
```

The Compose configuration defines separate API and dashboard services and mounts data, reports, and logs as persistent local directories.

**Deployment note:** Docker configuration is included in the project. A successful Docker build and runtime deployment should be verified in the target environment before claiming a production deployment.

## Running Tests

Run the available automated tests from the project root:

```bash
pytest -q
```

The current project includes `tests/test_phase11.py`.

## Security and Data Handling

- Keep API keys in environment variables.
- Do not commit `.env` files or credentials.
- Keep generated databases, uploaded documents, reports, and logs out of public repositories unless intentionally sanitized.
- Review document access and API security settings before public deployment.
- Do not use sample or test data containing confidential information in public demonstrations.

## Current Verification Status

The development verification completed on December 10, 2026, included:

- Python syntax validation across 47 Python files.
- Successful imports of core backend modules.
- Successful construction of the standard and specialist workflows.
- Registration of all 13 specialist agents.
- Saved specialist outputs verified at 13/13.
- SQLite database connectivity verified.
- Automated regression tests: 6 passed.
- PyMuPDF import migration verified, followed by another successful 6-test run.

These checks demonstrate the tested development state. They do not independently establish production readiness, public hosting, or a successful Docker deployment.

## 
## Deployment and Final Verification Status

### Completed
- [x] Sanitized project pushed to GitHub.
- [x] Docker image successfully built and published to Docker Hub.
- [x] GitHub Actions Docker publishing workflow verified.
- [x] Streamlit production secrets configured securely.
- [x] Document uploads and OCR tested in the live Streamlit deployment.
- [x] Demonstration video recorded and submitted.
- [x] GitHub repository and live application links submitted.

### Deployment Notes
- Streamlit dashboard is publicly deployed.
- FastAPI backend is included in the repository but has not been independently deployed to Render.
- Docker Compose configuration is included. Running both services together in a deployment environment remains unverified.

### Project Links
- GitHub: https://github.com/Iq2019/PolicyLens-AI
- Docker Hub: https://hub.docker.com/r/iqrarz2019/policylens-ai
- Live Application: https://policylens-ai-j5qj4pfdrexavuqzivvxfu.streamlit.app/
- Google Drive Link: https://drive.google.com/drive/folders/1hTc3CMDH7z-nldeD928Qz0mPAPM8GI7-?usp=sharing


## Project

**PolicyLens AI**  
An Advanced Multi-Agent Policy Intelligence and Legislative Analysis System.
