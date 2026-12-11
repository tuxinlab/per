#!/usr/bin/env python3
"""Measure the real passive-trigger rate of the installed `per` skill.

Unlike skill-creator's run_eval (which registers a fake command and checks
whether the model invokes THAT), this probes the genuinely installed skill:
run `claude -p <query>` and count a trigger when the model calls the Skill
tool with skill="per" (or namespaced variants). Run inside WSL/Linux.

Usage:
    python3 trigger_probe.py --eval-set trigger-eval.json \
        [--runs 2] [--workers 3] [--timeout 150] [--out results.json]
"""

import argparse
import concurrent.futures
import json
import re
import subprocess
import sys
import time
from pathlib import Path

SKILL_PATTERN = re.compile(r'"skill"\s*:\s*"(?:[\w-]+:)?per"')


def run_once(query: str, cwd: str, timeout: int) -> bool:
    """Run one claude -p query, return True if the per skill was invoked."""
    cmd = [
        "claude", "-p", query,
        "--output-format", "stream-json", "--verbose",
    ]
    env = {k: v for k, v in __import__("os").environ.items() if k != "CLAUDECODE"}
    triggered = False
    try:
        proc = subprocess.Popen(
            cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, cwd=cwd, env=env,
        )
        start = time.time()
        for raw in proc.stdout:
            if time.time() - start > timeout:
                break
            line = raw.decode("utf-8", errors="replace").strip()
            if not line:
                continue
            try:
                obj = json.loads(line)
            except json.JSONDecodeError:
                continue
            if obj.get("type") == "assistant":
                for block in (obj.get("message") or {}).get("content", []) or []:
                    if block.get("type") == "tool_use" and block.get("name") == "Skill":
                        if SKILL_PATTERN.search(json.dumps(block.get("input") or {})):
                            triggered = True
                if triggered:
                    break
            elif obj.get("type") == "result":
                break
        proc.kill()
        proc.wait()
    except Exception:
        return False
    return triggered


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--eval-set", required=True)
    ap.add_argument("--cwd", default="/tmp/trig-manual")
    ap.add_argument("--runs", type=int, default=2)
    ap.add_argument("--workers", type=int, default=3)
    ap.add_argument("--timeout", type=int, default=150)
    ap.add_argument("--out", default="trigger-results.json")
    ap.add_argument("--label", default="")
    args = ap.parse_args()

    queries = json.loads(Path(args.eval_set).read_text(encoding="utf-8"))
    jobs = [(q, r) for q in queries for r in range(args.runs)]
    results = {i: False for i in range(len(jobs))}

    with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as pool:
        futs = {pool.submit(run_once, q["query"], args.cwd, args.timeout): i
                for i, (q, r) in enumerate(jobs)}
        for fut in concurrent.futures.as_completed(futs):
            results[futs[fut]] = fut.result()
            done = sum(1 for f in futs if f.done())
            print(f"[{done}/{len(jobs)}] done", file=sys.stderr)

    per_query = []
    for q in queries:
        rates = [results[i] for i, (qq, r) in enumerate(jobs) if qq is q]
        rate = sum(rates) / len(rates)
        expect = q["should_trigger"]
        ok = (rate >= 0.5) == expect
        per_query.append({
            "query": q["query"], "should_trigger": expect,
            "trigger_rate": rate, "runs": len(rates), "pass": ok,
        })

    summary = {
        "total": len(per_query),
        "passed": sum(1 for r in per_query if r["pass"]),
        "failed": sum(1 for r in per_query if not r["pass"]),
    }
    out = {"label": args.label, "summary": summary, "results": per_query}
    Path(args.out).write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False))
    for r in per_query:
        mark = "OK  " if r["pass"] else "FAIL"
        print(f"{mark} rate={r['trigger_rate']:.0%} expect={'Y' if r['should_trigger'] else 'N'} | {r['query'][:44]}")


if __name__ == "__main__":
    main()
