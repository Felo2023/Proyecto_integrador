# Architecture Documentation

## MLOps Structure Overview

This document describes the architecture of the ChatBot MLOps system.

## System Architecture

```
┌─────────────────────────────────────────────────────────┐
│                    User Interface                        │
│              (External Applications)                     │
└────────────────────┬────────────────────────────────────┘
                     │ HTTP/REST
┌────────────────────▼────────────────────────────────────┐
│           Cloud Run (FastAPI Service)                   │
│    ┌─────────────┐  ┌──────────────┐  ┌──────────────┐ │
│    │  Chat API   │  │  Monitoring  │  │  Health      │ │
│    │  Endpoints  │  │  Endpoints   │  │  Checks      │ │
│    └──────┬──────┘  └──────────────┘  └──────────────┘ │
└───────────┼─────────────────────────────────────────────┘
            │
    ┌───────┴─────────┬────────────────┬──────────────┐
    │                 │                │              │
┌───▼──────┐  ┌──────▼──────┐  ┌─────▼────┐  ┌──────▼───────┐
│   RAG    │  │  LLM Client │  │ Logging  │  │  Metrics     │
│ Engine   │  │ (Gemini)    │  │ (Cloud   │  │  (Cloud      │
│          │  │             │  │  Logging)│  │  Monitoring) │
└────┬─────┘  └─────────────┘  └──────────┘  └──────────────┘
     │
┌────▼──────────────────────────────────────────────────────┐
│         Data Pipeline & Retrieval Layer                  │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐   │
│  │ Document     │  │ Embeddings   │  │ Vector Store │   │
│  │ Ingestion    │  │ Generation   │  │ (Chroma/VAI) │   │
│  └──────────────┘  └──────────────┘  └──────────────┘   │
└─────────────────────────────────────────────────────────┘
     │
┌────▼──────────────────────────────────────────────────────┐
│           Data & Infrastructure Layer                    │
│  ┌──────────┐  ┌──────────┐  ┌────────┐  ┌──────────┐   │
│  │Cloud SQL │  │Cloud     │  │ GCS    │  │ Redis    │   │
│  │(Postgres)│  │Storage   │  │(Models)│  │(Cache)   │   │
│  └──────────┘  └──────────┘  └────────┘  └──────────┘   │
└────────────────────────────────────────────────────────────┘
```

## Component Description

### 1. API Layer (Cloud Run)
- **Technology**: FastAPI + Uvicorn
- **Scaling**: Automatic (0-100 replicas)
- **Entry point**: `src/app/main.py`
- **Responsibilities**:
  - REST API endpoints
  - Request validation
  - Health checks
  - Response formatting

### 2. RAG Engine (`src/rag/`)
- **Retriever**: `src/rag/retriever.py`
  - Vector similarity search
  - Document ranking
  - Metadata filtering
  
- **Document Store**: `src/rag/document_store.py`
  - Chroma DB for development
  - Vertex AI Vector Search for production
  
- **Embeddings**: `src/rag/embeddings.py`
  - Sentence-transformers for generation
  - Cached embeddings

### 3. LLM Integration (`src/llm/`)
- **Gemini Client**: `src/llm/gemini_client.py`
  - Vertex AI Gemini API integration
  - Token counting
  - Streaming support
  
- **Prompt Engineering**: `src/llm/prompt_templates.py`
  - Context-aware prompts
  - Template management
  
- **Response Formatting**: `src/llm/response_formatter.py`
  - Citation formatting
  - Text cleaning
  - Error handling

### 4. Data Pipeline (`pipelines/`)
- **ETL**: `pipelines/data_pipeline.py`
  - Document ingestion
  - Text chunking
  - Embedding generation
  - Vector store population

### 5. Evaluation Framework (`evaluation/`)
- **Metrics**: `evaluation/evaluator.py`
  - Token overlap
  - Semantic similarity
  - Hallucination detection
  - Batch evaluation

### 6. Monitoring (`monitoring/`)
- **Observability**: `monitoring/observability.py`
  - Cloud Tracing setup
  - Cloud Metrics
  - Custom metrics
  - FastAPI instrumentation

### 7. Infrastructure (Terraform)
- **Networking**: VPC, Subnet
- **Compute**: Cloud Run
- **Database**: Cloud SQL (PostgreSQL)
- **Storage**: GCS, Cloud Storage
- **Monitoring**: Cloud Logging, Cloud Monitoring

## Data Flow

### Chat Request Flow
```
1. User sends: POST /api/v1/chat with query
2. FastAPI validates request
3. RAG Retriever searches for relevant documents
4. Documents + Query sent to LLM (Gemini)
5. Gemini generates response
6. Response formatted with citations
7. Response logged and monitored
8. Response returned to user
```

### Ingestion Flow
```
1. Raw documents loaded from source
2. Documents chunked into smaller pieces
3. Embeddings generated for each chunk
4. Chunks stored in vector database
5. Metadata indexed for filtering
6. Pipeline logged and tracked
```

## Deployment Architecture

### Development
- Local Docker Compose
- Chroma DB (local)
- PostgreSQL in container
- Redis in container

### Production
- Cloud Run (serverless)
- Cloud SQL (managed PostgreSQL)
- Vertex AI Vector Search
- Cloud Memorystore (Redis)

## Scaling Strategy

1. **Horizontal Scaling**: Cloud Run auto-scales based on traffic
2. **Caching**: Redis for prompt/embedding cache
3. **Connection Pooling**: Cloud SQL Proxy
4. **Batch Processing**: Cloud Tasks for async jobs

## Security

1. **Authentication**: Service accounts with Workload Identity
2. **Secrets**: Cloud Secret Manager
3. **Network**: Private VPC with Cloud Run
4. **RBAC**: Least privilege roles
5. **Audit Logging**: Cloud Audit Logs enabled

## Monitoring & Observability

1. **Application Logs**: Cloud Logging
2. **Traces**: Cloud Trace
3. **Metrics**: Cloud Monitoring
4. **Alerts**: Alert policies for errors, latency
5. **Custom Dashboards**: Real-time metrics

## Cost Optimization

1. **Serverless**: Pay only for requests (Cloud Run)
2. **Spot Instances**: For training jobs
3. **Caching**: Reduce API calls
4. **Committed Use**: For predictable workloads
