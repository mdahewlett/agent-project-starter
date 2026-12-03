.DEFAULT_GOAL := help
.PHONY: help setup dev be-dev fe-dev sdk contracts lint format format-check typecheck test deadcode architecture build check ci hook-test tools-lint tools-format tools-format-check tools-typecheck tools-check docs-check docs-format be-lint be-format be-format-check be-typecheck be-test be-deadcode be-semgrep be-contracts be-build fe-lint fe-format fe-format-check fe-typecheck fe-test fe-deadcode fe-contracts fe-build agent-format-fe agent-format-be agent-format-tools agent-format-docs agent-check-fe agent-check-be agent-check-tools agent-check-docs

help:
	@echo "make setup       Install locked frontend and backend dependencies"
	@echo "make dev         Run the web app and API together"
	@echo "make sdk         Export OpenAPI and regenerate typed frontend hooks"
	@echo "make format      Apply formatters"
	@echo "make check       Run every non-mutating quality gate and build"
	@echo "make hook-test   Test portable Claude/Codex hook behavior"

setup:
	@node -e 'const [major, minor] = process.versions.node.split(".").map(Number); if (major !== 24 || minor < 15) { console.error("Node 24.15+ (24.x) is required; use .node-version or .nvmrc"); process.exit(1) }'
	uv sync --project backend --locked
	npm --prefix web ci

dev:
	python3 scripts/dev.py

be-dev:
	cd backend && uv run --locked uvicorn app.main:app --reload --port 8000

fe-dev:
	npm --prefix web run dev

sdk:
	cd backend && uv run --locked python scripts/export_openapi.py
	npm --prefix web run api:generate

contracts: be-contracts fe-contracts
lint: be-lint fe-lint tools-lint
format: be-format fe-format tools-format docs-format
format-check: be-format-check fe-format-check tools-format-check docs-check
typecheck: be-typecheck fe-typecheck tools-typecheck
test: be-test fe-test hook-test
deadcode: be-deadcode fe-deadcode
architecture: be-semgrep
build: be-build fe-build
check: format-check lint typecheck test deadcode architecture contracts build
ci: check

be-lint:
	cd backend && uv run --locked ruff check .

be-format:
	cd backend && uv run --locked ruff format .

be-format-check:
	cd backend && uv run --locked ruff format --check .

be-typecheck:
	cd backend && uv run --locked basedpyright

be-test:
	cd backend && uv run --locked pytest

be-deadcode:
	cd backend && uv run --locked vulture

be-semgrep:
	cd backend && uv run --locked semgrep scan --config .semgrep.yml src --error --metrics off --disable-version-check

be-contracts:
	cd backend && uv run --locked python scripts/export_openapi.py --check

be-build:
	cd backend && uv build --no-sources --out-dir dist

fe-lint:
	npm --prefix web run lint

fe-format:
	npm --prefix web run format

fe-format-check:
	npm --prefix web run format:check

fe-typecheck:
	npm --prefix web run typecheck

fe-test:
	npm --prefix web run test

fe-deadcode:
	npm --prefix web run deadcode

fe-contracts:
	npm --prefix web run api:check

fe-build:
	npm --prefix web run build

tools-lint:
	uv run --project backend --locked ruff check --config backend/pyproject.toml scripts tests

tools-format:
	uv run --project backend --locked ruff format --config backend/pyproject.toml scripts tests

tools-format-check:
	uv run --project backend --locked ruff format --check --config backend/pyproject.toml scripts tests

tools-typecheck:
	uv run --project backend --locked basedpyright --project pyrightconfig.json

hook-test:
	python3 -m unittest discover -s tests -p 'test_*.py' -v

tools-check: tools-format-check tools-lint tools-typecheck hook-test

docs-check:
	cd web && npx --no-install prettier --config .prettierrc --check '../*.md' '../*.json' '../docs/**/*.md' '../decisions/**/*.md' '../.claude/rules/*.md' '../.claude/*.json' '../.codex/*.json' '../.github/workflows/*.yml'

docs-format:
	cd web && npx --no-install prettier --config .prettierrc --write '../*.md' '../*.json' '../docs/**/*.md' '../decisions/**/*.md' '../.claude/rules/*.md' '../.claude/*.json' '../.codex/*.json' '../.github/workflows/*.yml'

agent-format-fe: fe-format
agent-format-be: be-format
agent-format-tools: tools-format
agent-format-docs: docs-format
agent-check-fe: fe-format-check fe-lint fe-typecheck fe-test fe-contracts
agent-check-be: be-format-check be-lint be-typecheck be-test be-semgrep be-contracts
agent-check-tools: tools-check
agent-check-docs: docs-check
