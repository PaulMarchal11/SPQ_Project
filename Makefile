.PHONY: help install test clean run visualize setup

help: ## Show this help message
	@echo "SPQ Strategy - Available Commands:"
	@echo "=================================="
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-20s\033[0m %s\n", $$1, $$2}'

setup: ## Set up the development environment
	python -m venv .venv
	.venv/bin/pip install --upgrade pip
	.venv/bin/pip install -r requirements.txt
	.venv/bin/pip install -e . --use-pep517

install: ## Install dependencies
	pip install -r requirements.txt
	pip install -e . --use-pep517

test: ## Run tests
	python -m pytest tests/ -v

clean: ## Clean up generated files
	rm -rf __pycache__/
	rm -rf src/__pycache__/
	rm -rf tests/__pycache__/
	rm -rf results/*.png
	rm -rf results/*.json
	rm -rf build/
	rm -rf dist/
	rm -rf *.egg-info/

run: ## Run the complete SPQ strategy pipeline
	python main.py

visualize: ## Generate visualizations from existing results
	python src/visualize_results.py

format: ## Format code with black
	black src/ tests/

lint: ## Run linting with flake8
	flake8 src/ tests/

check: format lint test ## Run all quality checks 