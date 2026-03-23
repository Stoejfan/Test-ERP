.PHONY: dev dev-backend dev-frontend test migrate seed setup

# Development
dev:
	docker compose up -d db redis
	@echo "Starting backend and frontend..."
	$(MAKE) dev-backend & $(MAKE) dev-frontend & wait

dev-backend:
	cd backend && uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

dev-frontend:
	cd frontend && npm run dev

# Database
migrate:
	cd backend && alembic upgrade head

migrate-create:
	cd backend && alembic revision --autogenerate -m "$(msg)"

seed:
	cd backend && python -m scripts.seed_data

superuser:
	cd backend && python -m scripts.create_superuser

# Testing
test:
	cd backend && pytest -v

test-cov:
	cd backend && pytest --cov=app --cov-report=html

test-e2e:
	cd frontend && npx playwright test

# Setup
setup:
	docker compose up -d db redis
	cd backend && pip install -e ".[dev]"
	cd frontend && npm install
	$(MAKE) migrate
	$(MAKE) seed
	@echo "Setup complete! Run 'make dev' to start."

# Docker
up:
	docker compose up -d

down:
	docker compose down

build:
	docker compose build

# Lint
lint:
	cd backend && ruff check app/
	cd frontend && npm run lint

format:
	cd backend && ruff format app/
	cd frontend && npm run format
