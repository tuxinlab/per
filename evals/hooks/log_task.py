#!/usr/bin/env python3
"""PreToolUse hook: append every subagent spawn to a JSONL log.

Registered for the Task/Agent tool. The purpose is evaluation evidence: it lets
a reviewer prove whether PER actually routed work to a cheaper model instead
of trusting the transcript's description. Never blocks the tool call.
"""

import json
import os
import sys
from datetime import datetime, timezone

LOG = os.environ.get("PER_TASK_LOG")
if not LOG:
    sys.exit(0)

try:
    payload = json.loads(sys.stdin.read() or "{}")
except Exception:
    sys.exit(0)

entry = {
    "ts": datetime.now(timezone.utc).isoformat(),
    "tool": payload.get("tool_name") or payload.get("tool"),
    "model": (payload.get("tool_input") or {}).get("model"),
    "subagent_type": (payload.get("tool_input") or {}).get("subagent_type"),
    "description": (payload.get("tool_input") or {}).get("description"),
}
with open(LOG, "a", encoding="utf-8") as fh:
    fh.write(json.dumps(entry, ensure_ascii=False) + "\n")
sys.exit(0)
