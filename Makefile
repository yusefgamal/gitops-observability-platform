.PHONY: install lint test run docker-build docker-up k8s-apply

install:
	pip install -r requirements.txt

lint:
	ruff check .

test:
	pytest

run:
	uvicorn app.main:app --reload

docker-build:
	docker build -t gitops-observability-platform:local .

docker-up:
	docker compose up --build

k8s-apply:
	kubectl apply -f k8s/app/
