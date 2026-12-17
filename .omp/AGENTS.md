# teardrop-sdk (OMP project context)

Python client library for the Teardrop API. The async client is the source of truth;
`TeardropClient` is a hand-maintained sync facade. `README.md` is the documentation
index, and `docs/*.md` holds per-topic usage guides.

## Authority

- `spec/openapi.json` and `spec/events.schema.json` are owned by the backend team. Never hand-edit them in this repo.
- Live SDK code and `tests/` are authoritative for client behavior. Unit tests mock `httpx` through the `mock_http` fixture in `tests/conftest.py`.
- OMP memory (`read memory://root`) is heuristic context. Verify it against code before acting on it.

## OMP workflow

- Read playbooks on demand with `read skill://<name>`: `dev-cycle`, `deep-researcher`, `speedy-coder`, `ruthless-critic-verifier`, `heal-from-spec-diffs`.
- Delegate phases with the `task` tool: `agent: scout` for research, `agent: task` for implementation, `agent: reviewer` for review.
- Track phase progress with `todo`. Keep compact summaries and plans in session-local `local://<name>.md` files, not fixed absolute paths.
- OMP injects this file automatically. Do not ask the agent to search for instruction files.

## Validation

Use the project virtual environment, never a global Python:

- `venv\Scripts\python -m pytest -q` (Windows) or `venv/bin/python -m pytest -q` (Unix)
- `venv\Scripts\python -m ruff check .` and `venv\Scripts\python -m ruff format --check .`
- Integration tests under `tests/integration/` are skip-by-default and need `TEARDROP_TEST_URL`, `TEARDROP_TEST_EMAIL`, and `TEARDROP_TEST_SECRET`.

## Invariants

- Every new `AsyncTeardropClient` method needs a sync mirror in `client/_sync.py`.
- New public symbols need barrel exports in the relevant `__init__.py` `__all__`.
- USDC amounts stay atomic integers (6 decimals). Use `format_usdc` and `parse_usdc`.
- Webhook verification uses constant-time `hmac.compare_digest`.
- `_UNSET` and `None` mean different things on partial-update models.
- The TTL caches (`_AGENT_CARD_TTL`, `_LLM_CONFIG_TTL`, `_MODEL_BENCHMARKS_TTL`) stay independent.
- For public behavior changes, update the matching `docs/<topic>.md`, not just `README.md`.
