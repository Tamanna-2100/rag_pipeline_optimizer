# RAG Pipeline Optimizer

An MLOps solution for optimizing Retrieval-Augmented Generation (RAG) pipelines through automated testing and evaluation.

## Features

- **Multiple Pipeline Testing**: Runs 4 different RAG configurations in parallel
- **AI-Powered Evaluation**: GPT-4 judges pipeline outputs on accuracy, relevance, and cost
- **Interactive Dashboard**: Streamlit frontend for document upload and visualization
- **FastAPI Backend**: High-performance REST API
- **Docker Ready**: Containerized deployment

## Architecture

```
Frontend (Streamlit) → FastAPI Backend → RAG Pipelines (x4) → AI Evaluator → Results Dashboard
```

## Quick Start

### Prerequisites
- Python 3.10+
- Docker (optional)
- OpenAI API Key

### Installation

**IMPORTANT:** The import errors you see in VS Code are normal - they'll disappear after installing dependencies!

#### Option 1: One-Command Install (Easiest - Windows)
```bash
install.bat
```

#### Option 2: Standard Install
```bash
# 1. Install dependencies (takes 5-10 minutes)
pip install -r requirements.txt

# 2. Create environment file
cp .env.example .env

# 3. Edit .env and add your OpenAI API key
```

#### Option 3: Docker (Zero Setup)
```bash
cp .env.example .env
# Edit .env with your OPENAI_API_KEY
docker-compose up --build
```

**If you get errors:** See [INSTALL_FIX.md](INSTALL_FIX.md) for solutions

### Running Locally

**Start Backend:**
```bash
uvicorn backend.main:app --reload --port 8000
```

**Start Frontend:**
```bash
streamlit run frontend/app.py
```

### Docker Deployment

```bash
docker-compose up --build
```

## Project Structure

```
Rag_Pipeline/
├── backend/
│   ├── main.py              # FastAPI application
│   ├── pipelines/           # RAG pipeline implementations
│   ├── evaluator/           # AI evaluation logic
│   └── utils/               # Helper functions
├── frontend/
│   └── app.py               # Streamlit application
├── data/                    # Document storage
├── tests/                   # Unit tests
├── Dockerfile
├── docker-compose.yml
└── requirements.txt
```

## Usage

1. Upload documents through the Streamlit interface
2. Enter your question
3. View results from 4 different pipeline configurations
4. Review AI evaluation metrics and cost analysis
5. Select the optimal pipeline for your use case

## Pipeline Configurations

- **Pipeline A**: chunk_size=512, embedder=OpenAI, no reranking
- **Pipeline B**: chunk_size=1024, embedder=OpenAI, no reranking
- **Pipeline C**: chunk_size=512, embedder=Cohere, with reranking
- **Pipeline D**: chunk_size=1024, embedder=Sentence-Transformers, with reranking

## License

MIT
