
install:  ## Install Python dependencies
	pip install -r requirements.txt

test:  ## Run all tests
	PYTHONPATH=. pytest

test-runner:  ## Run tests using the test runner script (recommended)
	python run_tests.py

test-unit:  ## Run unit tests only
	PYTHONPATH=. pytest tests/unit/

test-integration:  ## Run integration tests only
	PYTHONPATH=. pytest tests/integration/

test-coverage:  ## Run tests with coverage report
	PYTHONPATH=. pytest --cov=app --cov-report=html --cov-report=term

run:  ## Run the application locally
	uvicorn main:app --reload --host 0.0.0.0 --port 8000

docker-up:  ## Start all services with Docker
	docker-compose up --build

docker-down:  ## Stop all Docker services
	docker-compose down

docker-migrate:  ## Run database migrations in Docker
	docker-compose --profile migration run --rm migrate

docker-logs:  ## View Docker container logs
	docker-compose logs -f notes-api

docker-logs-db:  ## View Database container logs
	docker-compose logs -f db

docker-shell:  ## Access shell in Docker container
	docker-compose exec notes-api sh

docker-reset:  ## Reset Docker environment (stops containers and removes volumes)
	docker-compose down -v
	docker-compose up --build

docker-test:  ## Run tests in Docker environment
	docker-compose --profile testing up test-db -d
	docker-compose exec notes-api pytest

clean:  ## Clean up temporary files
	find . -type d -name "__pycache__" -delete
	find . -type f -name "*.pyc" -delete
	find . -type d -name "*.egg-info" -exec rm -rf {} +
	rm -rf .pytest_cache
	rm -rf htmlcov

setup-env:  ## Setup environment file from template
	cp .env.example .env
	@echo "Environment file created. Please edit .env with your settings."

validate:  ## Validate the setup
	python test_setup.py

db-migrate:  ## Run database migrations
	alembic upgrade head

db-revision:  ## Create new database revision
	alembic revision --autogenerate -m "$(msg)"

format:  ## Format code with black
	black .

lint:  ## Lint code with flake8
	flake8 app/ tests/