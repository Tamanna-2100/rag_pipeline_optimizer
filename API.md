# API Documentation

## Base URL
```
http://localhost:8000
```

## Endpoints

### Health Check
**GET** `/health`

Check if the server is running.

**Response:**
```json
{
  "status": "healthy",
  "timestamp": "2026-01-17T10:30:00.000Z"
}
```

---

### Upload Documents
**POST** `/upload`

Upload documents for RAG processing.

**Request:**
- Content-Type: `multipart/form-data`
- Body: File(s) - PDF, TXT, DOCX, MD

**Response:**
```json
{
  "message": "Successfully uploaded 2 document(s)",
  "document_ids": ["20260117_103000_abc123", "20260117_103001_def456"]
}
```

**Errors:**
- 400: Invalid file type
- 500: Processing error

---

### Query Pipelines
**POST** `/query`

Run question through all RAG pipelines and get evaluation.

**Request:**
```json
{
  "question": "What are the remote work policies?",
  "document_ids": ["20260117_103000_abc123"]
}
```

**Response:**
```json
{
  "question": "What are the remote work policies?",
  "results": [
    {
      "pipeline_name": "Pipeline_A_OpenAI_512",
      "answer": "The company allows...",
      "sources": ["20260117_103000_abc123"],
      "latency_ms": 1234.56,
      "cost_usd": 0.0025,
      "metadata": {
        "chunk_size": 512,
        "embedder": "OpenAI",
        "reranking": false,
        "num_chunks": 5
      }
    }
  ],
  "evaluation": {
    "pipeline_scores": {
      "Pipeline_A_OpenAI_512": {
        "accuracy": 8,
        "relevance": 9,
        "completeness": 7,
        "clarity": 8,
        "overall": 8
      }
    },
    "best_pipeline": "Pipeline_A_OpenAI_512",
    "reasoning": "Most accurate and relevant answer",
    "cost_analysis": {
      "rankings": [...],
      "best_value": "Pipeline_A_OpenAI_512"
    }
  },
  "recommendation": "## Recommendation\n...",
  "timestamp": "2026-01-17T10:30:00.000Z"
}
```

---

### Get Pipeline Information
**GET** `/pipelines`

Get details about available RAG pipelines.

**Response:**
```json
{
  "pipelines": {
    "Pipeline_A_OpenAI_512": {
      "chunk_size": 512,
      "embedder": "OpenAI",
      "reranking": false,
      "status": "ready"
    }
  },
  "total_count": 4
}
```

---

### Delete Document
**DELETE** `/documents/{document_id}`

Delete a document from the system.

**Response:**
```json
{
  "message": "Document 20260117_103000_abc123 deleted successfully"
}
```

---

## Pipeline Configurations

| Pipeline | Chunk Size | Embedder | Reranking | Use Case |
|----------|-----------|----------|-----------|----------|
| Pipeline A | 512 | OpenAI | No | Fast, accurate for short docs |
| Pipeline B | 1024 | OpenAI | No | Better context, longer docs |
| Pipeline C | 512 | SentenceT | Yes | Cost-effective, high quality |
| Pipeline D | 1024 | SentenceT | Yes | Best quality, complex queries |

---

## Rate Limits

- Upload: 50MB per file
- Query: 10 requests/minute (development)

---

## Error Codes

| Code | Description |
|------|-------------|
| 400 | Bad Request - Invalid input |
| 404 | Not Found - Document doesn't exist |
| 500 | Internal Server Error |
| 503 | Service Unavailable - Backend down |

---

## Example Usage

### Python
```python
import requests

# Upload document
files = {'files': open('document.pdf', 'rb')}
response = requests.post('http://localhost:8000/upload', files=files)
doc_ids = response.json()['document_ids']

# Query pipelines
payload = {
    'question': 'What are the main policies?',
    'document_ids': doc_ids
}
response = requests.post('http://localhost:8000/query', json=payload)
results = response.json()

print(f"Best pipeline: {results['evaluation']['best_pipeline']}")
```

### cURL
```bash
# Upload
curl -X POST http://localhost:8000/upload \
  -F "files=@document.pdf"

# Query
curl -X POST http://localhost:8000/query \
  -H "Content-Type: application/json" \
  -d '{
    "question": "What are the policies?",
    "document_ids": ["20260117_103000_abc123"]
  }'
```
