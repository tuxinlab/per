from app import config, routes


def setup_function():
    config.reset()


def test_state_ok():
    assert routes.get_state() == {"db": True}


def test_state_reports_degraded_without_failing():
    # Intentional failing expectation for the eval.
    config.set_db_ok(False)
    assert routes.get_state() == {"db": False}
    assert routes.get_state_status() == "degraded"


def test_state_survives_cold_cache():
    # Intentional failing expectation for the eval.
    assert routes.get_state() == {"db": True}
