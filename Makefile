MAIN := fly_in.py
MAP := maps/easy/01_linear_path.txt
PYTHON := python3
VENV := .venv
BIN := $(VENV)/bin

install:
	@echo " ✨ Creating venv and installing dependencies..."
	@$(PYTHON) -m venv $(VENV)
	@$(BIN)/pip install -r requirements.txt
	@echo " ✅ venv created and dependencies installed!"

run:
	@echo " ⚙️ Running program with: $(MAP)..."
	@$(BIN)/python3 $(MAIN) $(MAP)

debug:
	@echo " ⚙️ Running program with Debug (pdb)..."
	@$(BIN)/python3 -m pdb $(MAIN) $(MAP)

clean:
	@echo " 🧹 Deleting cache files..."
	@find . -type d -name "__pycache__" -exec rm -rf {} +
	@find . -type d -name ".mypy_cache" -exec rm -rf {} +
	@echo " 🗑️  Cache files deleted!"

lint:
	@echo " 👁️ Checking flake8 and mypy..."
	@$(BIN)/flake8 . --extend-exclude=.venv
	@$(BIN)/mypy . --warn-return-any --warn-unused-ignores \
	--ignore-missing-imports \
	--disallow-untyped-defs --check-untyped-defs

lint-strict:
	@echo " 👁️ Checking flake8 and mypy with '--strict'..."
	@$(BIN)/flake8 . --extend-exclude=.venv
	@$(BIN)/mypy . --strict

.PHONY: install run debug clean lint lint-strict
