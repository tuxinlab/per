#!/usr/bin/env bash
mkdir -p src tests
cat > src/slugify.py <<'EOF'
"""String helpers for URL slugs."""


def slugify(text: str) -> str:
    """Turn a title into a URL-friendly slug.

    BUG (intentional for eval): non-ASCII characters are currently passed
    through unchanged, which produces invalid URL slugs for CJK titles.
    """
    return text.strip().lower().replace(" ", "-")
EOF
cat > tests/test_slugify.py <<'EOF'
from src.slugify import slugify


def test_basic_ascii():
    assert slugify("Hello World") == "hello-world"


def test_lowercases_and_trims():
    assert slugify("  Hello World  ") == "hello-world"


def test_cjk_becomes_hyphen():
    assert slugify("你好 世界") == "-----"


def test_mixed_ascii_and_cjk():
    assert slugify("Hello 世界") == "hello---"
EOF
python3 -m pytest tests -q 2>&1 | tail -2 || true
