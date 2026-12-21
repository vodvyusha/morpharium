.PHONY: check
check:
	.venv/bin/python -m pip check
	.venv/bin/python -m unittest discover -s tests -v
	npm --prefix frontend run build
