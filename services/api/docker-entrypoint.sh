#!/bin/sh
set -eu

# Materialize the Compose/Dokploy runtime variables where pydantic-settings
# expects the API's .env file. Values are JSON-quoted, which is dotenv-safe.
python - <<'PY'
import json
import os
from pathlib import Path

keys = (
    "DATABASE_URL",
    "APP_ENV",
    "API_BASE_URL",
    "WEB_ORIGIN",
    "AUTH_SECRET",
    "AUTH_TOKEN_TTL_MINUTES",
    "CONNECTION_TICKET_TTL_SECONDS",
    "LLM_BASE_URL",
    "LLM_API_KEY",
    "LLM_MODEL",
    "LLM_TIMEOUT_SECONDS",
)
path = Path("/app/services/api/.env")
path.write_text("".join(f"{key}={json.dumps(os.environ[key])}\n" for key in keys if key in os.environ), encoding="utf-8")
PY

exec "$@"
