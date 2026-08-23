.PHONY: format lint typecheck test validate quality package-check

format:
	ruff format --check src tests scripts

lint:
	ruff check src tests scripts

typecheck:
	mypy src

test:
	pytest

validate:
	PYTHONPATH=src python scripts/validate_platform.py

quality: format lint typecheck test validate

package-check:
	python -m pip wheel --no-deps --wheel-dir dist .
	python scripts/check_package.py
