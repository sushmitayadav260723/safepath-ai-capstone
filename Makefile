.PHONY: help install install-dev setup migrate run test test-cov lint format type-check security clean docker-up docker-down

help:
	@echo "Smart Navigation - Development Commands"
	@echo "========================================"
	@echo "setup              - Complete setup for development"
	@echo "install            - Install production dependencies"
	@echo "install-dev        - Install development dependencies"
	@echo "migrate            - Run database migrations"
	@echo "run                - Run development server"
	@echo "test               - Run tests"
	@echo "test-cov           - Run tests with coverage report"
	@echo "lint               - Run all linters"
	@echo "format             - Format code with Black and isort"
	@echo "type-check         - Run mypy type checking"
	@echo "security           - Run security checks"
	@echo "quality            - Run all quality checks"
	@echo "clean              - Clean up temporary files"
	@echo "docker-up          - Start Docker containers"
	@echo "docker-down        - Stop Docker containers"
	@echo "shell              - Start Django shell"
	@echo "admin              - Create superuser"

setup: clean
	python -m venv venv
	. venv/Scripts/activate && pip install -r requirements.txt
	python manage.py migrate
	@echo "Setup complete! Run 'make run' to start the server."

install:
	pip install -r requirements.txt

install-dev:
	pip install -r requirements.txt
	pip install -e ".[dev]"

migrate:
	python manage.py migrate

migrations:
	python manage.py makemigrations

run:
	python manage.py runserver

shell:
	python manage.py shell

admin:
	python manage.py createsuperuser

test:
	pytest

test-cov:
	pytest --cov=navigator --cov-report=html --cov-report=term-missing

test-fast:
	pytest -n auto

lint:
	flake8 navigator/
	pylint navigator/

format:
	black navigator/
	isort navigator/

type-check:
	mypy navigator/

security:
	bandit -r navigator/

quality: lint type-check security
	@echo "All quality checks passed!"

pre-commit-install:
	pip install pre-commit
	pre-commit install

pre-commit-run:
	pre-commit run --all-files

clean:
	find . -type d -name __pycache__ -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete
	find . -type f -name "*.pyo" -delete
	find . -type f -name "*.egg-info" -delete
	rm -rf build/ dist/ .coverage htmlcov/ .pytest_cache/ .mypy_cache/

docker-up:
	docker-compose up -d

docker-down:
	docker-compose down

docker-logs:
	docker-compose logs -f web

docker-shell:
	docker-compose exec web python manage.py shell

docker-migrate:
	docker-compose exec web python manage.py migrate

docker-admin:
	docker-compose exec web python manage.py createsuperuser

docker-test:
	docker-compose exec web pytest

docker-clean:
	docker-compose down -v

# Development server with hot reload
dev:
	python manage.py runserver 0.0.0.0:8000

# Load sample data
load-fixtures:
	python manage.py loaddata navigator/fixtures/*.json

# Create fixtures
dump-fixtures:
	python manage.py dumpdata navigator --indent 2 > navigator/fixtures/data.json

# Database
db-shell:
	python manage.py dbshell

# Collect static files
static:
	python manage.py collectstatic --noinput

# Reset database (WARNING: deletes all data)
db-reset:
	rm -f db.sqlite3
	python manage.py migrate
	python manage.py createsuperuser

# Check Django settings
check:
	python manage.py check

# Deployment checks
deploy-check: check
	python manage.py check --deploy

# Generate requirements from pip
freeze:
	pip freeze > requirements.txt
