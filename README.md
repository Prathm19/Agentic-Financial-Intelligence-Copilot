# Agentic Financial Intelligence & Analytics Copilot

An AI-powered financial research and analytics platform that combines structured financial data analysis, Retrieval-Augmented Generation (RAG), and multi-agent orchestration to answer financial questions using company financial statements and annual reports.

The application runs locally using Docker, PostgreSQL, Qdrant, and Ollama.

## Overview

The Financial Intelligence Copilot is designed to bring financial analytics and AI-powered research into a unified application.

It combines two complementary capabilities:

- **Structured financial analytics:** Retrieves financial statement data from PostgreSQL and calculates important financial KPIs.
- **Narrative financial research:** Retrieves relevant information from annual reports using vector search and generates contextual answers using a locally hosted Large Language Model.

LangGraph coordinates the different agents, while FastAPI exposes the application through REST APIs and React provides the user interface.

## Key Features

- Multi-agent architecture using LangGraph.
- Intelligent question routing.
- SQL-based financial data retrieval.
- Automated financial KPI calculations.
- Retrieval-Augmented Generation using annual reports.
- Semantic document retrieval using Sentence Transformers.
- Vector search using Qdrant.
- Local LLM inference using Ollama.
- Financial response validation.
- Source-aware narrative research.
- Interactive React dashboard.
- REST API integration using FastAPI.
- Docker-based local deployment.
- Persistent PostgreSQL and Qdrant storage.

## Technology Stack

| Component | Technology |
|---|---|
| Programming Language | Python 3.11 |
| Backend | FastAPI |
| Frontend | React, Vite |
| Agent Orchestration | LangGraph |
| LLM Integration | Ollama |
| Language Model | Llama 3.1 8B |
| RAG Framework | Custom RAG pipeline |
| Embedding Model | all-MiniLM-L6-v2 |
| Vector Database | Qdrant |
| Relational Database | PostgreSQL |
| Data Processing | Pandas, NumPy |
| Containerization | Docker, Docker Compose |
| API Communication | REST API |

## System Architecture

```mermaid
flowchart TB
    U[User] --> F[React Frontend]
    F --> API[FastAPI Backend]

    API --> G[LangGraph Workflow]

    G --> R[Router Agent]

    R --> SQL[SQL Agent]
    R --> AN[Analytics Agent]
    R --> RG[RAG Agent]

    SQL --> DB[(PostgreSQL)]
    AN --> DB

    RG --> E[Sentence Transformer]
    E --> Q[(Qdrant Vector Database)]
    RG --> L[Ollama - Llama 3.1 8B]

    SQL --> V[Validation Agent]
    AN --> V
    RG --> V

    V --> RES[Response Agent]
    RES --> API
    API --> F
    F --> U
```

## Agentic Workflow

The application uses a multi-agent workflow orchestrated through LangGraph.

### 1. Router Agent
Analyzes the incoming question and determines which agents are required.

### 2. SQL Agent
Retrieves structured financial information from PostgreSQL.

### 3. Analytics Agent
Calculates financial indicators and evaluates company performance.

### 4. RAG Agent
Retrieves relevant annual-report passages using semantic search and generates contextual answers using the local LLM.

### 5. Validation Agent
Validates the generated results before they are passed to the response stage.

### 6. Response Agent
Combines the available results into a final response.

The workflow executes the relevant agents according to the question rather than requiring every agent to run for every request.

## Financial Analytics

The analytics component supports financial performance evaluation using structured financial statement data.

Implemented indicators include:

- Net Profit Margin
- Return on Assets (ROA)
- Return on Equity (ROE)
- Current Ratio
- Quick Ratio
- Asset Turnover
- Operating Cash Flow to Net Income
- Cash to Current Liabilities

Financial values are stored in PostgreSQL, and calculations are performed through the analytics modules.

## Retrieval-Augmented Generation

The RAG engine supports narrative financial research using annual reports.

### Processing workflow

1. Annual reports are processed and their text is extracted.
2. Documents are cleaned and divided into chunks.
3. Text chunks are converted into vector embeddings.
4. Embeddings and associated metadata are stored in Qdrant.
5. User questions are converted into embeddings.
6. Relevant document chunks are retrieved through semantic search.
7. Retrieved context is passed to the local LLM.
8. The generated response includes relevant source information.

### RAG components

- Embedding model: all-MiniLM-L6-v2
- Vector database: Qdrant
- LLM runtime: Ollama
- LLM: Llama 3.1 8B

## Project Structure

```text
Financial_Intelligence_Copilot/
│
├── frontend/
│   ├── src/
│   │   ├── services/
│   │   ├── App.jsx
│   │   ├── App.css
│   │   └── main.jsx
│   ├── Dockerfile
│   └── nginx.conf
│
├── src/
│   ├── agents/
│   │   ├── analytics_agent.py
│   │   ├── rag_agent.py
│   │   ├── response_agent.py
│   │   ├── router_agent.py
│   │   ├── sql_agent.py
│   │   └── validation_agent.py
│   │
│   ├── analytics/
│   ├── api/
│   ├── database/
│   ├── graph/
│   ├── ingestion/
│   ├── queries/
│   └── retrieval/
│
├── tests/
├── evaluation/
├── scripts/
├── docs/
├── docker/
│
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
├── requirements-docker.txt
├── .dockerignore
└── .gitignore
```

## Local Setup and Execution

### Prerequisites

Install the following:

- Python 3.11
- Docker Desktop
- Node.js
- Ollama

### 1. Clone the repository

```bash
git clone <YOUR_GITHUB_REPOSITORY_URL>
cd Financial_Intelligence_Copilot
```

### 2. Configure environment variables

Create a local `.env` file using the sanitized `.env.example` as a template.

Configure the PostgreSQL credentials and application settings.

Never commit `.env` or other files containing secrets.

### 3. Start Ollama

Install and start Ollama on the host machine.

Pull the required model:

```bash
ollama pull llama3.1:8b
```

The Docker backend connects to the host Ollama service through:

```text
http://host.docker.internal:11434
```

### 4. Start the Docker application

From the project root:

```bash
docker compose up -d --build
```

Check service status:

```bash
docker compose ps
```

### 5. Access the application

Frontend:

```text
http://localhost:8080/
```

Backend health:

```text
http://localhost:8080/health
```

Stop the application:

```bash
docker compose down
```

To stop the application without deleting persistent database volumes:

```bash
docker compose down
```

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/health` | Backend and database health |
| GET | `/companies` | Retrieve available companies |
| GET | `/api/v1/analytics/{ticker}/years` | Available financial years |
| GET | `/api/v1/analytics/{ticker}/{financial_year}` | Financial analytics |
| POST | `/api/v1/chat` | AI-powered financial research |

### Example chat request

```json
{
  "question": "What are TCS's artificial intelligence and technology initiatives?"
}
```

Endpoint:

```text
POST /api/v1/chat
```

## Current Data Coverage

The current implementation has the following verified data coverage:

| Data Component | Coverage |
|---|---|
| Financial statement database | TCS FY2024-25 |
| Financial metrics | 51 |
| Registered companies | 5 |
| Annual-report RAG corpus | TCS FY2024-25 and FY2025-26 |
| Vector database | 3,462 indexed points |

**Important:** The five registered companies do not imply that financial statements for all five companies have been ingested. The current structured financial analytics dataset covers TCS FY2024-25.

## Testing and Evaluation

The project includes automated tests and evaluation components.

Testing covers:

- Agent workflow behaviour.
- Financial calculation logic.
- API functionality.
- RAG retrieval and response generation.
- Response validation.
- Docker service integration.

The application has undergone end-to-end testing, including:

- Docker service health checks.
- PostgreSQL connectivity.
- Company API testing.
- Financial analytics API testing.
- RAG chat API testing.
- Frontend functionality verification.

## Deployment Architecture

The application is designed for local execution using Docker Compose.

| Service | Responsibility |
|---|---|
| Frontend | React application served through Nginx |
| Backend | FastAPI and LangGraph workflow |
| PostgreSQL | Structured financial data |
| Qdrant | Vector storage and semantic retrieval |
| Ollama | Local LLM inference |

PostgreSQL and Qdrant use persistent Docker storage.

Ollama runs separately on the host machine and is accessed by the backend container.

## Future Improvements

- Expand financial statement coverage across additional companies and financial years.
- Improve automated financial statement extraction and validation.
- Add historical financial trend analysis.
- Improve RAG retrieval evaluation and source attribution.
- Optimize local LLM inference latency.
- Introduce more advanced financial reasoning agents.
- Improve frontend analytics and visualization capabilities.
- Add more comprehensive monitoring and evaluation.

## Project Objective

The objective of this project is to demonstrate how agentic AI, financial data engineering, RAG, structured analytics, and locally hosted LLMs can be integrated into a practical financial intelligence application.

---

**Built with Python, FastAPI, LangGraph, PostgreSQL, Qdrant, Ollama, React, and Docker.**
