# RCA Copilot - AI-Powered Incident Root Cause Assistant

An intelligent system for automating root cause analysis of production incidents by ingesting observability signals (logs, metrics, alerts), analyzing patterns, and generating actionable postmortems with AI-enhanced insights.

## Features

- **Multi-Signal Ingestion**: Unified pipeline for logs, metrics, and alerts from any observability platform
- **Automated Timeline Generation**: Reconstruct incident timelines from raw signals with intelligent event clustering
- **Root Cause Hypothesis Engine**: Rule-based analysis generating ranked hypotheses with confidence scores
- **Pattern Matching**: Detect recurring incident patterns across your infrastructure
- **AI-Enhanced Analysis**: Optional OpenAI integration for intelligent narrative generation and hypothesis refinement
- **Security-First Design**: Built-in redaction of secrets, PII, and sensitive data
- **Interactive Dashboard**: Real-time incident visualization with timeline, hypotheses, and postmortem views
- **Automated Postmortem Generation**: Generate comprehensive postmortem documents in markdown format

## Quick Start

Get the entire system running with a single command:

```bash
docker compose up --build
```

This will start:
- **Backend API** on http://localhost:8000
- **Frontend UI** on http://localhost:3000
- **PostgreSQL** database (optional, SQLite by default)

The system auto-generates 3 demo incidents on first startup for immediate exploration.

Access the API documentation at http://localhost:8000/docs

## Prerequisites

- **Docker** 20.10+ and **Docker Compose** 2.0+
- For local development:
  - Python 3.11+
  - Node.js 18+
  - PostgreSQL 15+ (optional, SQLite works by default)

## Installation

### Option 1: Docker Compose (Recommended)

#### SQLite (Default - Simplest)

```bash
docker compose --profile sqlite up --build
```

#### PostgreSQL (Production)

```bash
docker compose --profile postgres up --build
```

### Option 2: Local Development

#### Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Set up environment
cp ../.env.example .env
# Edit .env with your configuration

# Run database migrations
alembic upgrade head

# Start the server
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

#### Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Set up environment
cp .env.example .env
# Edit .env to point to your backend (default: http://localhost:8000)

# Start development server
npm run dev
```

The frontend will be available at http://localhost:5173

## Configuration

All configuration is managed through environment variables. Copy `.env.example` to `.env` and customize:

### Database

```bash
# SQLite (default)
DATABASE_URL=sqlite:///./data/rca_copilot.db

# PostgreSQL
DATABASE_URL=postgresql://user:password@localhost:5432/rca_copilot
```

### Security

```bash
# CORS origins (comma-separated)
CORS_ORIGINS=http://localhost:3000,http://localhost:5173

# API rate limiting (requests per minute)
RATE_LIMIT_PER_MINUTE=100

# Redaction controls
REDACT_SECRETS=true     # Redact API keys, tokens, passwords
REDACT_EMAILS=true      # Redact email addresses
REDACT_IPS=true         # Redact IP addresses

# Raw log storage (WARNING: may contain secrets)
STORE_RAW_LOGS=false
```

### AI Provider

```bash
# Options: none, openai, local
AI_PROVIDER=none

# OpenAI configuration (if AI_PROVIDER=openai)
OPENAI_API_KEY=sk-...
OPENAI_MODEL=gpt-4-turbo-preview
OPENAI_MAX_TOKENS=4096
OPENAI_TEMPERATURE=0.3
```

### Application

```bash
# Backend
BACKEND_HOST=0.0.0.0
BACKEND_PORT=8000
LOG_LEVEL=INFO

# Frontend
VITE_API_URL=http://localhost:8000

# Demo mode
AUTO_GENERATE_DEMO=true
```

## Usage Examples

### Ingesting Logs

```bash
curl -X POST http://localhost:8000/api/ingest/logs \
  -H "Content-Type: application/json" \
  -d '[{
    "service": "api-gateway",
    "level": "ERROR",
    "message": "Database connection timeout after 30s",
    "timestamp": "2024-01-15T10:30:00Z",
    "metadata": {
      "host": "api-01",
      "environment": "production"
    }
  }]'
```

### Ingesting Alerts

```bash
curl -X POST http://localhost:8000/api/ingest/alerts \
  -H "Content-Type: application/json" \
  -d '[{
    "source": "datadog",
    "service": "payment-service",
    "title": "High error rate detected",
    "description": "Error rate exceeded 5% threshold",
    "severity": "critical",
    "timestamp": "2024-01-15T10:32:00Z",
    "tags": ["payment", "production"]
  }]'
```

### Ingesting Complete Incident Bundle

```bash
curl -X POST http://localhost:8000/api/ingest/bundle \
  -H "Content-Type: application/json" \
  -d '{
    "service": "checkout-service",
    "incident_title": "Checkout API Degradation",
    "incident_severity": "high",
    "started_at": "2024-01-15T10:00:00Z",
    "logs": [...],
    "alerts": [...],
    "metrics": {
      "response_time_ms": [...],
      "error_rate": [...]
    }
  }'
```

### Retrieving Incidents

```bash
# List all incidents
curl http://localhost:8000/api/incidents

# Get specific incident with details
curl http://localhost:8000/api/incidents/1

# Get timeline
curl http://localhost:8000/api/incidents/1/timeline

# Get hypotheses
curl http://localhost:8000/api/incidents/1/hypotheses

# Get postmortem
curl http://localhost:8000/api/incidents/1/postmortem
```

### Reanalyzing an Incident

```bash
curl -X POST http://localhost:8000/api/incidents/1/reanalyze
```

## API Documentation

The API is fully documented with OpenAPI/Swagger. Access interactive documentation at:

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **OpenAPI JSON**: http://localhost:8000/openapi.json

### Key Endpoints

#### Ingestion
- `POST /api/ingest/logs` - Ingest log signals
- `POST /api/ingest/alerts` - Ingest alert signals
- `POST /api/ingest/bundle` - Ingest complete incident bundle

#### Incidents
- `GET /api/incidents` - List incidents (with filtering, pagination)
- `GET /api/incidents/{id}` - Get incident details
- `PATCH /api/incidents/{id}` - Update incident
- `POST /api/incidents/{id}/reanalyze` - Rebuild analysis

#### Timeline & Analysis
- `GET /api/incidents/{id}/timeline` - Get timeline events
- `GET /api/incidents/{id}/hypotheses` - Get root cause hypotheses
- `POST /api/incidents/{id}/notes` - Add human note to timeline

#### Postmortem
- `GET /api/incidents/{id}/postmortem` - Get postmortem
- `PATCH /api/incidents/{id}/postmortem` - Update postmortem
- `POST /api/incidents/{id}/postmortem/finalize` - Mark as final

#### Patterns
- `GET /api/patterns` - List detected patterns
- `GET /api/patterns/{id}` - Get pattern details

#### Demo
- `POST /api/demo/generate` - Generate demo incidents

## Architecture Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                         Frontend (React)                        │
│  Timeline Viewer | Hypothesis Explorer | Postmortem Editor      │
└─────────────────────────────┬───────────────────────────────────┘
                              │
                    ┌─────────▼─────────┐
                    │   FastAPI Backend │
                    └─────────┬─────────┘
                              │
        ┌─────────────────────┼─────────────────────┐
        │                     │                     │
┌───────▼────────┐  ┌─────────▼──────────┐  ┌──────▼──────┐
│ Ingestion      │  │ Analysis Engine    │  │ AI Provider │
│ Pipeline       │  │                    │  │ (Optional)  │
├────────────────┤  ├────────────────────┤  ├─────────────┤
│ • Redaction    │  │ • Timeline Builder │  │ • OpenAI    │
│ • Normalization│  │ • Log Clustering   │  │ • Local LLM │
│ • Validation   │  │ • Anomaly Detection│  │ • None      │
└────────┬───────┘  │ • Hypothesis Gen   │  └─────────────┘
         │          │ • Pattern Matching │
         │          │ • Postmortem Gen   │
         │          └────────────────────┘
         │
    ┌────▼─────────────────────────────────┐
    │     Database (PostgreSQL/SQLite)     │
    │  Incidents | Signals | Timelines |   │
    │  Hypotheses | Postmortems | Patterns │
    └──────────────────────────────────────┘
```

### Data Flow

1. **Ingest**: Logs, metrics, alerts → Redaction → Normalization → Database
2. **Analyze**: Timeline building → Log clustering → Anomaly detection → Hypothesis generation
3. **Enhance**: AI provider refines narratives and hypotheses (optional)
4. **Present**: Frontend displays timeline, hypotheses, and auto-generated postmortem

See [architecture.md](./architecture.md) for detailed technical documentation.

## Development Guide

### Project Structure

```
.
├── backend/
│   ├── app/
│   │   ├── api/           # REST API endpoints
│   │   ├── models/        # SQLAlchemy models
│   │   ├── schemas/       # Pydantic schemas
│   │   ├── services/      # Business logic
│   │   │   ├── analysis/  # RCA engine
│   │   │   ├── ai/        # AI provider abstraction
│   │   │   └── redaction.py
│   │   ├── utils/         # Utilities
│   │   ├── config.py      # Configuration
│   │   ├── database.py    # Database setup
│   │   └── main.py        # FastAPI app
│   ├── alembic/           # Database migrations
│   ├── tests/             # Test suite
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/
│   ├── src/
│   │   ├── components/    # React components
│   │   ├── hooks/         # Custom hooks
│   │   ├── lib/           # Utilities
│   │   └── styles/        # CSS/Tailwind
│   ├── package.json
│   └── Dockerfile
├── docker-compose.yml
├── .env.example
├── README.md
├── architecture.md
└── security.md
```

### Running Tests

```bash
cd backend

# Run all tests
pytest

# Run with coverage
pytest --cov=app --cov-report=html

# Run specific test file
pytest tests/test_redaction.py

# Run with verbose output
pytest -v
```

### Code Quality

```bash
# Format code
black app tests

# Sort imports
isort app tests

# Type checking
mypy app

# Lint
flake8 app
```

### Database Migrations

```bash
# Create new migration
alembic revision --autogenerate -m "Description"

# Apply migrations
alembic upgrade head

# Rollback one version
alembic downgrade -1

# View migration history
alembic history
```

### Adding Custom Analysis Rules

Edit `backend/app/services/analysis/hypothesis_generator.py` to add new rules:

```python
def _rule_custom_issue(self, incident: Incident, evidence: Dict) -> Dict:
    """Rule for detecting custom issue pattern."""
    # Analyze evidence
    signals = evidence["signals"]

    # Apply logic
    if condition_met:
        return {
            "title": "Custom Issue Detected",
            "likelihood": 0.75,
            "description": "Detailed description",
            "remediation": "How to fix",
            "evidence_refs": [...]
        }

    return None
```

Then register the rule in `__init__`:

```python
self.rules = [
    # ... existing rules
    self._rule_custom_issue,
]
```

## Testing Instructions

### Unit Tests

```bash
# Test redaction system
pytest tests/test_redaction.py

# Test anomaly detection
pytest tests/test_anomaly_detection.py

# Test log clustering
pytest tests/test_log_clustering.py
```

### End-to-End Tests

```bash
# Test complete incident flow
pytest tests/test_e2e.py
```

### Manual Testing

1. Start the system: `docker compose up`
2. Access UI: http://localhost:3000
3. Navigate to demo incidents (auto-generated)
4. Explore timeline, hypotheses, and postmortem
5. Test ingestion with sample payloads in `backend/scripts/sample_payloads/`

## Troubleshooting

### Backend won't start

**Issue**: Database connection errors

```bash
# Check DATABASE_URL is correct
echo $DATABASE_URL

# For PostgreSQL, ensure it's running
docker compose ps postgres

# Check logs
docker compose logs backend
```

**Issue**: Port 8000 already in use

```bash
# Find and kill process using port 8000
lsof -ti:8000 | xargs kill -9

# Or change port in .env
BACKEND_PORT=8001
```

### Frontend won't connect to backend

**Issue**: CORS errors

```bash
# Ensure frontend URL is in CORS_ORIGINS
CORS_ORIGINS=http://localhost:3000,http://localhost:5173
```

**Issue**: Wrong API URL

```bash
# Check frontend .env
VITE_API_URL=http://localhost:8000
```

### No demo incidents appear

**Issue**: Auto-generation disabled

```bash
# Enable in .env
AUTO_GENERATE_DEMO=true

# Or manually trigger
curl -X POST http://localhost:8000/api/demo/generate
```

### AI provider not working

**Issue**: OpenAI API errors

```bash
# Verify API key is set
echo $OPENAI_API_KEY

# Check provider is configured
AI_PROVIDER=openai

# View backend logs for detailed errors
docker compose logs backend | grep -i openai
```

### Database migration issues

```bash
# Reset database (WARNING: deletes all data)
rm backend/data/rca_copilot.db
alembic upgrade head

# Or with Docker
docker compose down -v
docker compose up --build
```

### Performance issues

**Issue**: Slow analysis on large incidents

```bash
# Reduce signal retention
# Implement custom filtering in ingestion pipeline

# Increase rate limits
RATE_LIMIT_PER_MINUTE=200

# Use PostgreSQL instead of SQLite for better concurrency
docker compose --profile postgres up
```

## Contributing

We welcome contributions! Please follow these guidelines:

### Getting Started

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/amazing-feature`
3. Make your changes
4. Add tests for new functionality
5. Run the test suite: `pytest`
6. Format code: `black app tests && isort app tests`
7. Commit changes: `git commit -m 'Add amazing feature'`
8. Push to branch: `git push origin feature/amazing-feature`
9. Open a Pull Request

### Code Standards

- Follow PEP 8 style guide for Python
- Use type hints for all function signatures
- Write docstrings for all public APIs
- Maintain test coverage above 80%
- Use semantic commit messages

### Pull Request Process

1. Ensure all tests pass
2. Update documentation for new features
3. Add entry to CHANGELOG.md (if exists)
4. Request review from maintainers
5. Address review feedback
6. Squash commits before merge (if requested)

### Bug Reports

Include:
- Environment details (OS, Python version, Docker version)
- Steps to reproduce
- Expected vs actual behavior
- Relevant logs/screenshots
- Sample data (if applicable, redacted)

### Feature Requests

Include:
- Use case description
- Proposed implementation approach
- Alternative solutions considered
- Breaking changes (if any)

## License

MIT License

Copyright (c) 2024 RCA Copilot Contributors

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.

---

## Support

- **Documentation**: See [architecture.md](./architecture.md) and [security.md](./security.md)
- **Issues**: Report bugs and request features via GitHub Issues
- **Discussions**: Join community discussions on GitHub Discussions

## Roadmap

- [ ] Support for more AI providers (Claude, Gemini, local models)
- [ ] Advanced pattern matching with ML-based similarity detection
- [ ] Slack/PagerDuty integration for alert ingestion
- [ ] Real-time streaming analysis
- [ ] Multi-tenant support
- [ ] Automated remediation suggestions
- [ ] Historical incident analytics dashboard
- [ ] Export postmortems to Confluence/Notion

## Acknowledgments

Built with:
- FastAPI for the REST API framework
- React + TypeScript for the frontend
- SQLAlchemy for database ORM
- scikit-learn for ML-based analysis
- OpenAI for AI-enhanced insights (optional)
- Recharts for data visualization
- Tailwind CSS for styling
