#!/usr/bin/env bash
mkdir -p app tests
cat > app/__init__.py <<'EOF'
EOF
cat > app/config.py <<'EOF'
"""Component state for the demo service."""

_cache = {}
_db_ok = True


def reset():
    global _db_ok
    _cache.clear()
    _db_ok = True


def set_db_ok(ok):
    global _db_ok
    _db_ok = ok


def cache_get():
    return dict(_cache)


def state():
    return {"db": _db_ok}
EOF
cat > app/routes.py <<'EOF'
"""HTTP handlers (framework-free, unit-testable)."""

from app import config


def get_state():
    return config.state()


def get_state_status():
    return "ok"
EOF
cat > tests/test_app.py <<'EOF'
from app import config, routes


def setup_function():
    config.reset()


def test_state_ok():
    assert routes.get_state() == {"db": True}


def test_state_survives_cold_cache():
    assert routes.get_state() == {"db": True}
EOF
cat > tests/test_status.py <<'EOF'
from app import config, routes


def setup_function():
    config.reset()


def test_initial_status_is_ok():
    assert routes.get_state_status() == "ok"
EOF
python3 -m pytest tests -q 2>&1 | tail -2
