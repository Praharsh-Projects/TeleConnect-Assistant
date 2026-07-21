.PHONY: install format lint typecheck test evaluate frontend-check audit verify run

install:
	uv venv --python 3.12 .venv
	uv pip install --python .venv/bin/python -r requirements-dev.txt
	cd frontend && npm ci

format:
	.venv/bin/ruff format backend tests scripts

lint:
	.venv/bin/ruff format --check backend tests scripts
	.venv/bin/ruff check backend tests scripts

typecheck:
	.venv/bin/mypy backend

test:
	mkdir -p reports
	.venv/bin/python -m pytest --cov=backend --cov-report=term-missing --cov-report=xml:coverage.xml --junitxml=reports/backend-junit.xml

evaluate:
	.venv/bin/python -m scripts.run_evaluation

frontend-check:
	cd frontend && npm run check

audit:
	.venv/bin/pip-audit -r requirements.txt
	cd frontend && npm audit --audit-level=high

verify: lint typecheck test evaluate frontend-check audit

run:
	.venv/bin/uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000
