
# AI DB Designer – Technical Assessment Scaffold

This repo provides a **minimal, runnable scaffold** that matches the assessment spec:
- Endpoints: `/spec/parse`, `/schema/generate`, `/schema/apply`, `/query/generate`, `/health`, `/metrics`
- Dockerized (multi-stage, non-root, healthcheck)
- Compose with a Postgres sandbox
- Make targets (`build`, `run`, `test`, `lint`, `sbom` placeholder)

> This is a **baseline** you can extend during the 4‑hour round. It includes safe defaults, structured responses, and places to plug‑in real logic later.

## Run (Dev)
```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

## Run (Docker/Compose)
```bash
make build
make run
# then visit http://localhost:8000/health
```

## API (Quick)
- `POST /spec/parse` → returns `spec_id`, IR stub, ambiguities.
- `POST /schema/generate` → returns `plan_id`, `ddl_bundle` (DDL text), rationale, quality.
- `POST /schema/apply` → attempts to connect to the Postgres sandbox and apply the DDL (transactional).
- `POST /query/generate` → returns placeholder queries + index recommendations.
- `GET /health` → liveness/readiness.
- `GET /metrics` → Prometheus-style text placeholders.

## Security/Compliance (Baseline)
- Non-root container user
- Minimal base image
- Environment-scoped DB URL (no secrets hard-coded)
- Basic audit events in logs

## Files to Extend
- `app/planner.py` → schema synthesis, normalization logic, and index planner.
- `app/executor.py` → DDL apply, dry-run, rollback plan generation.
- `app/eval.py` → correctness/perf/safety scoring hooks.
- `app/contracts.py` → JSON schema contracts and validation rules.

---

© 2025
