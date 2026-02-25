.Phony: py-format py-analyze
py-format:
	uv run --dev ruff format
py-analyze:
	uv run --dev ruff analyze graph
