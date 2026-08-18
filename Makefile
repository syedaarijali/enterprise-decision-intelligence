.PHONY: install test lint run seed docker-up docker-down
install:
	pip install -e ".[dev]"
test:
	pytest
lint:
	ruff check src tests
run:
	uvicorn decision_intelligence.api.main:app --reload
seed:
	python -m decision_intelligence.db.seed
docker-up:
	docker compose up --build
docker-down:
	docker compose down

