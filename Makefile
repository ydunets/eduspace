.PHONY: setup check check-backend check-frontend dev-backend dev-frontend

# The single definition of the quality gate. CI calls check-backend and
# check-frontend directly, so the commands a reviewer runs locally and the
# commands that guard the branch can never drift apart.

setup:
	corepack enable
	pnpm install
	uv sync --directory backend
	uv tool install pre-commit
	pre-commit install

check: check-backend check-frontend

check-backend:
	uv run --directory backend ruff format --check .
	uv run --directory backend ruff check .
	uv run --directory backend mypy
	uv run --directory backend pytest

check-frontend:
	pnpm --filter frontend check
	pnpm --filter frontend lint
	pnpm --filter frontend typecheck
	pnpm --filter frontend test

dev-backend:
	uv run --directory backend fastapi dev app/main.py

dev-frontend:
	pnpm --filter frontend dev
