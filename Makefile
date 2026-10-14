MAIN := fly_in.py
MAP := maps/easy/01_linear_path.txt
PYTHON := python3
VENV := .venv
BIN := $(VENV)/bin

install:
	$(PYTHON) -m venv $(VENV)
	$(BIN)/pip install -r requirements.txt

run:
	$(BIN)/python3 $(MAIN) $(MAP)

debug:
	$(BIN)/python3 -m pdb $(MAIN) $(MAP)

clean:
	find . -type d -name "__pycache__" -exec rm -rf {} +
	find . -type d -name ".mypy_cache" -exec rm -rf {} +

lint:
	$(BIN)/flake8 . --extend-exclude=.venv
	$(BIN)/mypy . --warn-return-any --warn-unused-ignores --ignore-missing-imports --disallow-untyped-defs --check-untyped-defs

.PHONY: install run debug clean lint
