.PHONY: install run test clean build docs help

# Default Python interpreter
PYTHON := python3

# Default configuration
CONFIG := config.yaml

help:
	@echo "SentinelAudit Makefile Commands"
	@echo ""
	@echo "Commands:"
	@echo "  install     Install dependencies"
	@echo "  run         Run the application"
	@echo "  test        Run tests"
	@echo "  clean       Clean generated files"
	@echo "  build       Build Docker images"
	@echo "  docs        Generate documentation"
	@echo "  help        Show this help message"

install:
	$(PYTHON) -m pip install -r requirements.txt

run:
	$(PYTHON) src/main.py

test:
	pytest tests/

clean:
	rm -rf reports/
	rm -rf data/
	rm -rf *.egg-info/
	rm -rf build/
	rm -rf dist/

build:
	docker-compose build

.PHONY: scan
scan:
	$(PYTHON) src/main.py scan

.PHONY: scan-deep
scan-deep:
	$(PYTHON) src/main.py scan --deep