"""Endpoints that expose a simpler, lossy view of its state.

BUG (intentional for eval): /api/state returns 500 when the cache is cold
instead of an empty state. Tests encode the desired behavior.
"""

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
