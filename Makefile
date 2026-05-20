.PHONY: install run debug clean lint lint-strict test build

VENV_DIR := .venv
PYTHON   := $(VENV_DIR)/bin/python3
PIP      := $(VENV_DIR)/bin/pip
CONFIG   := config.txt
MAIN     := a_maze_ing.py

install:
	python3 -m venv $(VENV_DIR)
	$(PIP) install --upgrade pip
	$(PIP) install -e ".[dev]"

run:
	@if [ ! -d "$(VENV_DIR)" ]; then python3 $(MAIN) $(CONFIG); else $(PYTHON) $(MAIN) $(CONFIG); fi

debug:
	@if [ ! -d "$(VENV_DIR)" ]; then python3 -m pdb $(MAIN) $(CONFIG); else $(PYTHON) -m pdb $(MAIN) $(CONFIG); fi

clean:
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name ".mypy_cache" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name "*.egg-info" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name "dist" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name "build" -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete 2>/dev/null || true

lint:
	$(PYTHON) -m flake8 mazegen/ a_maze_ing.py
	$(PYTHON) -m mypy mazegen/ a_maze_ing.py --warn-return-any --warn-unused-ignores --ignore-missing-imports --disallow-untyped-defs --check-untyped-defs

lint-strict:
	$(PYTHON) -m flake8 mazegen/ a_maze_ing.py
	$(PYTHON) -m mypy mazegen/ a_maze_ing.py --strict

test:
	$(PYTHON) -m pytest tests/ -v

build:
	$(PYTHON) -m build
