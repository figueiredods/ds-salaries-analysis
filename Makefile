# Shortcuts to run the project from scratch.
PYTHON ?= python3

.PHONY: install charts readme test lint all

# Install runtime and development dependencies.
install:
	$(PYTHON) -m pip install -r requirements-dev.txt

# Regenerate every chart in images/ and rebuild README.md.
charts:
	$(PYTHON) -m scripts.run_all

# Rebuild README.md only.
readme:
	$(PYTHON) -m scripts.s11_generate_readme

test:
	$(PYTHON) -m pytest -v

lint:
	$(PYTHON) -m ruff check config.py scripts tests

# Full pipeline: charts -> README -> lint -> tests.
all: charts lint test
