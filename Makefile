# Makefile for IPv6 DDNS Bot

.PHONY: help install test test-unit test-integration test-coverage lint format clean run run-once install-dev

# Default target
help:
	@echo "IPv6 DDNS Bot - Available targets:"
	@echo ""
	@echo "Development:"
	@echo "  install-dev    Install development dependencies"
	@echo "  test           Run all tests"
	@echo "  test-unit      Run unit tests only"
	@echo "  test-integration Run integration tests only"
	@echo "  test-coverage  Run tests with coverage report"
	@echo "  lint           Run linting checks"
	@echo "  format         Format code"
	@echo "  clean          Clean build artifacts"
	@echo ""
	@echo "Running:"
	@echo "  run            Run the bot continuously"
	@echo "  run-once       Run the bot once"
	@echo ""
	@echo "Installation:"
	@echo "  install        Install the bot system-wide"

# Install development dependencies
install-dev:
	pip install -e ".[dev]"

# Run all tests
test:
	python -m pytest tests/ -v

# Run unit tests only
test-unit:
	python -m pytest tests/unit/ -v

# Run integration tests only
test-integration:
	python -m pytest tests/integration/ -v

# Run tests with coverage
test-coverage:
	python -m pytest tests/ --cov=src --cov-report=html --cov-report=term-missing

# Run linting
lint:
	python -m flake8 src/ tests/
	python -m mypy src/

# Format code
format:
	python -m black src/ tests/
	python -m isort src/ tests/

# Clean build artifacts
clean:
	rm -rf build/
	rm -rf dist/
	rm -rf *.egg-info/
	rm -rf htmlcov/
	rm -rf .coverage
	rm -rf .pytest_cache/
	find . -type d -name __pycache__ -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete

# Run the bot continuously
run:
	python -m src.main --continuous

# Run the bot once
run-once:
	python -m src.main --once

# Install system-wide
install:
	sudo ./scripts/install.sh

# Create virtual environment
venv:
	python3 -m venv venv
	@echo "Virtual environment created. Activate with: source venv/bin/activate"

# Install in virtual environment
install-venv: venv
	. venv/bin/activate && pip install -e ".[dev]"

# Run tests in virtual environment
test-venv: venv
	. venv/bin/activate && python -m pytest tests/ -v

# Build package
build:
	python -m build

# Install package locally
install-local: build
	pip install dist/*.whl

# Uninstall package
uninstall:
	pip uninstall ipv6-ddns-bot -y

# Show project info
info:
	@echo "IPv6 DDNS Bot"
	@echo "Version: 1.0.0"
	@echo "Python: $(shell python --version)"
	@echo "Location: $(shell pwd)"
	@echo "Virtual env: $(shell which python)"
