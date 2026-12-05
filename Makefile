.PHONY: setup test lint build validate
PYTHON ?= python3
setup:
	$(PYTHON) -m pip install -r requirements.txt
test:
	$(PYTHON) -m unittest discover -s tests -v
lint:
	$(PYTHON) -m compileall -q collectors tests
build:
	$(PYTHON) -m collectors.build_isolated dist
validate:
	cd dist && $(PYTHON) -m collectors.validate_catalog
