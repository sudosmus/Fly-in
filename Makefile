PYTHON = python3
MAP ?= maps/easy/01_linear_path.txt

install:
	$(PYTHON) -m pip install flake8 mypy pygame-ce

visual:
	$(PYTHON) main.py $(MAP) --visual

run:
	$(PYTHON) main.py $(MAP)

debug:
	$(PYTHON) -m pdb main.py $(MAP)

clean:
	rm -rf __pycache__ .mypy_cache
	find . -name ".pyc" -delete

lint:
	flake8
	mypy . --warn-return-any --warn-unused-ignores --ignore-missing-imports --disallow-untyped-defs --check-untyped-defs

lint-strict:
	flake8 .
	mypy . --strict

.PHONY: install run debug clean lint lint-strict visual