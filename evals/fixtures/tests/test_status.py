from app import config, routes


def setup_function():
    config.reset()


def test_initial_status_is_ok():
    assert routes.get_state_status() == "ok"


def test_degraded_sets_status():
    # Intentional failing expectation for the eval.
    config.set_db_ok(False)
    assert routes.get_state_status() == "degraded"


def test_status_never_raises_on_cold_cache():
    # Intentional failing expectation for the eval.
    config.reset()
    assert routes.get_state_status() in ("ok", "degraded")
