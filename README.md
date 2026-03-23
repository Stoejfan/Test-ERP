# AI-First ERP System

A minimalistic, AI-first Enterprise Resource Planning system. AI is the primary interaction layer — not a bolt-on — with a universal command bar (Cmd+K) for natural language queries and actions across all modules.

## Tech Stack

- **Backend**: Python 3.12+ / FastAPI
- **Frontend**: Next.js 14 / TypeScript / Tailwind CSS / shadcn/ui
- **Database**: PostgreSQL 16 + pgvector
- **AI**: LiteLLM (multi-provider) + sentence-transformers
- **Task Queue**: Celery + Redis

## Modules

| Module | Description |
|--------|-------------|
| Finance | Invoicing, accounts, journal entries, budgets |
| Projects | Tasks, time tracking, resource allocation |
| HR | Employee records, leave management, payroll |
| Inventory | Stock management, purchase orders, suppliers |
| CRM | Contacts, deals pipeline, activities |
| Sales | Quotes, orders, pricing rules |

## Quick Start

```bash
# Setup everything
make setup

# Start development
make dev
```

Backend runs at `http://localhost:8000`, frontend at `http://localhost:3000`.

## Development

```bash
make dev-backend    # Backend only
make dev-frontend   # Frontend only
make test           # Run tests
make migrate        # Run DB migrations
make seed           # Seed sample data
make lint           # Lint code
```

## Environment

Copy `.env.example` to `.env` and configure your API keys:

```bash
cp .env.example .env
```

## API Documentation

Once running, visit `http://localhost:8000/docs` for interactive API docs.
