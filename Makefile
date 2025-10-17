# K8s Network Debugger - Makefile
# Build, test and deployment automation

.PHONY: help install dev test lint format build deploy-docker deploy-k8s clean

# Variables
PYTHON := python3
PIP := pip3
NPM := npm
DOCKER := docker
KUBECTL := kubectl

# Colors for output
RED := \033[0;31m
GREEN := \033[0;32m
YELLOW := \033[1;33m
BLUE := \033[0;34m
NC := \033[0m # No Color

help: ## Show help
	@echo "$(BLUE)K8s Network Debugger - Available commands:$(NC)"
	@echo ""
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "  $(GREEN)%-20s$(NC) %s\n", $$1, $$2}'
	@echo ""

install: ## Install dependencies
	@echo "$(BLUE)Installing dependencies...$(NC)"
	$(PIP) install -r requirements.txt
	cd frontend && $(NPM) install
	@echo "$(GREEN)✅ Dependencies installed$(NC)"

dev: ## Run in development mode
	@echo "$(BLUE)Starting in development mode...$(NC)"
	@echo "$(YELLOW)Backend: http://localhost:8000$(NC)"
	@echo "$(YELLOW)Frontend: http://localhost:3000$(NC)"
	@echo "$(YELLOW)Press Ctrl+C to stop$(NC)"
	$(PYTHON) -m uvicorn backend.app:app --reload --host 0.0.0.0 --port 8000 &
	cd frontend && $(NPM) start

test: ## Run all tests with 100% coverage
	@echo "$(BLUE)Running tests with 100% coverage...$(NC)"
	$(PIP) install -r requirements-test.txt
	$(PYTHON) -m pytest tests/ -v --cov=backend --cov=cli --cov-report=term-missing --cov-report=html:htmlcov --cov-fail-under=100
	cd frontend && $(NPM) test -- --coverage --watchAll=false

test-unit: ## Run unit tests only
	@echo "$(BLUE)Running unit tests...$(NC)"
	$(PYTHON) -m pytest tests/unit/ -v --cov=backend --cov=cli --cov-report=term-missing --cov-fail-under=100

test-integration: ## Run integration tests only
	@echo "$(BLUE)Running integration tests...$(NC)"
	$(PYTHON) -m pytest tests/integration/ -v -m integration

test-e2e: ## Run end-to-end tests only
	@echo "$(BLUE)Running end-to-end tests...$(NC)"
	$(PYTHON) -m pytest tests/e2e/ -v -m e2e

test-coverage: ## Generate coverage report
	@echo "$(BLUE)Generating coverage report...$(NC)"
	$(PYTHON) -m pytest tests/ --cov=backend --cov=cli --cov-report=html:htmlcov --cov-report=xml:coverage.xml

test-parallel: ## Run tests in parallel
	@echo "$(BLUE)Running tests in parallel...$(NC)"
	$(PYTHON) -m pytest tests/ -v -n auto

test-quick: ## Run quick tests (unit only, no coverage)
	@echo "$(BLUE)Running quick tests...$(NC)"
	$(PYTHON) -m pytest tests/unit/ -v -x

test-watch: ## Run tests in watch mode
	@echo "$(BLUE)Running tests in watch mode...$(NC)"
	$(PYTHON) -m pytest tests/ -v -f

test-debug: ## Run tests with debug output
	@echo "$(BLUE)Running tests with debug output...$(NC)"
	$(PYTHON) -m pytest tests/ -v -s --tb=long

test-performance: ## Run performance tests
	@echo "$(BLUE)Running performance tests...$(NC)"
	$(PYTHON) -m pytest tests/ -v -m performance --benchmark-only

test-security: ## Run security tests
	@echo "$(BLUE)Running security tests...$(NC)"
	$(PYTHON) -m bandit -r backend/ cli.py
	$(PYTHON) -m safety check

test-lint: ## Run linting
	@echo "$(BLUE)Running linting...$(NC)"
	$(PYTHON) -m flake8 backend/ cli.py tests/
	$(PYTHON) -m black --check backend/ cli.py tests/
	$(PYTHON) -m isort --check-only backend/ cli.py tests/
	$(PYTHON) -m mypy backend/ cli.py

lint: ## Check code
	@echo "$(BLUE)Checking code...$(NC)"
	$(PYTHON) -m flake8 backend/ --max-line-length=100
	$(PYTHON) -m black --check backend/
	cd frontend && $(NPM) run lint

format: ## Format code
	@echo "$(BLUE)Formatting code...$(NC)"
	$(PYTHON) -m black backend/
	cd frontend && $(NPM) run format

build: ## Build Docker images
	@echo "$(BLUE)Building Docker images...$(NC)"
	$(DOCKER) build -t knd-backend .
	$(DOCKER) build -t knd-frontend ./frontend
	@echo "$(GREEN)✅ Images built$(NC)"

deploy-docker: ## Deploy via Docker Compose
	@echo "$(BLUE)Deploying via Docker Compose...$(NC)"
	$(DOCKER) compose up -d
	@echo "$(GREEN)✅ Deployment completed$(NC)"
	@echo "$(YELLOW)Backend: http://localhost:8000$(NC)"
	@echo "$(YELLOW)Frontend: http://localhost:3000$(NC)"

deploy-k8s: ## Deploy to Kubernetes
	@echo "$(BLUE)Deploying to Kubernetes...$(NC)"
	$(KUBECTL) apply -f k8s/
	@echo "$(GREEN)✅ K8s deployment completed$(NC)"
	@echo "$(YELLOW)Check status: kubectl get pods -n knd-system$(NC)"

clean: ## Clean temporary files
	@echo "$(BLUE)Cleaning temporary files...$(NC)"
	find . -type f -name "*.pyc" -delete
	find . -type d -name "__pycache__" -delete
	find . -type d -name "*.egg-info" -exec rm -rf {} +
	cd frontend && $(NPM) run clean
	@echo "$(GREEN)✅ Cleanup completed$(NC)"

setup-cluster: ## Setup test cluster
	@echo "$(BLUE)Setting up test cluster...$(NC)"
	kind create cluster --name knd-test
	$(KUBECTL) apply -f test-applications/
	@echo "$(GREEN)✅ Test cluster setup completed$(NC)"

demo: ## Run demonstration
	@echo "$(BLUE)Running demonstration...$(NC)"
	$(PYTHON) cli.py analyze -n test-apps

cli: ## Run CLI
	@echo "$(BLUE)Running CLI...$(NC)"
	$(PYTHON) cli.py --help

web: ## Run web interface only
	@echo "$(BLUE)Running web interface...$(NC)"
	cd frontend && $(NPM) start

api: ## Run API only
	@echo "$(BLUE)Running API...$(NC)"
	$(PYTHON) -m uvicorn backend.app:app --reload --host 0.0.0.0 --port 8000

logs: ## Show logs
	@echo "$(BLUE)Showing logs...$(NC)"
	$(DOCKER) compose logs -f

status: ## Show status
	@echo "$(BLUE)Service status:$(NC)"
	$(DOCKER) compose ps
	@echo ""
	@echo "$(BLUE)Kubernetes status:$(NC)"
	$(KUBECTL) get pods -n knd-system 2>/dev/null || echo "K8s not deployed"

stop: ## Stop services
	@echo "$(BLUE)Stopping services...$(NC)"
	$(DOCKER) compose down
	@echo "$(GREEN)✅ Services stopped$(NC)"

restart: ## Restart services
	@echo "$(BLUE)Restarting services...$(NC)"
	$(MAKE) stop
	$(MAKE) deploy-docker

health: ## Check service health
	@echo "$(BLUE)Checking service health...$(NC)"
	@curl -s http://localhost:8000/health > /dev/null && echo "$(GREEN)✅ Backend healthy$(NC)" || echo "$(RED)❌ Backend unavailable$(NC)"
	@curl -s http://localhost:3000 > /dev/null && echo "$(GREEN)✅ Frontend healthy$(NC)" || echo "$(RED)❌ Frontend unavailable$(NC)"

docs: ## Generate documentation
	@echo "$(BLUE)Generating documentation...$(NC)"
	$(PYTHON) -m pydoc -w backend/
	@echo "$(GREEN)✅ Documentation generated$(NC)"

security: ## Check security
	@echo "$(BLUE)Checking security...$(NC)"
	$(PYTHON) -m bandit -r backend/
	cd frontend && $(NPM) audit

update: ## Update dependencies
	@echo "$(BLUE)Updating dependencies...$(NC)"
	$(PIP) install --upgrade -r requirements.txt
	cd frontend && $(NPM) update
	@echo "$(GREEN)✅ Dependencies updated$(NC)"

# Default command
.DEFAULT_GOAL := help