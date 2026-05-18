# ml-drift-sentinel

![python](https://img.shields.io/badge/python-3.11-blue)
![fastapi](https://img.shields.io/badge/FastAPI-0.115-009688)
![postgres](https://img.shields.io/badge/PostgreSQL-15-4169E1)
![redis](https://img.shields.io/badge/Redis-7-DC382D)
![license](https://img.shields.io/badge/license-MIT-green)

## Overview

Real-time anomaly detection pipeline for time-series metrics with adaptive thresholds.

This production-grade microservice demonstrates modern backend architecture patterns including async processing, layered caching, database persistence, and comprehensive observability. Built for scalability with proper error handling, structured logging, and health monitoring.

## Features

- implement online learning for threshold adaptation using sliding windows
- build metric ingestion pipeline with Kafka-like streaming architecture
- add multi-dimensional root cause analysis for detected anomalies
- generate automated incident reports with contextual recommendations
- JWT-based authentication with role-based access control
- Database migrations with Alembic
- Comprehensive test suite with pytest and coverage reporting
- Docker containerization with multi-stage builds

## Architecture

```
┌─────────────┐     ┌─────────────┐     ┌─────────────┐
│   Client    │────▶│  API Layer  │────▶│   Service   │
└─────────────┘     └─────────────┘     └──────┬──────┘
                                                │
                       ┌────────────────────────┼────────────────────────┐
                       ▼                        ▼                        ▼
                ┌─────────────┐          ┌─────────────┐          ┌─────────────┐
                │    Cache    │          │  Database   │          │   Queue     │
                │   (Redis)   │          │(PostgreSQL) │          │   (Redis)   │
                └─────────────┘          └─────────────┘          └─────────────┘
```

## Quickstart

### Prerequisites

- Python 3.11+
- PostgreSQL 15+
- Redis 7+
- Docker (optional)

### Installation

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # or: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Set up database
createdb service_db
alembic upgrade head

# Run tests
bash test.sh
```

### Running the Service

```bash
# Development
uvicorn src.main:app --reload --host 0.0.0.0 --port 8000

# Production
gunicorn src.main:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000
```

## API Endpoints

| Method | Endpoint | Description | Auth Required |
|--------|----------|-------------|---------------|
| GET    | /health  | Health check with DB/Redis connectivity | No |
| POST   | /api/v1/items | Create new item | Yes |
| GET    | /api/v1/items | List items with pagination | Yes |
| GET    | /api/v1/items/{id} | Get item by ID (cached) | Yes |
| PUT    | /api/v1/items/{id} | Update item | Yes |
| DELETE | /api/v1/items/{id} | Delete item | Yes |
| POST   | /api/v1/batch | Batch process items | Yes |

## Project Layout

```
src/
├── __init__.py
├── main.py              # FastAPI application entry
├── config.py            # Configuration management
├── models/              # Database models
│   ├── __init__.py
│   ├── base.py          # SQLAlchemy base
│   └── item.py          # Domain models
├── schemas/             # Pydantic schemas
│   ├── __init__.py
│   └── item.py          # Request/response models
├── services/            # Business logic
│   ├── __init__.py
│   └── item_service.py  # Core service implementation
├── api/                 # API routes
│   ├── __init__.py
│   ├── deps.py          # Dependencies (DB, cache, auth)
│   └── v1/
│       ├── __init__.py
│       └── items.py     # Item endpoints
├── core/                # Core utilities
│   ├── __init__.py
│   ├── security.py      # JWT/auth utilities
│   └── cache.py         # Redis cache wrapper
└── db/                  # Database utilities
    ├── __init__.py
    └── session.py       # DB session management
tests/
├── __init__.py
├── conftest.py          # Pytest fixtures
├── test_api.py          # API integration tests
└── test_service.py      # Unit tests
alembic/                 # Database migrations
docker-compose.yml       # Local infrastructure
Dockerfile               # Production build
```

## Development

### Running Tests

```bash
# All tests
pytest tests/ -v --cov=src --cov-report=html

# Specific test file
pytest tests/test_api.py -v
```

### Code Style

```bash
# Format code
black src/ tests/
isort src/ tests/

# Lint
flake8 src/ tests/
mypy src/
```

## Roadmap

- [ ] Add GraphQL endpoint with strawberry
- [ ] Implement WebSocket subscriptions for real-time updates
- [ ] Add OpenTelemetry tracing integration
- [ ] Implement rate limiting with sliding window algorithm
- [ ] Add Prometheus metrics exporter

## License

MIT License - see [LICENSE](LICENSE) file.
