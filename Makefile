.PHONY: setup db run

setup:
	python -m venv .venv && . .venv/bin/activate && pip install -U pip && pip install -e .
	python -m playwright install --with-deps

db:
	psql -U postgres -f scripts/bootstrap.sql

run:
	python -m autolab_map.cli seed-and-run