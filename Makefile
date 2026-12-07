.PHONY: help install test test-html test-cov test-open lint format security clean run all

# Default target
.DEFAULT_GOAL := help

# Variables
# Try python3 first, fall back to python if not available
PYTHON := $(shell command -v python3 2>/dev/null || command -v python 2>/dev/null || echo python3)
PIP := $(PYTHON) -m pip
PYTEST := $(PYTHON) -m pytest
RUFF := $(PYTHON) -m ruff
BLACK := $(PYTHON) -m black
MYPY := $(PYTHON) -m mypy
BANDIT := $(PYTHON) -m bandit
SAFETY := $(PYTHON) -m safety
SRC_DIR := src
TEST_DIR := tests
OUTPUT_DIR := output
TEST_RESULTS_DIR := test_results

# Colors for output
BLUE := \033[0;34m
GREEN := \033[0;32m
YELLOW := \033[0;33m
RED := \033[0;31m
NC := \033[0m # No Color

##@ General

help: ## Display this help message
	@echo "$(BLUE)Storage Automation - Makefile Commands$(NC)"
	@echo ""
	@awk 'BEGIN {FS = ":.*##"; printf "Usage:\n  make $(YELLOW)<target>$(NC)\n"} /^[a-zA-Z_-]+:.*?##/ { printf "  $(BLUE)%-20s$(NC) %s\n", $$1, $$2 } /^##@/ { printf "\n$(GREEN)%s$(NC)\n", substr($$0, 5) } ' $(MAKEFILE_LIST)

##@ Setup

install: ## Install dependencies
	@echo "$(GREEN)Installing dependencies...$(NC)"
	$(PIP) install -r requirements.txt
	@echo "$(GREEN)✅ Dependencies installed$(NC)"

install-dev: ## Install dev dependencies
	@echo "$(GREEN)Installing dev dependencies...$(NC)"
	$(PIP) install -r requirements.txt
	$(PIP) install pytest-watch pytest-xdist
	@echo "$(GREEN)✅ Dev dependencies installed$(NC)"

##@ Testing

test: test-unit ## Run all tests (unit by default)

test-all: ## Run all test types (unit + integration + e2e)
	@echo "$(GREEN)Running all tests...$(NC)"
	$(PYTEST) $(TEST_DIR)/ -v
	@echo "$(GREEN)✅ All tests complete$(NC)"

test-unit: ## Run unit tests only
	@echo "$(GREEN)Running unit tests...$(NC)"
	$(PYTEST) $(TEST_DIR)/unit/ -v
	@echo "$(GREEN)✅ Unit tests complete$(NC)"

test-integration: ## Run integration tests only
	@echo "$(GREEN)Running integration tests...$(NC)"
	$(PYTEST) $(TEST_DIR)/integration/ -v
	@echo "$(GREEN)✅ Integration tests complete$(NC)"

test-e2e: ## Run end-to-end tests only
	@echo "$(GREEN)Running end-to-end tests...$(NC)"
	$(PYTEST) $(TEST_DIR)/e2e/ -v
	@echo "$(GREEN)✅ E2E tests complete$(NC)"

test-cov: ## Run all tests with coverage
	@echo "$(GREEN)Running all tests with coverage...$(NC)"
	$(PYTEST) $(TEST_DIR)/ -v --cov=$(SRC_DIR) --cov-report=term
	@echo "$(GREEN)✅ Tests complete$(NC)"

test-unit-cov: ## Run unit tests with coverage
	@echo "$(GREEN)Running unit tests with coverage...$(NC)"
	$(PYTEST) $(TEST_DIR)/unit/ -v --cov=$(SRC_DIR) --cov-report=term
	@echo "$(GREEN)✅ Unit tests complete$(NC)"

test-html: ## Run all tests and generate HTML reports
	@echo "$(GREEN)Running all tests with HTML reports...$(NC)"
	mkdir -p $(TEST_RESULTS_DIR)
	$(PYTEST) $(TEST_DIR)/ \
		-v \
		--tb=short \
		--cov=$(SRC_DIR) \
		--cov-report=html:$(TEST_RESULTS_DIR)/coverage_html \
		--cov-report=term \
		--html=$(TEST_RESULTS_DIR)/test_report.html \
		--self-contained-html \
		--junitxml=$(TEST_RESULTS_DIR)/junit.xml
	@echo ""
	@echo "$(GREEN)✅ Test Results:$(NC)"
	@echo "  📊 HTML Report:    $(TEST_RESULTS_DIR)/test_report.html"
	@echo "  📈 Coverage:       $(TEST_RESULTS_DIR)/coverage_html/index.html"
	@echo "  📄 JUnit XML:      $(TEST_RESULTS_DIR)/junit.xml"

test-unit-html: ## Run unit tests and generate HTML reports
	@echo "$(GREEN)Running unit tests with HTML reports...$(NC)"
	mkdir -p $(TEST_RESULTS_DIR)
	$(PYTEST) $(TEST_DIR)/unit/ \
		-v \
		--tb=short \
		--cov=$(SRC_DIR) \
		--cov-report=html:$(TEST_RESULTS_DIR)/coverage_html \
		--cov-report=term \
		--html=$(TEST_RESULTS_DIR)/test_report_unit.html \
		--self-contained-html
	@echo "$(GREEN)✅ Unit test report: $(TEST_RESULTS_DIR)/test_report_unit.html$(NC)"

test-integration-html: ## Run integration tests and generate HTML reports
	@echo "$(GREEN)Running integration tests with HTML reports...$(NC)"
	mkdir -p $(TEST_RESULTS_DIR)
	$(PYTEST) $(TEST_DIR)/integration/ \
		-v \
		--tb=short \
		--html=$(TEST_RESULTS_DIR)/test_report_integration.html \
		--self-contained-html
	@echo "$(GREEN)✅ Integration test report: $(TEST_RESULTS_DIR)/test_report_integration.html$(NC)"

test-e2e-html: ## Run e2e tests and generate HTML reports
	@echo "$(GREEN)Running e2e tests with HTML reports...$(NC)"
	mkdir -p $(TEST_RESULTS_DIR)
	$(PYTEST) $(TEST_DIR)/e2e/ \
		-v \
		--tb=short \
		--html=$(TEST_RESULTS_DIR)/test_report_e2e.html \
		--self-contained-html
	@echo "$(GREEN)✅ E2E test report: $(TEST_RESULTS_DIR)/test_report_e2e.html$(NC)"

test-open: test-html ## Run all tests and open HTML reports in browser
	@echo "$(GREEN)Opening reports in browser...$(NC)"
	@if [ "$$(uname)" = "Darwin" ]; then \
		open $(TEST_RESULTS_DIR)/test_report.html; \
		open $(TEST_RESULTS_DIR)/coverage_html/index.html; \
	elif [ "$$(uname)" = "Linux" ]; then \
		xdg-open $(TEST_RESULTS_DIR)/test_report.html 2>/dev/null || true; \
		xdg-open $(TEST_RESULTS_DIR)/coverage_html/index.html 2>/dev/null || true; \
	fi

test-watch: ## Run tests in watch mode (rerun on file changes)
	@echo "$(GREEN)Running tests in watch mode...$(NC)"
	ptw $(TEST_DIR)/ $(SRC_DIR)/

test-parallel: ## Run tests in parallel (faster)
	@echo "$(GREEN)Running tests in parallel...$(NC)"
	$(PYTEST) $(TEST_DIR)/ -v -n auto

test-failed: ## Rerun only failed tests
	@echo "$(GREEN)Rerunning failed tests...$(NC)"
	$(PYTEST) $(TEST_DIR)/ -v --lf

##@ Code Quality

lint: ## Run linting checks (ruff only)
	@echo "$(GREEN)Running linting checks...$(NC)"
	$(RUFF) check $(SRC_DIR)/ $(TEST_DIR)/
	@echo "$(GREEN)✅ Linting complete$(NC)"

lint-fix: ## Fix linting issues automatically
	@echo "$(GREEN)Fixing linting issues...$(NC)"
	$(RUFF) check --fix --unsafe-fixes $(SRC_DIR)/ $(TEST_DIR)/
	@echo "$(GREEN)✅ Linting issues fixed$(NC)"

format: ## Format code with Black and Ruff
	@echo "$(GREEN)Formatting code...$(NC)"
	$(BLACK) $(SRC_DIR)/ $(TEST_DIR)/
	$(RUFF) check --fix --unsafe-fixes $(SRC_DIR)/ $(TEST_DIR)/
	@echo "$(GREEN)✅ Code formatted$(NC)"

format-check: ## Check if code is formatted (no changes)
	@echo "$(GREEN)Checking code formatting...$(NC)"
	$(BLACK) --check $(SRC_DIR)/ $(TEST_DIR)/
	@echo "$(GREEN)✅ Format check complete$(NC)"

security: ## Run security scans (Bandit + Safety)
	@echo "$(GREEN)Running security scans...$(NC)"
	@echo "$(BLUE)Running Bandit...$(NC)"
	$(BANDIT) -r $(SRC_DIR)/ -f json -o bandit-report.json || true
	$(BANDIT) -r $(SRC_DIR)/ -f screen
	@echo "$(BLUE)Running Safety...$(NC)"
	$(SAFETY) check --json || true
	@echo "$(GREEN)✅ Security scan complete$(NC)"

check-all: format-check lint security test-cov ## Run all quality checks
	@echo "$(GREEN)✅ All quality checks passed!$(NC)"

##@ Application

run: ## Run the application
	@echo "$(GREEN)Running storage automation...$(NC)"
	$(PYTHON) -m $(SRC_DIR).main
	@echo "$(GREEN)✅ Application complete$(NC)"

##@ Cleanup

clean: ## Clean generated files
	@echo "$(YELLOW)Cleaning generated files...$(NC)"
	rm -rf $(OUTPUT_DIR)
	rm -rf $(TEST_RESULTS_DIR)
	rm -rf .pytest_cache
	rm -rf .coverage
	rm -rf htmlcov
	rm -rf .mypy_cache
	rm -rf .ruff_cache
	rm -rf bandit-report.json
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete
	find . -type f -name "*.pyo" -delete
	find . -type f -name "*.egg-info" -exec rm -rf {} + 2>/dev/null || true
	@echo "$(GREEN)✅ Cleanup complete$(NC)"

clean-all: clean ## Clean everything including venv
	@echo "$(YELLOW)Cleaning everything...$(NC)"
	rm -rf venv/
	@echo "$(GREEN)✅ Deep cleanup complete$(NC)"

##@ Docker (Future)

docker-build: ## Build Docker image
	@echo "$(GREEN)Building Docker image...$(NC)"
	docker build -t storage-automation:latest .
	@echo "$(GREEN)✅ Docker image built$(NC)"

docker-run: ## Run in Docker container
	@echo "$(GREEN)Running in Docker...$(NC)"
	docker run --rm -v $$(pwd)/data:/app/data -v $$(pwd)/output:/app/output storage-automation:latest
	@echo "$(GREEN)✅ Docker run complete$(NC)"

##@ CI/CD

ci: install format-check lint security test-html ## Run full CI pipeline
	@echo "$(GREEN)✅ CI pipeline complete!$(NC)"

pre-commit: format lint test ## Run before committing
	@echo "$(GREEN)✅ Ready to commit!$(NC)"

##@ Information

info: ## Show project information
	@echo "$(BLUE)Storage Automation Project$(NC)"
	@echo ""
	@echo "Python:    $$($(PYTHON) --version)"
	@echo "Pytest:    $$($(PYTEST) --version)"
	@echo "Pip:       $$($(PIP) --version)"
	@echo ""
	@echo "Directories:"
	@echo "  Source:        $(SRC_DIR)/"
	@echo "  Tests:         $(TEST_DIR)/"
	@echo "  Output:        $(OUTPUT_DIR)/"
	@echo "  Test Results:  $(TEST_RESULTS_DIR)/"

list: ## List all source files
	@echo "$(BLUE)Source Files:$(NC)"
	@find $(SRC_DIR) -name "*.py" | sort
	@echo ""
	@echo "$(BLUE)Test Files:$(NC)"
	@find $(TEST_DIR) -name "*.py" | sort

count: ## Count lines of code
	@echo "$(BLUE)Lines of Code:$(NC)"
	@echo "Source:"
	@find $(SRC_DIR) -name "*.py" -exec wc -l {} + | tail -1
	@echo "Tests:"
	@find $(TEST_DIR) -name "*.py" -exec wc -l {} + | tail -1

##@ All

all: install format lint security test-html run ## Do everything
	@echo "$(GREEN)✅ Everything complete!$(NC)"
