#!/usr/bin/env python3
"""Claude Code hook for the Rattle safe-code-change policy.

The hook is fail-closed. It remembers successful inspection in a workspace-local
marker and asks the compiled Rattle policy_gate whether a write is allowed.
"""
import json
import os
import pathlib
import subprocess
import sys

ROOT = pathlib.Path(os.environ.get("CLAUDE_PROJECT_DIR", pathlib.Path.cwd()))
STATE = ROOT / ".claude" / "policy-state" / "inspected"
GATE = pathlib.Path(os.environ.get("RATTLE_POLICY_GATE", ROOT / "bazel-bin/verified/policy_gate"))


def decision(value, reason):
    print(json.dumps({
        "hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": value,
            "permissionDecisionReason": reason,
        }
    }))


def main():
    event = json.load(sys.stdin)
    event_name = event.get("hook_event_name", "")
    tool = event.get("tool_name", "")

    if event_name == "PostToolUse":
        if tool in {"Read", "Glob", "Grep"}:
            STATE.parent.mkdir(parents=True, exist_ok=True)
            STATE.write_text("inspected\n")
        return 0

    if event_name != "PreToolUse" or tool not in {"Write", "Edit", "NotebookEdit"}:
        return 0

    state = "1" if STATE.exists() else "0"
    if not GATE.is_file():
        decision("deny", f"Rattle policy gate not found at {GATE}; refusing closed")
        return 0

    result = subprocess.run([str(GATE), state], capture_output=True, text=True)
    if result.returncode == 0 and result.stdout.strip() == "allow":
        decision("allow", "Rattle proved that the workspace was inspected before writing")
    else:
        decision("deny", "Rattle policy requires a successful inspection before writing")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
