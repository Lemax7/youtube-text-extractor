# List available commands
default:
    @just --list

# --- Dev workflow ---

# Run all tests
test *args:
    uv run pytest tests/ {{args}}

# Run linter
lint:
    ruff check .

# Auto-format code
fmt:
    ruff format .

# Lint + format
check: lint fmt

# Type check
typecheck:
    uv run mypy src/youtube_text_extractor/

# Install in dev mode
install:
    pip install -e ".[dev]"

# --- CLI ---

# Fetch transcript
fetch *args:
    uv run python -m youtube_text_extractor {{args}}

# Search videos
search query *args:
    uv run python -m youtube_text_extractor --search "{{query}}" {{args}}
