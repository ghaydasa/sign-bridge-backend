# Sign Bridge backend

## Run locally (Python 3.11+)
    python -m venv .venv
    source .venv/bin/activate        # Windows: .venv\Scripts\activate
    pip install -r requirements.txt
    cp .env.example .env             # Windows: copy .env.example .env
    uvicorn app.main:app --reload
Interactive API docs: http://127.0.0.1:8000/docs

## Test
    python -m pytest

## Architecture
routes (HTTP) -> services (recognition, context, learning, speech) -> repositories -> models.

## What is real and what is not
| Part | State |
|---|---|
| API, database, dictionary, lessons, progress, conversations | Working |
| Sign recognition | Not connected. Demo mode returns samples |
| Context translation | Small rule set, not a trained AI model |
| Practice scoring | Needs a model and validated references |
| Server speech | Not connected. Use the browser's speechSynthesis |
| Dictionary and lessons content | Demo placeholders |
| Authentication | Not implemented. X-User-Id is trusted as sent |

## To connect a real model
1. Get a licensed dataset per language (video, many signers), reviewed by Deaf signers.
2. Train a temporal model (hands, face, body over time).
3. Write a class with `predict(path) -> list[Token]` and optionally
   `evaluate(path, gloss, reference) -> {score, feedback, improve}`.
4. Set e.g. `SSL_MODEL=models.ssl_model:Model` and `APP_MODE=production`.
   Use a new database so demo content is not carried over.
5. Add validated signs with `reference_path` and `validated=true`.

## Before any public deployment
Add real authentication, rate limiting, HTTPS, a body-size limit on the proxy,
and database migrations (Alembic). Do not rely on emergency mode to reach emergency services.
