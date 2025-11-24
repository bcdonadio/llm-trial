.PHONY: markdown-lint

markdown-lint:
	uv run pymarkdown --config .pymarkdown.json scan .
