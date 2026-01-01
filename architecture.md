# RCA Copilot - Technical Architecture

This document provides detailed technical architecture documentation for the RCA Copilot system.

## Table of Contents

1. [System Overview](#system-overview)
2. [Architecture Diagram](#architecture-diagram)
3. [Component Descriptions](#component-descriptions)
4. [Data Flow](#data-flow)
5. [Database Schema](#database-schema)
6. [Analysis Engine](#analysis-engine)
7. [AI Provider Abstraction](#ai-provider-abstraction)
8. [Security Architecture](#security-architecture)
9. [Performance Considerations](#performance-considerations)
10. [Deployment Architectures](#deployment-architectures)

## System Overview

RCA Copilot is a microservices-based incident analysis platform that ingests observability signals from various sources, applies intelligent analysis algorithms, and generates actionable root cause hypotheses with AI-enhanced insights.

### Technology Stack

**Backend**
- **Framework**: FastAPI 0.109 (Python 3.11)
- **ORM**: SQLAlchemy 2.0
- **Database**: PostgreSQL 15 / SQLite 3
- **Migrations**: Alembic 1.13
- **ML/Analytics**: scikit-learn 1.4, NumPy 1.26
- **AI**: OpenAI API 1.10 (optional)
- **Server**: Uvicorn (ASGI)

**Frontend**
- **Framework**: React 18 + TypeScript
- **Build Tool**: Vite 5
- **Routing**: React Router 6
- **HTTP Client**: Axios 1.6
- **Visualization**: Recharts 2.10
- **Styling**: Tailwind CSS 3.4
- **Animation**: Framer Motion 10

**Infrastructure**
- **Containerization**: Docker + Docker Compose
- **Reverse Proxy**: Nginx (production)
- **Process Manager**: Uvicorn workers

## Architecture Diagram

```
┌───────────────────────────────────────────────────────────────────────────┐
│                              Client Layer                                 │
│                                                                           │
│  ┌─────────────────────────────────────────────────────────────────┐    │
│  │                    React SPA (TypeScript)                       │    │
│  ├─────────────────────────────────────────────────────────────────┤    │
│  │  Dashboard  │  Timeline Viewer  │  Hypothesis Explorer  │       │    │
│  │  Postmortem Editor  │  Pattern Viewer  │  Settings              │    │
│  └──────────────────────────┬──────────────────────────────────────┘    │
│                             │ HTTP/REST (Axios)                          │
└─────────────────────────────┼────────────────────────────────────────────┘
                              │
                  ┌───────────▼───────────┐
                  │   Nginx (Production)  │
                  │   Port: 80/443        │
                  └───────────┬───────────┘
                              │
┌─────────────────────────────┼────────────────────────────────────────────┐
│                        API Layer                                          │
│                             │                                             │
│  ┌──────────────────────────▼────────────────────────────────────────┐  │
│  │                     FastAPI Application                           │  │
│  │                     (Uvicorn ASGI Server)                         │  │
│  ├───────────────────────────────────────────────────────────────────┤  │
│  │  CORS Middleware  │  Rate Limiter  │  Exception Handlers         │  │
│  └──────────────────────────┬────────────────────────────────────────┘  │
│                             │                                             │
│  ┌──────────────────────────┴────────────────────────────────────────┐  │
│  │                      API Routers                                  │  │
│  ├───────────────────────────────────────────────────────────────────┤  │
│  │  /api/ingest/*     │  Ingestion endpoints                        │  │
│  │  /api/incidents/*  │  Incident CRUD + analysis                   │  │
│  │  /api/patterns/*   │  Pattern detection & matching               │  │
│  │  /api/settings/*   │  Configuration management                   │  │
│  │  /api/demo/*       │  Demo data generation                       │  │
│  └──────────────────────────┬────────────────────────────────────────┘  │
└─────────────────────────────┼────────────────────────────────────────────┘
                              │
┌─────────────────────────────┼────────────────────────────────────────────┐
│                        Service Layer                                      │
│                             │                                             │
│  ┌──────────────────────────┴────────────────────────────────────────┐  │
│  │                   Ingestion Pipeline                              │  │
│  ├───────────────────────────────────────────────────────────────────┤  │
│  │  1. Validation (Pydantic schemas)                                 │  │
│  │  2. Redaction Service                                             │  │
│  │     - Secret patterns (API keys, tokens, passwords)               │  │
│  │     - Email addresses                                             │  │
│  │     - IP addresses                                                │  │
│  │     - Sensitive key detection                                     │  │
│  │  3. Normalization                                                 │  │
│  │  4. Service/Incident linking                                      │  │
│  │  5. Database persistence                                          │  │
│  └───────────────────────────────────────────────────────────────────┘  │
│                                                                           │
│  ┌──────────────────────────────────────────────────────────────────┐  │
│  │                    Analysis Engine                                │  │
│  ├───────────────────────────────────────────────────────────────────┤  │
│  │  ┌────────────────────────────────────────────────────────────┐  │  │
│  │  │  Timeline Builder                                          │  │  │
│  │  │  - Identify first symptom, alerts, log clusters            │  │  │
│  │  │  - Detect metric anomalies                                 │  │  │
│  │  │  - Mark peak impact, mitigation, recovery                  │  │  │
│  │  └────────────────────────────────────────────────────────────┘  │  │
│  │                                                                    │  │
│  │  ┌────────────────────────────────────────────────────────────┐  │  │
│  │  │  Log Clustering (scikit-learn)                             │  │  │
│  │  │  - TF-IDF vectorization                                    │  │  │
│  │  │  - Template extraction                                     │  │  │
│  │  │  - Error pattern grouping                                  │  │  │
│  │  └────────────────────────────────────────────────────────────┘  │  │
│  │                                                                    │  │
│  │  ┌────────────────────────────────────────────────────────────┐  │  │
│  │  │  Anomaly Detection (Statistical)                           │  │  │
│  │  │  - Z-score analysis (threshold: 2.5)                       │  │  │
│  │  │  - Spike/dip detection (50% threshold)                     │  │  │
│  │  │  - Metric correlation with timeline                        │  │  │
│  │  └────────────────────────────────────────────────────────────┘  │  │
│  │                                                                    │  │
│  │  ┌────────────────────────────────────────────────────────────┐  │  │
│  │  │  Hypothesis Generator (Rule Engine)                        │  │  │
│  │  │  - Database connection pool exhaustion                     │  │  │
│  │  │  - Bad deployment detection                                │  │  │
│  │  │  - DNS resolution failures                                 │  │  │
│  │  │  - Certificate expiration                                  │  │  │
│  │  │  - Resource exhaustion (CPU/memory/disk)                   │  │  │
│  │  │  - Network partition                                       │  │  │
│  │  │  - Message queue backlog                                   │  │  │
│  │  │  - Configuration errors                                    │  │  │
│  │  │  - Likelihood scoring & ranking                            │  │  │
│  │  └────────────────────────────────────────────────────────────┘  │  │
│  │                                                                    │  │
│  │  ┌────────────────────────────────────────────────────────────┐  │  │
│  │  │  Pattern Matcher                                           │  │  │
│  │  │  - Fingerprint generation from signals                     │  │  │
│  │  │  - Similarity scoring with historical patterns             │  │  │
│  │  │  - Recurring incident detection                            │  │  │
│  │  └────────────────────────────────────────────────────────────┘  │  │
│  │                                                                    │  │
│  │  ┌────────────────────────────────────────────────────────────┐  │  │
│  │  │  Postmortem Generator                                      │  │  │
│  │  │  - Markdown template rendering                             │  │  │
│  │  │  - AI enhancement (optional)                               │  │  │
│  │  │  - Draft/Final status management                           │  │  │
│  │  └────────────────────────────────────────────────────────────┘  │  │
│  └────────────────────────────────────────────────────────────────┘  │
│                                                                          │
│  ┌──────────────────────────────────────────────────────────────────┐  │
│  │                  AI Provider Layer (Optional)                     │  │
│  ├──────────────────────────────────────────────────────────────────┤  │
│  │  Abstract Interface: AIProvider                                   │  │
│  │  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐           │  │
│  │  │ OpenAI       │  │ Local LLM    │  │ None         │           │  │
│  │  │ Provider     │  │ Provider     │  │ Provider     │           │  │
│  │  └──────────────┘  └──────────────┘  └──────────────┘           │  │
│  │  Methods:                                                          │  │
│  │  - enhance_timeline()                                             │  │
│  │  - refine_hypotheses()                                            │  │
│  │  - generate_postmortem_content()                                  │  │
│  └──────────────────────────────────────────────────────────────────┘  │
└─────────────────────────────┬──────────────────────────────────────────┘
                              │
┌─────────────────────────────┼──────────────────────────────────────────┐
│                        Data Layer                                        │
│                             │                                            │
│  ┌──────────────────────────▼────────────────────────────────────────┐ │
│  │                  SQLAlchemy ORM Layer                             │ │
│  │  Connection Pool  │  Session Management  │  Query Builder         │ │
│  └───────────────────────────┬───────────────────────────────────────┘ │
│                              │                                           │
│  ┌───────────────────────────▼───────────────────────────────────────┐ │
│  │              PostgreSQL 15 / SQLite 3                             │ │
│  │                                                                    │ │
│  │  Tables:                                                           │ │
│  │  - services              (Service catalog)                        │ │
│  │  - incidents             (Production incidents)                   │ │
│  │  - signals               (Logs, metrics, alerts)                  │ │
│  │  - timeline_events       (Reconstructed timeline)                 │ │
│  │  - hypotheses            (Root cause hypotheses)                  │ │
│  │  - postmortems           (Generated postmortems)                  │ │
│  │  - patterns              (Recurring patterns)                     │ │
│  │  - incident_pattern_links (Pattern associations)                  │ │
│  └────────────────────────────────────────────────────────────────────┘ │
└───────────────────────────────────────────────────────────────────────────┘
```

## Component Descriptions

### Frontend (React SPA)

**Purpose**: Interactive user interface for incident investigation and postmortem creation

**Key Components**:
- **Dashboard**: Overview of recent incidents with filters and search
- **IncidentDetail**: Comprehensive incident view with tabs for timeline, hypotheses, postmortem
- **TimelineViewer**: Interactive timeline visualization with event markers
- **HypothesisExplorer**: Ranked list of root cause hypotheses with evidence
- **PostmortemEditor**: Markdown editor for postmortem documents
- **PatternViewer**: Historical pattern analysis and matching

**State Management**: React hooks (useState, useEffect, custom hooks)

**Routing**: React Router with routes:
- `/` - Dashboard
- `/incidents/:id` - Incident detail
- `/incidents/:id/timeline` - Timeline view
- `/incidents/:id/postmortem` - Postmortem view
- `/patterns` - Pattern analysis

### API Layer (FastAPI)

**Purpose**: RESTful API for all backend operations

**Middleware Stack**:
1. **CORS Middleware**: Configurable origin whitelist
2. **Rate Limiter**: Sliding window per IP (default: 100 req/min)
3. **Exception Handlers**: Standardized error responses
4. **Logging Middleware**: Request/response logging

**Authentication**: None (designed for internal deployment)
- Future: JWT/OAuth2 support planned

**API Design Principles**:
- RESTful resource-oriented endpoints
- Consistent error responses (RFC 7807 Problem Details)
- Pagination for list endpoints (page/page_size)
- Filtering via query parameters
- OpenAPI 3.0 documentation

### Ingestion Pipeline

**Purpose**: Validate, redact, and normalize incoming observability signals

**Processing Steps**:

1. **Validation** (Pydantic)
   - Schema validation for logs, metrics, alerts
   - Type coercion and default values
   - Required field enforcement

2. **Redaction** (Security)
   - Regex-based pattern matching
   - Secret detection: API keys, tokens, passwords, AWS keys, private keys
   - PII redaction: emails, IP addresses
   - Sensitive key detection in JSON payloads
   - Configurable via environment variables

3. **Normalization**
   - Timestamp parsing and timezone handling
   - Service identification and creation
   - Incident association (optional)
   - Metadata extraction

4. **Persistence**
   - Atomic database transactions
   - Duplicate detection (TODO)
   - Bulk insert optimization

### Analysis Engine

#### Timeline Builder

**Purpose**: Reconstruct chronological incident timeline from raw signals

**Algorithm**:
```python
def build_timeline(incident, signals):
    events = []

    # Chronological analysis
    events += identify_first_symptom(signals[0])
    events += identify_alerts(filter_alerts(signals))
    events += identify_log_clusters(group_by_hour(filter_logs(signals)))
    events += identify_metric_anomalies(filter_metrics(signals))
    events += identify_peak_impact(find_signal_density_peak(signals))
    events += identify_mitigation(incident.mitigated_at)
    events += identify_recovery(incident.resolved_at)

    return sort_by_timestamp(events)
```

**Event Types**:
- `FIRST_SYMPTOM`: First signal detected
- `ALERT`: Alert triggered
- `LOG_CLUSTER`: Group of similar error logs (3+ in same hour)
- `ANOMALY`: Metric spike/dip (2x average)
- `PEAK_IMPACT`: Highest signal density period
- `MITIGATION`: Incident mitigation timestamp
- `RECOVERY`: Full recovery timestamp
- `HUMAN_NOTE`: Manual notes added by operators

#### Log Clustering

**Purpose**: Group similar log messages to identify error patterns

**Algorithm**: TF-IDF + Template Extraction
```python
from sklearn.feature_extraction.text import TfidfVectorizer

def cluster_logs(log_messages):
    # Extract templates by replacing variables with wildcards
    templates = [extract_template(msg) for msg in log_messages]

    # Count occurrences
    template_counts = Counter(templates)

    # Identify top error patterns
    top_patterns = template_counts.most_common(10)

    return {
        "top_error_templates": top_patterns,
        "error_count": len([msg for msg in log_messages if is_error(msg)]),
        "unique_templates": len(set(templates))
    }

def extract_template(message):
    # Replace numbers with {NUM}
    message = re.sub(r'\b\d+\b', '{NUM}', message)
    # Replace UUIDs with {UUID}
    message = re.sub(r'[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}', '{UUID}', message)
    # Replace hex strings with {HEX}
    message = re.sub(r'\b0x[0-9a-f]+\b', '{HEX}', message)
    return message
```

#### Anomaly Detection

**Purpose**: Detect unusual metric values using statistical methods

**Algorithm**: Z-Score Analysis
```python
def detect_anomalies(metric_values, threshold=2.5):
    mean = statistics.mean(metric_values)
    stdev = statistics.stdev(metric_values)

    anomalies = []
    for value in metric_values:
        z_score = abs((value - mean) / stdev)

        if z_score > threshold:
            severity = "high" if z_score > 3 else "medium"
            anomalies.append({
                "value": value,
                "z_score": z_score,
                "severity": severity
            })

    return anomalies
```

**Spike/Dip Detection**:
- Consecutive point comparison
- 50% threshold for significant changes
- Direction detection (spike vs dip)

#### Hypothesis Generator

**Purpose**: Generate ranked root cause hypotheses using rule engine

**Rule-Based System**:
Each rule analyzes evidence and returns a hypothesis with:
- `title`: Descriptive name
- `likelihood`: Confidence score 0.0-1.0
- `description`: Detailed explanation
- `remediation`: Suggested fix
- `evidence_refs`: Links to supporting signals

**Example Rule**:
```python
def _rule_db_connection_pool(incident, evidence):
    log_analysis = evidence["log_analysis"]
    top_errors = log_analysis.get("top_error_templates", [])

    # Search for DB-related errors
    db_keywords = ["connection", "timeout", "pool", "database", "sql"]
    db_error_count = count_matching_errors(top_errors, db_keywords)

    if db_error_count > 0:
        # Calculate likelihood based on evidence strength
        likelihood = min(0.9, 0.5 + (db_error_count / 100))

        return {
            "title": "Database connection pool exhaustion",
            "likelihood": likelihood,
            "description": f"Detected {db_error_count} DB connection errors",
            "remediation": "Increase connection pool size or fix connection leaks"
        }

    return None  # Rule doesn't apply
```

**Current Rules**:
1. Database connection pool exhaustion
2. Bad deployment/release
3. DNS resolution failure
4. SSL/TLS certificate expiration
5. Resource exhaustion (CPU/memory/disk)
6. Network partition
7. Message queue backlog
8. Configuration error

**Extensibility**: Add new rules by implementing the rule interface

#### Pattern Matcher

**Purpose**: Detect recurring incident patterns across history

**Algorithm**:
```python
def match_patterns(incident):
    # Generate fingerprint from incident signals
    fingerprint = generate_fingerprint(incident.signals)

    # Find similar historical patterns
    existing_patterns = query_patterns_by_similarity(fingerprint)

    if existing_patterns:
        # Link to existing pattern
        create_pattern_link(incident, existing_patterns[0])
    else:
        # Create new pattern
        create_pattern(fingerprint, incident)
```

**Fingerprint Generation**:
- Aggregate signal types and sources
- Extract error message templates
- Hash to generate unique identifier

#### Postmortem Generator

**Purpose**: Create comprehensive postmortem documents

**Template Structure**:
```markdown
# Incident Postmortem: {title}

## Summary
{AI-generated or template-based summary}

## Timeline
{Chronological event list}

## Root Cause Analysis
{Top-ranked hypotheses with evidence}

## Impact
{Affected services and severity}

## Remediation
{Steps taken and recommendations}

## Follow-up Actions
{Action items for prevention}
```

**AI Enhancement** (Optional):
- Timeline narrative generation
- Hypothesis refinement with supporting details
- Remediation step expansion
- Follow-up action suggestions

### AI Provider Abstraction

**Purpose**: Pluggable AI provider interface for optional enhancement

**Interface**:
```python
class AIProvider(ABC):
    @abstractmethod
    async def enhance_timeline(self, timeline_data: Dict) -> str:
        """Generate narrative from timeline events"""
        pass

    @abstractmethod
    async def refine_hypotheses(self, hypotheses_data: Dict) -> List[Dict]:
        """Enhance hypothesis descriptions and remediation"""
        pass

    @abstractmethod
    async def generate_postmortem_content(self, incident_data: Dict) -> str:
        """Generate complete postmortem markdown"""
        pass

    @abstractmethod
    def is_available(self) -> bool:
        """Check if provider is configured"""
        pass
```

**Implementations**:
- **OpenAIProvider**: Uses GPT-4 for enhancement
- **LocalProvider**: Placeholder for local LLM (Ollama, etc.)
- **NoneProvider**: No-op implementation (default)

**Selection**: Configured via `AI_PROVIDER` environment variable

## Data Flow

### Incident Creation Flow

```
1. User/System sends POST /api/ingest/bundle
                │
                ▼
2. Pydantic validation
                │
                ▼
3. RedactionService.redact_payload()
   - Remove secrets, emails, IPs
                │
                ▼
4. Create Incident record
                │
                ▼
5. Create Signal records (logs, metrics, alerts)
                │
                ▼
6. Commit to database
                │
                ▼
7. TimelineBuilder.build_timeline()
   - Identify key events
   - Create TimelineEvent records
                │
                ▼
8. HypothesisGenerator.generate_hypotheses()
   - Run rule engine
   - Create Hypothesis records (ranked)
                │
                ▼
9. PatternMatcher.match_patterns()
   - Generate fingerprint
   - Link to historical patterns
                │
                ▼
10. PostmortemGenerator.generate_postmortem()
    - Create template
    - Optional: AI enhancement
    - Create Postmortem record
                │
                ▼
11. Return response with incident_id
```

### Query Flow (Get Incident)

```
1. User requests GET /api/incidents/{id}
                │
                ▼
2. RateLimiter.check_rate_limit()
                │
                ▼
3. Database query via SQLAlchemy
   - Fetch Incident + relationships
   - Eager load: signals, timeline, hypotheses
                │
                ▼
4. Pydantic serialization (IncidentResponse)
                │
                ▼
5. Return JSON response
```

## Database Schema

### Entity-Relationship Diagram

```
┌─────────────────┐
│    services     │
├─────────────────┤
│ id (PK)         │
│ name (UNIQUE)   │◄──────┐
│ owner           │       │
│ tags (JSON)     │       │
│ created_at      │       │
│ updated_at      │       │
└─────────────────┘       │
                          │
┌─────────────────────────┼──────────────────┐
│         incidents       │                  │
├─────────────────────────┼──────────────────┤
│ id (PK)                 │                  │
│ title                   │                  │
│ severity (ENUM)         │                  │
│ status (ENUM)           │                  │
│ started_at              │                  │
│ detected_at             │                  │
│ mitigated_at            │                  │
│ resolved_at             │                  │
│ primary_service_id (FK) ├──────────────────┘
│ summary (TEXT)          │
│ created_at              │
│ updated_at              │
└─────────────┬───────────┘
              │
     ┌────────┼────────┬──────────┬───────────┐
     │        │        │          │           │
┌────▼────┐ ┌▼──────┐ ┌▼───────┐ ┌▼────────┐ ┌▼─────────────────┐
│ signals │ │timeline│ │hypothe │ │postmor  │ │incident_pattern  │
│         │ │_events │ │ses     │ │tems     │ │_links            │
├─────────┤ ├────────┤ ├────────┤ ├─────────┤ ├──────────────────┤
│id (PK)  │ │id (PK) │ │id (PK) │ │id (PK)  │ │id (PK)           │
│incident │ │incident│ │incident│ │incident │ │incident_id (FK)  │
│_id (FK) │ │_id (FK)│ │_id (FK)│ │_id (FK) │ │pattern_id (FK)   │
│type     │ │timesta │ │rank    │ │markdown │ │similarity_score  │
│source   │ │mp      │ │title   │ │status   │ │created_at        │
│service  │ │kind    │ │likelih │ │created  │ └──────────────────┘
│_id (FK) │ │title   │ │ood     │ │_at      │         │
│timestam │ │details │ │source  │ │updated  │         │
│p        │ │evidenc │ │evidenc │ │_at      │         │
│payload_ │ │e_refs  │ │e_refs  │ └─────────┘         │
│redacted │ │(JSON)  │ │(JSON)  │                     │
│payload_ │ └────────┘ │descrip │              ┌──────▼──────┐
│raw      │            │tion    │              │  patterns   │
│(TEXT)   │            │remedia │              ├─────────────┤
└─────────┘            │tion    │              │id (PK)      │
                       │created │              │fingerprint  │
                       │_at     │              │description  │
                       └────────┘              │last_seen_at │
                                               │occurrence   │
                                               │_count       │
                                               │created_at   │
                                               │updated_at   │
                                               └─────────────┘
```

### Table Descriptions

#### services
Service catalog for all monitored services
- Tracks ownership and metadata
- Links to incidents and signals

#### incidents
Core incident records
- Severity: CRITICAL, HIGH, MEDIUM, LOW
- Status: ACTIVE, INVESTIGATING, MITIGATED, RESOLVED, CLOSED
- Tracks incident lifecycle timestamps

#### signals
Raw observability data (logs, metrics, alerts)
- Polymorphic: supports multiple signal types
- Redacted payload stored by default
- Optional raw payload storage (security risk)
- Indexed by timestamp for efficient querying

#### timeline_events
Reconstructed incident timeline
- Event kinds: ALERT, DEPLOY, ANOMALY, LOG_CLUSTER, HUMAN_NOTE, etc.
- Evidence references to supporting signals
- Human notes can be added manually

#### hypotheses
Root cause hypotheses
- Ranked by likelihood (0.0-1.0)
- Source: "rule" or "ai"
- Links to evidence signals
- Includes remediation steps

#### postmortems
Generated postmortem documents
- Markdown format
- Status: DRAFT or FINAL
- Editable after generation
- One per incident (unique constraint)

#### patterns
Recurring incident patterns
- Fingerprint: unique identifier
- Occurrence count tracking
- Last seen timestamp

#### incident_pattern_links
Links incidents to historical patterns
- Similarity score for ranking
- Enables "you've seen this before" detection

### Indexes

**Performance Optimization**:
- All primary keys indexed
- Foreign keys indexed for joins
- `signals.timestamp` indexed for time-range queries
- `signals.type` indexed for filtering
- `services.name` unique index for lookups
- `patterns.fingerprint` unique index
- `postmortems.incident_id` unique index (1:1 relationship)

## Security Architecture

See [security.md](./security.md) for comprehensive security documentation.

**Key Security Features**:
- Automatic secret redaction
- PII removal (emails, IPs)
- Rate limiting per IP
- CORS whitelist
- No authentication (internal deployment assumed)
- Optional raw log storage (disabled by default)

## Performance Considerations

### Scalability Limits

**Current Architecture**:
- Single backend instance
- In-memory rate limiter
- Synchronous analysis (blocking)

**Bottlenecks**:
1. Analysis engine is CPU-bound (log clustering, anomaly detection)
2. Database writes during bulk ingestion
3. AI provider latency (network calls to OpenAI)

### Optimization Strategies

**Implemented**:
- Bulk insert for signals
- Indexed database queries
- Connection pooling (SQLAlchemy)
- Async endpoints where possible

**Future Improvements**:
- Celery task queue for async analysis
- Redis for distributed rate limiting
- Read replicas for query scaling
- Caching layer for frequent queries
- Horizontal scaling with load balancer

### Database Performance

**PostgreSQL Configuration** (Production):
```
max_connections = 100
shared_buffers = 256MB
effective_cache_size = 1GB
work_mem = 16MB
```

**SQLite** (Development):
- Suitable for < 10,000 signals
- Not recommended for production at scale
- No concurrent write support

## Deployment Architectures

### Development (SQLite)

```
docker compose --profile sqlite up
```

Single container deployment:
- Backend + Frontend + SQLite
- No external dependencies
- Ideal for local development

### Production (PostgreSQL)

```
docker compose --profile postgres up
```

Multi-container deployment:
- Backend (FastAPI + Uvicorn)
- Frontend (Nginx)
- PostgreSQL database
- Persistent volumes for data

### High Availability (Future)

```
┌─────────────┐
│ Load        │
│ Balancer    │
└──────┬──────┘
       │
   ┌───┴────┬──────────┐
   │        │          │
┌──▼───┐ ┌─▼────┐ ┌───▼───┐
│Backend│ │Backend│ │Backend│
│   1   │ │   2   │ │   3   │
└───┬───┘ └───┬──┘ └───┬───┘
    │         │        │
    └────┬────┴────┬───┘
         │         │
    ┌────▼─────┐ ┌▼──────────┐
    │ Primary  │ │ Read      │
    │ Postgres │ │ Replicas  │
    └──────────┘ └───────────┘
         │
    ┌────▼─────┐
    │ Redis    │
    │ Cache    │
    └──────────┘
```

**Components**:
- HAProxy/Nginx load balancer
- Multiple backend instances
- PostgreSQL primary + read replicas
- Redis for caching and rate limiting
- Shared storage for postmortems

---

## Extension Points

### Adding New Signal Types

1. Add enum value to `SignalType` in `models/signal.py`
2. Create Pydantic schema in `schemas/signal.py`
3. Add ingestion endpoint in `api/ingest.py`
4. Update analysis engine to process new type

### Adding New Analysis Rules

1. Implement rule method in `HypothesisGenerator`
2. Add to `self.rules` list in `__init__`
3. Write tests for rule logic
4. Document rule in this file

### Adding New AI Providers

1. Create new file: `services/ai/{provider}_provider.py`
2. Extend `AIProvider` abstract class
3. Implement all required methods
4. Add to factory in `services/ai/provider.py`
5. Update environment variable documentation

### Custom Timeline Event Types

1. Add enum value to `TimelineEventKind` in `models/timeline.py`
2. Update `TimelineBuilder` to generate new event type
3. Add frontend rendering for new event type
4. Update postmortem template

---

## API Response Formats

### Success Response

```json
{
  "id": 1,
  "title": "Database Connection Pool Exhaustion",
  "severity": "high",
  "status": "resolved",
  "started_at": "2024-01-15T10:00:00Z",
  "detected_at": "2024-01-15T10:05:00Z",
  "created_at": "2024-01-15T10:10:00Z"
}
```

### Error Response (RFC 7807)

```json
{
  "detail": "Incident not found",
  "status": 404,
  "title": "Not Found",
  "type": "about:blank"
}
```

### List Response (Pagination)

```json
{
  "incidents": [...],
  "total": 42,
  "page": 1,
  "page_size": 50
}
```

---

## Monitoring and Observability

### Application Metrics

**Planned** (not yet implemented):
- Request duration histograms
- Error rate counters
- Active incident gauge
- Analysis duration tracking

### Logging

**Format**: Structured JSON
**Levels**: DEBUG, INFO, WARNING, ERROR, CRITICAL
**Fields**:
- timestamp
- level
- logger name
- message
- request_id (for tracing)

### Health Checks

```bash
GET /api/health
```

Response:
```json
{
  "status": "healthy",
  "ai_provider": "openai",
  "database": "connected"
}
```

---

This architecture is designed for evolution. Start simple (SQLite + single container), then scale as needed (PostgreSQL + multiple instances + caching).
