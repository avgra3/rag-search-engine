.Phony: py-format py-analyze build-cache
py-format:
	uv run --dev ruff format
py-analyze:
	uv run --dev ruff analyze graph
build-cache:
	uv run cli/keyword_search_cli.py build
type-check: py-format
	uv run --dev ty check
