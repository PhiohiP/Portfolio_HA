.PHONY: install build test site
install:
	pip install -r requirements.txt
build:
	python scripts/build.py
test:
	ruff check natuna scripts tests && pytest -q && npm test
site:
	python -m http.server 8000 --directory site
