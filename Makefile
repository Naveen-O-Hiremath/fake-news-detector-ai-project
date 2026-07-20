.PHONY: up down build logs backend-shell migrate revision test-backend test-frontend lint fmt seed

up:
	docker compose up --build -d

down:
	docker compose down

build:
	docker compose build

logs:
	docker compose logs -f --tail=200

backend-shell:
	docker compose exec backend bash

migrate:
	docker compose exec backend alembic upgrade head

revision:
	docker compose exec backend alembic revision --autogenerate -m "$(m)"

test-backend:
	docker compose exec backend pytest --cov=app --cov-report=term-missing --cov-report=html

test-frontend:
	cd frontend && npx playwright test

lint:
	docker compose exec backend ruff check . && docker compose exec backend mypy app
	cd frontend && npm run lint

fmt:
	docker compose exec backend ruff format .
	cd frontend && npm run format

seed:
	docker compose exec backend python -m app.scripts.seed
