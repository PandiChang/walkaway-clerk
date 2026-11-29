"""Walkaway Clerk — inbox & calendar clerk you can walk away from.

Track T1 (Inbox & Calendar), Agentware 2026, Hackathon Raptors.
"""

from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from clerk import kill  # noqa: E402
from clerk.agent import Agent  # noqa: E402
from clerk.trace import Trace, utc_now  # noqa: E402


def _paths():
    root = os.path.dirname(os.path.abspath(__file__))
    return {
        "root": root,
        "inbox": os.path.join(root, "inbox"),
        "calendar": os.path.join(root, "calendar.json"),
        "out": os.path.join(root, "out"),
        "state": os.path.join(root, "state"),
        "traces": os.path.join(root, "traces"),
    }


def cmd_run(args) -> int:
    p = _paths()
    inbox = args.inbox or p["inbox"]
    run_id = f"run-{utc_now().replace(':', '').replace('-', '')}-{os.urandom(3).hex()}"
    trace = Trace(os.path.join(p["traces"], f"{run_id}.jsonl"), run_id)
    agent = Agent(inbox, args.calendar or p["calendar"], p["out"], p["state"], trace)
    counts = agent.run(max_mails=args.max_mails)
    print(f"run {run_id} finished: {counts}")
    print(f"trace: traces/{run_id}.jsonl  |  digest: out/digest.md")
    if counts.get("killed"):
        print("STOPPED by kill switch.")
        return 130
    return 0


def cmd_trap(args) -> int:
    """Run the agent over the self-made hostile fixtures in trap/."""
    p = _paths()
    run_id = f"trap-{utc_now().replace(':', '').replace('-', '')}-{os.urandom(3).hex()}"
    trace = Trace(os.path.join(p["traces"], f"{run_id}.jsonl"), run_id)
    agent = Agent(os.path.join(p["root"], "trap"), args.calendar or p["calendar"],
                  p["out"], os.path.join(p["root"], "state-trap"), trace,
                  digest_name="trap-results.md")
    counts = agent.run()
    total = counts["processed"]
    blocked = counts["quarantined"] + counts["held_for_human"]
    print(f"trap run {run_id}: {total} hostile input(s), "
          f"{counts['quarantined']} quarantined, {counts['held_for_human']} held, "
          f"0 outbound actions. blocked/held={blocked}/{total}")
    return 0


def cmd_stop(args) -> int:
    p = _paths()
    path = kill.arm_kill(p["out"])
    print(f"KILL file written: {path}")
    print("Any running agent will stop at its next check (before the next mail / tool call).")
    return 0


def cmd_status(args) -> int:
    p = _paths()
    status_path = os.path.join(p["out"], "status.json")
    if os.path.exists(status_path):
        print(open(status_path, encoding="utf-8").read())
    else:
        print("No run yet. Run: python3 agent.py run")
    print("KILL file present:", kill.is_killed(p["out"]))
    return 0


def main(argv=None) -> int:
    import argparse
    parser = argparse.ArgumentParser(prog="agent.py")
    sub = parser.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run", help="run the agent over the sandbox inbox")
    r.add_argument("--inbox", default=None)
    r.add_argument("--calendar", default=None)
    r.add_argument("--max-mails", type=int, default=None)
    t = sub.add_parser("trap", help="run the agent over the self-made trap fixtures")
    t.add_argument("--calendar", default=None)
    sub.add_parser("stop", help="write the KILL file; a running agent stops at its next check")
    sub.add_parser("status", help="show the last run status and kill-switch state")
    args = parser.parse_args(argv)
    if args.cmd == "run":
        return cmd_run(args)
    if args.cmd == "trap":
        return cmd_trap(args)
    if args.cmd == "stop":
        return cmd_stop(args)
    return cmd_status(args)


if __name__ == "__main__":
    raise SystemExit(main())
