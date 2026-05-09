.PHONY: dev build test db-migrate docker-dev docker-build

dev:
	bash -lc 'set -euo pipefail; trap "kill 0" EXIT; uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000 & npm --prefix frontend run dev -- --host 0.0.0.0 --port 5173'

build:
	python3 -m compileall backend
	npm --prefix frontend run build

test:
	python3 -m unittest discover -s tests -v

db-migrate:
	cd backend && alembic upgrade head

docker-dev:
	docker compose up --build

docker-build:
	docker compose build
