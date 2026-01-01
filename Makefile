.PHONY: help up down build dev test lint format clean logs shell-backend shell-frontend migrate demo

help: ## Show this help message
	@echo "RCA Copilot - Available Commands"
	@echo "================================="
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-20s\033[0m %s\n", $$1, $$2}'

up: ## Start all services (SQLite mode - default)
	docker compose --profile sqlite up --build

up-postgres: ## Start all services with Postgres
	docker compose --profile postgres up --build

down: ## Stop all services
	docker compose --profile sqlite down
	docker compose --profile postgres down

build: ## Build all Docker images
	docker compose build

dev: ## Run backend and frontend in development mode (locally, not Docker)
	@echo "Starting development servers..."
	@echo "Backend: http://localhost:8000"
	@echo "Frontend: http://localhost:5173"
	@make -j2 dev-backend dev-frontend

dev-backend: ## Run backend in development mode
	cd backend && pip install -r requirements.txt && uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

dev-frontend: ## Run frontend in development mode
	cd frontend && npm install && npm run dev

test: ## Run all backend tests
	cd backend && pytest -v

test-watch: ## Run tests in watch mode
	cd backend && pytest-watch -v

lint: ## Lint all code
	cd backend && black --check app tests && isort --check-only app tests && mypy app
	cd frontend && npm run lint

format: ## Format all code
	cd backend && black app tests && isort app tests
	cd frontend && npm run format

clean: ## Clean up generated files and containers
	docker compose --profile sqlite down -v
	docker compose --profile postgres down -v
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete 2>/dev/null || true
	find . -type d -name ".pytest_cache" -exec rm -rf {} + 2>/dev/null || true
	rm -rf backend/data/*.db backend/data/*.db-journal
	rm -rf frontend/dist frontend/node_modules

logs: ## Tail logs from all services
	docker compose logs -f

logs-backend: ## Tail backend logs
	docker compose logs -f backend backend-sqlite

logs-frontend: ## Tail frontend logs
	docker compose logs -f frontend

shell-backend: ## Open shell in backend container
	docker compose exec backend bash || docker compose exec backend-sqlite bash

shell-frontend: ## Open shell in frontend container
	docker compose exec frontend sh

migrate: ## Run database migrations
	docker compose exec backend alembic upgrade head || docker compose exec backend-sqlite alembic upgrade head

migrate-create: ## Create a new migration (usage: make migrate-create MSG="description")
	docker compose exec backend alembic revision --autogenerate -m "$(MSG)" || docker compose exec backend-sqlite alembic revision --autogenerate -m "$(MSG)"

demo: ## Generate demo incidents (requires running backend)
	curl -X POST http://localhost:8000/api/demo/generate

ingest-sample: ## Ingest sample data
	cd backend && python scripts/ingest_sample.py

install-deps-backend: ## Install backend dependencies locally
	cd backend && pip install -r requirements.txt

install-deps-frontend: ## Install frontend dependencies locally
	cd frontend && npm install

# Quick start command
quick-start: ## Quick start guide
	@echo "╔══════════════════════════════════════════════════════════╗"
	@echo "║         RCA Copilot - Quick Start Guide                 ║"
	@echo "╚══════════════════════════════════════════════════════════╝"
	@echo ""
	@echo "1. Copy .env.example to .env (optional):"
	@echo "   cp .env.example .env"
	@echo ""
	@echo "2. Start with SQLite (recommended for quick start):"
	@echo "   make up"
	@echo ""
	@echo "   OR start with Postgres:"
	@echo "   make up-postgres"
	@echo ""
	@echo "3. Access the application:"
	@echo "   Frontend: http://localhost:3000"
	@echo "   Backend API: http://localhost:8000"
	@echo "   API Docs: http://localhost:8000/docs"
	@echo ""
	@echo "4. Generate demo data:"
	@echo "   make demo"
	@echo ""
	@echo "For more commands, run: make help"
