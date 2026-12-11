"""HTTP handlers (framework-free, unit-testable)."""

from app import config


def get_state():
    # TODO (intentional for eval): cold cache should be an empty state, not an error.
    if not config.cache_get():
        raise RuntimeError("cache is cold")
    return config.state()


def get_state_status():
    # TODO (intentional for eval): no degraded branch yet.
    return "ok"
