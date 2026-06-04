#!/usr/bin/env bash
# Pretty-print kagent invoke JSON: final answer text, or a clear status if blocked (e.g. HITL).
set -euo pipefail

python3 -c '
import json, sys

d = json.load(sys.stdin)

for a in d.get("artifacts") or []:
    for p in a.get("parts") or []:
        if p.get("kind") == "text" and (p.get("text") or "").strip():
            print(p["text"])
            raise SystemExit(0)

texts = []
for h in d.get("history") or []:
    if h.get("role") != "agent":
        continue
    for p in h.get("parts") or []:
        if p.get("kind") == "text" and (p.get("text") or "").strip():
            texts.append(p["text"])
if texts:
    print(texts[-1])
    raise SystemExit(0)

state = (d.get("status") or {}).get("state", "unknown")
if state == "input-required":
    msg = (d.get("status") or {}).get("message") or {}
    hint = None
    for p in msg.get("parts") or []:
        data = p.get("data") or {}
        tc = (data.get("args") or {}).get("toolConfirmation") or {}
        if tc.get("hint"):
            hint = tc["hint"]
            break
    print("── kagent task paused (input-required) ──")
    print("OutfitRecommender called sub-agents (trend-analyst / inventory-manager).")
    print("kagent is waiting for tool approval (ask_user) — finish in the dashboard,")
    print("or use `python workflow.py` / Docker :8003 for the full pipeline in the demo.")
    if hint:
        print(f"\nHint: {hint}")
    raise SystemExit(0)

if state == "failed":
    err = (d.get("status") or {}).get("message") or {}
    for p in err.get("parts") or []:
        if p.get("kind") == "text":
            print(p.get("text", "Task failed."))
            raise SystemExit(1)
    print("Task failed.")
    raise SystemExit(1)

print(f"No answer text found (status: {state}).")
print("Pipe raw output to: jq .")
'
