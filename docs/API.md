# API Documentation

## Base URL

```
http://localhost:8000  (Development)
https://<service-url>  (Production)
```

## Health & Status Endpoints

### Health Check
```
GET /health
```

Returns the health status of the service.

**Response:**
```json
{
  "status": "ok",
  "environment": "development",
  "version": "0.1.0"
}
```

### Readiness Check
```
GET /ready
```

Returns the readiness status (checks external dependencies).

**Response:**
```json
{
  "status": "ready",
  "timestamp": "2024-01-15T10:30:45.123456"
}
```

## Chat Endpoints

### Chat Completion (Planned)
```
POST /api/v1/chat
```

Send a query and receive a response from the chatbot.

**Request Body:**
```json
{
  "query": "What is machine learning?",
  "top_k": 5,
  "temperature": 0.7,
  "stream": false
}
```

**Response:**
```json
{
  "content": "Machine learning is a subset of artificial intelligence...",
  "sources": [
    {
      "filename": "ml_basics.txt",
      "source": "data/raw/ml_basics.txt",
      "chunk_index": 0
    }
  ],
  "metadata": {
    "latency_ms": 1234,
    "tokens_used": 456,
    "cache_hit": false
  }
}
```

### Document Upload (Planned)
```
POST /api/v1/documents
```

Upload documents to the knowledge base.

**Request:**
```
multipart/form-data
- file: <file>
```

**Response:**
```json
{
  "status": "success",
  "documents_processed": 1,
  "chunks_created": 5,
  "stored_in_vector_db": 5
}
```

## Error Responses

All errors follow this format:

```json
{
  "error": true,
  "error_code": "ERROR_TYPE",
  "message": "Error description",
  "timestamp": "2024-01-15T10:30:45.123456"
}
```

### Common Error Codes

- `VALIDATION_ERROR`: Request validation failed
- `RATE_LIMIT`: Rate limit exceeded
- `SERVICE_UNAVAILABLE`: Service temporarily unavailable
- `INTERNAL_ERROR`: Internal server error

## Rate Limiting

Rate limits per IP address:
- 100 requests per minute for free tier
- 1000 requests per minute for premium

Rate limit headers:
```
X-RateLimit-Limit: 100
X-RateLimit-Remaining: 45
X-RateLimit-Reset: 1705320645
```

## Authentication

Currently, the API is publicly accessible. For production, add API key authentication:

```bash
curl -H "X-API-Key: your-api-key" \
  http://localhost:8000/api/v1/chat
```

## Examples

### Python
```python
import requests

response = requests.post(
    "http://localhost:8000/api/v1/chat",
    json={"query": "What is AI?"}
)
print(response.json())
```

### cURL
```bash
curl -X POST http://localhost:8000/api/v1/chat \
  -H "Content-Type: application/json" \
  -d '{"query": "What is machine learning?"}'
```

### JavaScript
```javascript
const response = await fetch("http://localhost:8000/api/v1/chat", {
  method: "POST",
  headers: {"Content-Type": "application/json"},
  body: JSON.stringify({query: "What is AI?"})
});
const data = await response.json();
console.log(data);
```

## OpenAPI/Swagger

View interactive API documentation:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`
- OpenAPI schema: `http://localhost:8000/openapi.json`
