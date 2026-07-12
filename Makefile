.PHONY: help install dev lint test run clean docs

help:
	@echo "Praroop Development Commands"
	@echo "============================="
	@echo "make install     - Install dependencies"
	@echo "make install-dev - Install development dependencies"
	@echo "make dev         - Create venv and install"
	@echo "make lint        - Run linting and type checks"
	@echo "make test        - Run tests"
	@echo "make run         - Run development server"
	@echo "make clean       - Clean build artifacts"

install:
	pip install -r requirements.txt

install-dev:
	pip install -r requirements.txt
	pip install -e ".[dev]"

dev:
	python -m venv .venv
	@echo "Virtual environment created. Activate with: .venv/Scripts/activate (Windows) or source .venv/bin/activate (Unix)"
	pip install -r requirements.txt

lint:
	black backend tests
	ruff check backend tests
	mypy backend

test:
	pytest -v --tb=short

run:
	uvicorn backend.app.main:app --reload

clean:
	find . -type d -name __pycache__ -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete
	find . -type d -name "*.egg-info" -exec rm -rf {} +
	rm -rf .pytest_cache
	rm -rf .coverage
	rm -rf htmlcov
	rm -rf dist build
