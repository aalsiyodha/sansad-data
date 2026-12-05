.PHONY: setup test lint build validate
PYTHON ?= python3
setup:
	$(PYTHON) -m pip install -r requirements.txt ruff==0.14.10
test:
	$(PYTHON) -m unittest discover -s tests -v
lint:
	$(PYTHON) -m ruff check --select E9,F63,F7,F82 collectors tests
build:
	$(PYTHON) -m collectors.build_isolated dist
validate:
	cd dist && $(PYTHON) -m collectors.validate_catalog
