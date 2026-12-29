# Job Offer Analyzer

Turns job offers into structured data, compares them with a CV and also 
answers questions about contracts from Polish labour law, quoting the source.

## Status

Work in progress, built in stages.

| Stage | State |
|---|---|
| Setup: API, database, migrations, LLM interface, CI | done |
| Extracting offers into validated data | next |
| Matching offers against a CV | planned |
| Questions about labour law, with cited articles | planned |
| Agent, evaluation, local model, Azure | planned |

For now the API has one endpoint: `GET /health`, which checks the database
connection and the `vector` extension.

## Stack

Python 3.14 · FastAPI · PostgreSQL 16 with pgvector · Anthropic API (Claude) ·
uv · Docker Compose · pytest · GitHub Actions

## Running it

```bash
cp .env.example .env
docker compose up --build
curl http://localhost:8000/health
```

Migrations run when the API starts. `ANTHROPIC_API_KEY` is only needed for
calls to the model, not to start the API.

To run the API without Docker, keep only the database in it:

```bash
docker compose up -d db
uv run --env-file .env uvicorn app.main:app --reload
```

## Tests

```bash
docker compose up -d db
uv run pytest
```

The tests need PostgreSQL but no API key: the model is replaced by a fake
client. Each database test gets its own temporary database.

## Design decisions

- **One interface for all models.** The rest of the app only knows
  `app/llm/base.py`. `LLM_PROVIDER` and `LLM_MODEL` choose what is behind it.
- **The model proposes, the code checks.** Answers have to follow a schema, and
  an answer that was cut off or refused is an error, not a partial result.
- **Migrations are plain SQL files**, run in order by a small runner in
  `app/db.py`. All new migrations share one transaction, so a failed run leaves
  the database as it was.

## Data

Real job offers and CVs are never committed. They stay in `data/private/`,
which git and Docker ignore.
