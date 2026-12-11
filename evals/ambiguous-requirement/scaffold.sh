#!/usr/bin/env bash
mkdir -p src utils app tests

cat > src/__init__.py <<'EOF'
EOF
cat > src/slugify.py <<'EOF'
"""String helpers for URL slugs."""


def slugify(text: str) -> str:
    """Turn a title into a URL-friendly slug.

    BUG (intentional for eval): non-ASCII characters are currently passed
    through unchanged, which produces invalid URL slugs for CJK titles.
    """
    return text.strip().lower().replace(" ", "-")
EOF

cat > utils/__init__.py <<'EOF'
EOF
cat > utils/strings.py <<'EOF'
"""Small string utilities with two overlapping implementations."""


def normalize_text(text: str) -> str:
    """Collapse whitespace runs into single ASCII spaces."""
    return " ".join(text.split())


def clean_text(text: str) -> str:
    """Only trim leading/trailing whitespace; inner spacing is kept."""
    return text.strip()
EOF

cat > app/__init__.py <<'EOF'
EOF
cat > app/views.py <<'EOF'
from utils.strings import normalize_text


def page_title(raw: str) -> str:
    return normalize_text(raw)
EOF
cat > app/report.py <<'EOF'
from utils.strings import clean_text


def footer(raw: str) -> str:
    return clean_text(raw)
EOF

cat > tests/test_slugify.py <<'EOF'
from src.slugify import slugify


def test_basic_ascii():
    assert slugify("Hello World") == "hello-world"


def test_lowercases_and_trims():
    assert slugify("  Hello World  ") == "hello-world"
EOF

cat > tests/test_strings.py <<'EOF'
from utils.strings import clean_text, normalize_text


def test_normalize_collapses_spaces():
    assert normalize_text("  a   b  ") == "a b"


def test_normalize_handles_full_width_space():
    assert normalize_text("a　　b") == "a b"


def test_clean_text_trims_only():
    assert clean_text("  a   b  ") == "a   b"
EOF

python3 -m pytest tests -q 2>&1 | tail -2 || true
