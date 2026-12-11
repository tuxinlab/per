"""Tests for scripts/validate_models.py — normal, boundary, and abnormal cases."""

import importlib.util
import pathlib

SCRIPT = pathlib.Path(__file__).resolve().parent.parent / "scripts" / "validate_models.py"
_spec = importlib.util.spec_from_file_location("validate_models", SCRIPT)
assert _spec and _spec.loader
vm = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(vm)


def levels(results):
    return [level for level, _ in results]


def test_default_routing_has_no_errors():
    assert levels(vm.check_routing(vm.DEFAULT_ROUTING)) == []


def test_single_role_check_does_not_invent_cross_role_warnings():
    # Regression: a partial routing dict used to compare missing keys as "" and
    # emit a bogus "scout uses the escalation tier" warning.
    results = vm.check_routing({"executor": "sonnet"})
    assert results == []


def test_unknown_alias_is_an_error():
    results = vm.check_routing({"executor": "snonet"})
    assert any(level == "error" for level in levels(results))
    assert any("documented" in msg for _, msg in results)


def test_empty_alias_is_an_error():
    results = vm.check_routing({"planner": "  "})
    assert ("error", "planner: empty alias") in results


def test_alias_is_case_and_space_insensitive():
    assert vm.check_alias(" Opus ") == []


def test_executor_equal_to_reviewer_is_an_error():
    results = vm.check_routing({"executor": "opus", "reviewer": "opus"})
    assert any("not be independent" in msg for level, msg in results if level == "error")


def test_high_volume_role_on_escalation_tier_warns():
    results = vm.check_routing(
        {"executor": "fable", "scout": "haiku", "escalation": "fable"}
    )
    assert any("executor uses the escalation tier" in msg for _, msg in results)


def test_unknown_role_is_an_error():
    results = vm.check_routing({"implementer": "sonnet"})
    assert any("unknown role" in msg for _, msg in results)


def test_force_env_var_is_an_error(monkeypatch):
    monkeypatch.setenv("CLAUDE_CODE_SUBAGENT_MODEL_FORCE", "1")
    results = vm.check_environment()
    assert any("overrides are ignored" in msg for level, msg in results if level == "error")


def test_subagent_model_env_var_is_a_warning_only(monkeypatch):
    monkeypatch.setenv("CLAUDE_CODE_SUBAGENT_MODEL", "haiku")
    results = vm.check_environment()
    assert levels(results) == ["warning"]
