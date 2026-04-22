# ChatBot MLOps: Production-Ready Hybrid LLM+RAG Chatbot

A comprehensive MLOps structure for building, training, evaluating, and deploying a hybrid chatbot that combines large language models (LLM) with retrieval-augmented generation (RAG) on Google Cloud Platform (GCP).

## 🎯 Overview

This project implements a production-grade MLOps architecture for a chatbot that:
- **Leverages LLMs**: Uses Google Vertex AI Gemini API for intelligent responses
- **Employs RAG**: Retrieves relevant context from a knowledge base for grounded answers
- **Scales intelligently**: Serverless deployment on Cloud Run with auto-scaling
- **Tracks experiments**: MLflow and Vertex AI Experiments for reproducibility
- **Monitors performance**: Cloud Logging, Tracing, and custom dashboards
- **Ensures quality**: Automated evaluation, testing, and validation pipelines
- **Maintains security**: Secret Manager, Workload Identity, and RBAC

## 📁 Project Structure

```
Proyecto_integrador/
├── src/                          # Source code
│   ├── app/                      # FastAPI application
│   │   ├── __init__.py
│   │   ├── main.py              # Application entry point
│   │   ├── dependencies.py      # FastAPI dependencies (auth, db, etc)
│   │   └── routers/             # API route handlers
│   ├── rag/                      # RAG (Retrieval-Augmented Generation)
│   │   ├── __init__.py
│   │   ├── retriever.py         # Vector search & document retrieval
│   │   ├── document_store.py    # Vector store management
│   │   └── embeddings.py        # Embedding generation
│   ├── llm/                      # LLM Integration
│   │   ├── __init__.py
│   │   ├── gemini_client.py     # Vertex AI Gemini API client
│   │   ├── prompt_templates.py  # Prompt engineering
│   │   └── response_formatter.py # Response post-processing
│   └── utils/                    # Utility functions
│       ├── __init__.py
│       ├── config.py            # Configuration management
│       ├── logging.py           # Logging setup
│       └── gcp.py               # GCP utilities
├── data/                         # Data directory
│   ├── raw/                      # Raw data sources
│   └── processed/                # Processed/chunked documents
├── pipelines/                    # Data & ML Pipelines
│   ├── __init__.py
│   ├── data_pipeline.py         # ETL & data preprocessing
│   └── evaluation_pipeline.py   # Batch evaluation jobs
├── models/                       # Model artifacts
│   ├── checkpoints/              # Model checkpoints
│   └── artifacts/                # Saved models & weights
├── evaluation/                   # Model Evaluation
│   ├── __init__.py
│   ├── evaluator.py             # Evaluation framework
│   ├── metrics.py               # Custom evaluation metrics
│   └── datasets/                # Evaluation datasets
├── monitoring/                   # Monitoring & Observability
│   ├── __init__.py
│   ├── observability.py         # Telemetry setup
│   ├── dashboards.py            # Dashboard definitions
│   └── alerts.py                # Alert configurations
├── config/                       # Configuration files
│   ├── dev.yaml                 # Development environment
│   ├── prod.yaml                # Production environment
│   └── base.yaml                # Base configuration
├── tests/                        # Test Suite
│   ├── unit/                     # Unit tests
│   └── integration/              # Integration tests
├── terraform/                    # Infrastructure as Code
│   ├── main.tf                  # Main configuration
│   ├── variables.tf             # Input variables
│   ├── outputs.tf               # Outputs
│   └── modules/                 # Reusable modules
├── scripts/                      # Operational Scripts
│   ├── deploy.sh                # Deployment script
│   ├── train.sh                 # Training script
│   ├── evaluate.sh              # Evaluation script
│   └── setup.sh                 # Initial setup
├── .github/workflows/            # CI/CD Pipelines
│   ├── test.yml                 # Test on PR
│   ├── deploy.yml               # Deploy to production
│   └── evaluate.yml             # Run evaluation pipeline
├── Dockerfile                    # Multi-stage Docker build
├── docker-compose.yml           # Local development environment
├── requirements.txt             # Python dependencies
├── pyproject.toml               # Project metadata
├── .pre-commit-config.yaml      # Pre-commit hooks
├── .gitignore                   # Git ignore rules
└── README.md                    # This file
```

## 🚀 Quick Start

### Prerequisites
- Python 3.10+
- Docker & Docker Compose
- GCP Account with Vertex AI enabled
- gcloud CLI configured

### Local Development

1. **Clone and setup**:
   ```bash
   git clone https://github.com/Felo2023/Proyecto_integrador.git
   cd Proyecto_integrador
   cp .env.example .env
   # Edit .env with your GCP credentials
   ```

2. **Start services**:
   ```bash
   docker-compose up -d
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Run the chatbot**:
   ```bash
   python -m src.app.main
   # API available at http://localhost:8000
   ```

5. **Test the API**:
   ```bash
   curl http://localhost:8000/api/v1/chat \
     -X POST \
     -H "Content-Type: application/json" \
     -d '{"query": "What is machine learning?"}'
   ```

### Deployment to GCP

```bash
# Setup infrastructure
cd terraform
terraform init
terraform plan
terraform apply

# Deploy application
./scripts/deploy.sh production
```

## 🔧 Configuration

### Environment Variables

Copy `.env.example` to `.env` and configure:

```bash
cp .env.example .env
```

Key variables:
- `GCP_PROJECT_ID`: Your GCP project ID
- `GEMINI_API_KEY`: API key for Gemini LLM
- `DATABASE_URL`: PostgreSQL connection string
- `REDIS_HOST`: Redis host for caching

### Configuration Files

- **Development**: `config/dev.yaml` - Uses local Chroma DB, debug logging
- **Production**: `config/prod.yaml` - Uses Vertex AI Vector Search, Cloud Logging

## 📊 Core Components

### 1. FastAPI Application (`src/app/`)
RESTful API endpoints for chat interactions, conversation management, and health checks.

### 2. RAG Engine (`src/rag/`)
- Document retrieval from vector stores
- Embedding generation
- Multi-source search capabilities

### 3. LLM Integration (`src/llm/`)
- Vertex AI Gemini API integration
- Prompt engineering and templating
- Response formatting and post-processing

### 4. Data Pipeline (`pipelines/`)
- ETL for knowledge base documents
- Document chunking and preprocessing
- Vector embedding pipeline

### 5. Evaluation Framework (`evaluation/`)
- Automated response evaluation
- Metric calculation (BLEU, ROUGE, semantic similarity)
- Benchmark datasets

### 6. Monitoring (`monitoring/`)
- Cloud Logging integration
- Custom metrics and dashboards
- Alerting rules

## 🧪 Testing

### Run Unit Tests
```bash
pytest tests/unit -v
```

### Run Integration Tests
```bash
pytest tests/integration -v
```

### Test Coverage
```bash
pytest --cov=src --cov-report=html
```

## 🔄 CI/CD Pipeline

GitHub Actions workflows:
- **test.yml**: Runs on every PR - linting, unit tests, type checking
- **deploy.yml**: On merge to main - builds Docker image, pushes to Artifact Registry, deploys to Cloud Run
- **evaluate.yml**: Scheduled - runs evaluation pipeline, tracks metrics

## 📈 Monitoring & Observability

### Cloud Logging
- Application logs streamed to Cloud Logging
- Structured logging with JSON format
- Log-based metrics for alerts

### Cloud Trace
- OpenTelemetry instrumentation
- Distributed tracing for request flows
- Performance analysis

### Custom Dashboards
- Response latency distribution
- Token usage and costs
- Error rates and types
- Vector search performance

### Alerts
- High latency (>2s response time)
- Error rate spike (>1%)
- Low cache hit ratio

## 🧠 Experiment Tracking

### MLflow
- Track model experiments and hyperparameters
- Compare model performance across runs
- Version models and artifacts
- Access at `http://localhost:5000` during development

### Vertex AI Experiments
- Integrate with Vertex AI Pipelines
- Compare multiple evaluation runs
- Store metadata in Vertex AI

## 📚 Documentation

- **API Docs**: http://localhost:8000/docs (Swagger UI)
- **Architecture**: See `docs/ARCHITECTURE.md`
- **Deployment Guide**: See `docs/DEPLOYMENT.md`
- **Troubleshooting**: See `docs/TROUBLESHOOTING.md`

## 🔐 Security

- Service accounts with Workload Identity
- Secret Manager for API keys
- VPC with private Cloud Run
- RBAC for team members
- Audit logging enabled

## 💰 Cost Optimization

- Serverless (Cloud Run) for auto-scaling
- Vertex AI spot instances for training
- Redis caching to reduce API calls
- Committed use discounts for predictable workloads

## 📝 Contributing

1. Create a feature branch
2. Install pre-commit hooks: `pre-commit install`
3. Make changes and commit
4. Push to GitHub and create a PR
5. CI/CD runs automatically

## 📄 License

MIT License - see LICENSE file for details

## 🤝 Support

For issues, questions, or suggestions:
1. Check existing GitHub issues
2. Create a new issue with detailed description
3. Join the discussion

## 🗺️ Roadmap

- [ ] Multi-turn conversation support
- [ ] Fine-tuning pipeline for custom models
- [ ] A/B testing framework
- [ ] User feedback collection & active learning
- [ ] Multi-language support
- [ ] Knowledge base management UI
- [ ] Analytics dashboard
- [ ] Rate limiting and quota management

---

Built with ❤️ for production ML systems
