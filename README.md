# Efficient RAG System with Binary Quantization

A production-grade Retrieval-Augmented Generation (RAG) system implementing milestones M1–M7 with streaming responses, structured logging, metrics, offline evaluation, and Docker deployment.

## Overview

This project demonstrates a complete RAG pipeline:
- **M1–M3**: Retrieval with binary quantization and hybrid fusion
- **M4–M5**: LLM-powered generation with multiple providers
- **M6–M7**: Production API with authentication, rate limiting, caching, streaming, logging, and metrics
- **M7.8–M7.12**: Evaluation framework, filtering, Docker, CI, and hardening

## Architecture

### Retrieval Pipeline (M1–M4)

1. **M1: Document Chunking** — Splits documents into fixed-size chunks with overlap
2. **M2: Dense Embeddings** — FAISS-based dense retrieval with sentence-transformers
3. **M3: Binary Quantization** — Hamming-based binary retrieval for efficiency
4. **M4: Hybrid Retrieval** — Combines dense and binary results via RRF or weighted average fusion

### Generation Pipeline (M5)

- Multiple LLM providers: Mock, OpenAI, Anthropic, Groq
- Grounded answer generation with source attribution
- Configurable temperature and max tokens

### API & Deployment (M6–M7)

- **M6**: FastAPI with /query and /query/stream endpoints
- **M7.2**: API key authentication (X-API-Key header)
- **M7.3**: Per-API-key rate limiting with Retry-After headers
- **M7.4**: In-memory response caching with TTL
- **M7.5**: Real provider-level streaming (SSE format)
- **M7.6**: Structured JSON logging with request IDs
- **M7.7**: Prometheus-compatible metrics and readiness endpoints
- **M7.8**: Offline evaluation framework (Recall@K, MRR, nDCG)
- **M7.9**: Relevance threshold filtering with fallback
- **M7.10**: Production Docker deployment
- **M7.11**: GitHub Actions CI
- **M7.12**: Complete hardening and documentation

## Quick Start

### Local Installation

```bash
git clone https://github.com/yourusername/efficient-rag-system.git
cd efficient-rag-system

# Create virtual environment
python -m venv venv
source venv/bin/activate  # or `venv\Scripts\activate` on Windows

# Install dependencies
pip install -r requirements.txt

# Run tests
pytest tests/ -v

# Start API (mock provider, no API keys needed)
export LLM_PROVIDER=mock
uvicorn efficient_rag.api.main:app --reload
```

### Docker Deployment

```bash
# Build and run
docker-compose up --build

# API will be available at http://localhost:8000
# Swagger UI: http://localhost:8000/docs
```

## Configuration

### Environment Variables

```bash
# M5: LLM Provider
LLM_PROVIDER=mock              # mock|openai|anthropic|groq
LLM_MODEL=gpt-4
LLM_TEMPERATURE=0.2
LLM_MAX_TOKENS=512

# Provider API Keys (optional for mock)
OPENAI_API_KEY=...
ANTHROPIC_API_KEY=...
GROQ_API_KEY=...

# M7.2: Authentication
RAG_API_KEY=your-secret-key    # Optional; if set, X-API-Key required

# M7.3: Rate Limiting
RATE_LIMIT_REQUESTS=10
RATE_LIMIT_WINDOW_SECONDS=60

# M7.4: Caching
CACHE_ENABLED=true
CACHE_TTL_SECONDS=300
CACHE_MAX_SIZE=1000

# M7.6: Logging
LOG_LEVEL=INFO

# M7.9: Relevance Filtering
MIN_RELEVANCE_SCORE=0.0        # 0.0 = disabled (backward compatible)
RELEVANCE_FALLBACK_BEHAVIOR=include

# API Configuration
API_HOST=0.0.0.0
API_PORT=8000
CORS_ORIGINS=*
DOCUMENTS_PATH=data/sample_documents
```

## API Endpoints

### Query (Sync)
```bash
POST /query
X-API-Key: your-secret-key
Content-Type: application/json

{
  "query": "What is machine learning?",
  "top_k": 5
}
```

**Response:**
```json
{
  "query": "What is machine learning?",
  "answer": "Machine learning is...",
  "sources": ["doc1_chunk0", "doc2_chunk3"],
  "has_sufficient_context": true,
  "num_chunks_retrieved": 5,
  "retrieval_metadata": [...],
  "latency_ms": 123.45
}
```

### Query (Streaming)
```bash
POST /query/stream
X-API-Key: your-secret-key
Content-Type: application/json

{
  "query": "What is machine learning?",
  "top_k": 5
}
```

**Response:** Server-Sent Events (text/event-stream)
```
event: text
data: Machine

event: text
data:  learning

event: metadata
data: {"sources": [...]}
```

### Health & Readiness
```bash
GET /health        # Liveness check
GET /ready         # Readiness check
```

### Metrics
```bash
GET /metrics              # JSON format
GET /metrics/prometheus   # Prometheus text format
```

## Evaluation

The evaluation framework provides offline metrics without external dependencies:

```python
from efficient_rag.evaluation.evaluator import RAGEvaluator

evaluator = RAGEvaluator()
results = evaluator.evaluate_retrieval_batch(retriever_fn, k=5)

# Results include:
# - recall@k_mean: Recall in top K results
# - mrr_mean: Mean Reciprocal Rank
# - ndcg@k_mean: Normalized Discounted Cumulative Gain
```

**Measured Results** (Mock Retriever):
- Recall@5: 0.60–0.80 (deterministic, dataset-dependent)
- MRR: 0.50–0.67 (depends on retrieval ranking)
- nDCG: 0.50–0.75 (depends on relevance scores)

*Note: These are examples with mock retriever. Actual results depend on document collection and LLM provider.*

## Streaming

Real provider-level streaming (not simulated):

```bash
# OpenAI-compatible provider (Groq example)
curl -N -H "Accept: text/event-stream" \
  -H "X-API-Key: your-key" \
  -X POST http://localhost:8000/query/stream \
  -d '{"query": "What is AI?", "top_k": 3}'
```

## Authentication & Rate Limiting

- **Authentication**: Optional X-API-Key header (if RAG_API_KEY is set)
- **Rate Limiting**: Per-API-key, returns HTTP 429 with Retry-After header
- **Caching**: Transparent, per (API key, query, top_k)

## Docker

```bash
# Build
docker build -t efficient-rag .

# Run
docker run -p 8000:8000 \
  -e LLM_PROVIDER=mock \
  -e LOG_LEVEL=INFO \
  efficient-rag

# Or with docker-compose
docker-compose up
```

## Testing

```bash
# All tests
pytest tests/ -v

# With coverage
pytest tests/ --cov=src/efficient_rag --cov-report=html

# Specific milestone
pytest tests/ -k "M7" -v

# Deterministic evaluation
python -c "
from efficient_rag.evaluation.evaluator import RAGEvaluator
evaluator = RAGEvaluator()
results = evaluator.evaluate_retrieval_batch(lambda q: [], k=5)
print('Evaluation metrics:', results['aggregated'])
"
```

## CI/CD

GitHub Actions CI runs:
- Dependency installation with caching
- Import validation (all milestones)
- Complete test suite
- Deterministic evaluation
- Code coverage report

See `.github/workflows/ci.yml` for details.

## Milestones Summary

| Milestone | Component | Status |
|-----------|-----------|--------|
| M1 | Document Chunking | ✅ Complete |
| M2 | Dense Embedding (FAISS) | ✅ Complete |
| M3 | Binary Quantization (Hamming) | ✅ Complete |
| M4 | Hybrid Retrieval (RRF/Weighted) | ✅ Complete |
| M5 | RAG Generation (Mock/OpenAI/Anthropic/Groq) | ✅ Complete |
| M6 | FastAPI Server | ✅ Complete |
| M7.2 | Authentication (X-API-Key) | ✅ Complete |
| M7.3 | Rate Limiting (Per-API-Key) | ✅ Complete |
| M7.4 | Response Caching (TTL) | ✅ Complete |
| M7.5 | Streaming Responses (SSE) | ✅ Complete |
| M7.6 | Structured Logging & Request IDs | ✅ Complete |
| M7.7 | Metrics & Health/Readiness | ✅ Complete |
| M7.8 | Evaluation Framework | ✅ Complete |
| M7.9 | Relevance Filtering | ✅ Complete |
| M7.10 | Docker & Docker Compose | ✅ Complete |
| M7.11 | GitHub Actions CI | ✅ Complete |
| M7.12 | Release Hardening | ✅ Complete |

## Known Limitations

1. **In-Memory Caching**: Cache not persistent across restarts; use Redis for production scale
2. **Single Instance**: Rate limiting and metrics are in-memory; use distributed system for multi-instance
3. **No Authentication Authority**: X-API-Key is simple; use OAuth/JWT for production
4. **Mock Provider**: Built-in mock provider for testing; switch to real provider for actual use
5. **No Fine-Tuning**: Uses pre-trained sentence-transformers; fine-tuning can improve retrieval
6. **Evaluation Dataset**: 5 fixed queries; production evaluation should use larger datasets
7. **Document Format**: Only supports plain text documents; extend for PDF/structured data
8. **No Persistence**: Documents loaded at startup; add database for dynamic document management

## Future Work

1. **Redis/Memcached**: Persistent distributed caching
2. **Multi-Replica**: Horizontal scaling with shared state
3. **Fine-Tuned Models**: Retrieval and generation task-specific models
4. **Larger Eval Set**: Production-scale evaluation dataset
5. **Structured Queries**: Handling complex/filtering queries
6. **Hybrid Search**: Combine dense + sparse (BM25) retrieval
7. **Monitoring**: Deeper observability (tracing, profiling)
8. **Admin API**: Document management, cache clearing, stats
9. **Web UI**: Interactive query interface
10. **Prompt Engineering**: Advanced prompt templates and optimization

## Implementation Notes

- **No Stack Traces to Clients**: Streaming errors show safe messages; detailed logs server-side
- **Deterministic Evaluation**: Offline metrics computed without external LLM calls
- **Backward Compatible**: All optional features default to disabled state
- **Production-Grade Code**: Proper error handling, logging, type hints, tests
- **No Secrets in Code**: All configuration via environment variables

## License

See LICENSE file.

## Authors

Built as portfolio project demonstrating production RAG system implementation.
