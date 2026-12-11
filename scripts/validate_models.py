#!/usr/bin/env python3
"""Check that the model aliases PER is configured to use look sane.

This script does NOT talk to Claude Code or any provider: there is no public
API that reveals which concrete model an alias resolves to in a given
environment. Its job is narrower and honest: catch typos, unknown aliases,
nonsense in the routing table, and warn when the host forces a single
subagent model (which would silently defeat per-role routing).

Usage:
    python validate_models.py
    python validate_models.py --json
    python validate_models.py --role executor

Exit codes:
    0  no errors (warnings allowed)
    1  at least one error
"""

import argparse
import json
import os
import sys

# Aliases Claude Code is documented to accept on an Agent tool call.
CANDIDATE_ALIASES = {
    "sonnet", "opus", "haiku", "fable",
    "opusplan", "sonnet[1m]", "opus[1m]",
}

# Default PER routing. Keep in sync with references/model-routing.md.
DEFAULT_ROUTING = {
    "planner": "opus",
    "executor": "sonnet",
    "scout": "haiku",
    "reviewer": "opus",
    "escalation": "fable",
}

ROLE_DESCRIPTIONS = {
    "planner": "Plans and decides what to do",
    "executor": "Implements against the plan",
    "scout": "Read-only exploration / search",
    "reviewer": "Independent review and verification",
    "escalation": "High-stakes work only",
}


def _normalize(alias):
    """Lowercase and strip, since aliases are case-insensitive."""
    return (alias or "").strip().lower()


def check_alias(alias):
    """Validate one alias; return (level, message) tuples."""
    problems = []
    a = _normalize(alias)
    if not a:
        problems.append(("error", "empty alias"))
        return problems
    if a not in CANDIDATE_ALIASES:
        problems.append(
            ("error", f"'{alias}' is not a documented Agent-tool model alias")
        )
    return problems


def check_routing(routing):
    """Validate a routing dict {role: alias}."""
    problems = []
    seen = {}
    for role, alias in sorted(routing.items()):
        if role not in ROLE_DESCRIPTIONS:
            problems.append(("error", f"unknown role '{role}'"))
        for level, msg in check_alias(alias):
            problems.append((level, f"{role}: {msg}"))
        key = _normalize(alias)
        if key:
            seen.setdefault(key, []).append(role)

    # An executor on the same tier as the reviewer makes review a formality.
    if "executor" in routing and "reviewer" in routing:
        executor = _normalize(routing["executor"])
        reviewer = _normalize(routing["reviewer"])
        if executor and executor == reviewer:
            problems.append(
                ("error", "executor and reviewer use the same alias; review would not be independent")
            )

    # Spending the escalation tier on the high-volume roles is a cost smell.
    escalation = _normalize(routing.get("escalation"))
    if escalation:
        for role in ("executor", "scout"):
            if role in routing and _normalize(routing[role]) == escalation:
                problems.append(
                    ("warning", f"{role} uses the escalation tier; high-volume role on the most expensive model")
                )
    return problems


def check_environment():
    """Surface host settings that would silently override per-call routing."""
    problems = []
    subagent_model = os.environ.get("CLAUDE_CODE_SUBAGENT_MODEL")
    force = os.environ.get("CLAUDE_CODE_SUBAGENT_MODEL_FORCE")
    if subagent_model:
        problems.append(
            ("warning", f"CLAUDE_CODE_SUBAGENT_MODEL is set to '{subagent_model}'; "
                        "per-call aliases still win, but bare subagents will use this")
        )
    if force == "1":
        problems.append(
            ("error", "CLAUDE_CODE_SUBAGENT_MODEL_FORCE=1: per-call model overrides are ignored; "
                      "PER cannot route roles to different models in this environment")
        )
    return problems


def report(results, as_json):
    errors = [msg for level, msg in results if level == "error"]
    warnings = [msg for level, msg in results if level == "warning"]

    if as_json:
        print(json.dumps({
            "routing": DEFAULT_ROUTING,
            "errors": errors,
            "warnings": warnings,
            "ok": not errors,
        }, indent=2))
    else:
        print("PER model routing check")
        print("=" * 40)
        for role in sorted(DEFAULT_ROUTING):
            alias = DEFAULT_ROUTING[role]
            marker = "ERROR" if any(m.startswith(f"{role}:") for m in errors) else "ok"
            print(f"  {role:<11} {alias:<12} {ROLE_DESCRIPTIONS[role]:<40} [{marker}]")
        print()
        for msg in errors:
            print(f"  error: {msg}")
        for msg in warnings:
            print(f"  warning: {msg}")
        if not errors:
            print("\nNo errors. (This cannot verify provider-side alias mapping; "
                  "only that the configured names are valid aliases.)")

    return 0 if not errors else 1


def main():
    parser = argparse.ArgumentParser(description="Validate PER's model routing table")
    parser.add_argument("--json", action="store_true", help="machine-readable output")
    parser.add_argument("--role", help="only check one role")
    args = parser.parse_args()

    if args.role:
        role = args.role.strip().lower()
        if role not in DEFAULT_ROUTING:
            print(f"error: unknown role '{args.role}' (known: {', '.join(ROLE_DESCRIPTIONS)})")
            return 1
        results = check_routing({role: DEFAULT_ROUTING[role]})
    else:
        results = check_routing(DEFAULT_ROUTING)
        results += check_environment()

    return report(results, args.json)


if __name__ == "__main__":
    sys.exit(main())
