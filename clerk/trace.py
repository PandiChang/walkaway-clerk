"""Walkaway Clerk — audit trail and live status.

Every run writes one JSONL trace: one line per observation, decision,
tool call and result. The trace is the receipt — judges score the
trace, not the README. Status is a small JSON file updated after
every mail so a human (or a dashboard) can see what the agent is
doing right now without reading the log.
"""

from __future__ import annotations

import json
import os
from datetime import datetime, timezone


def utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


class Trace:
    def __init__(self, path: str, run_id: str):
        self.path = path
        self.run_id = run_id
        os.makedirs(os.path.dirname(path), exist_ok=True)

    def event(self, step: str, mail_id: str, event: str, detail: str = "") -> None:
        record = {
            "ts": utc_now(),
            "run_id": self.run_id,
            "step": step,
            "mail_id": mail_id,
            "event": event,
            "detail": detail,
        }
        with open(self.path, "a", encoding="utf-8") as f:
            f.write(json.dumps(record, ensure_ascii=False) + "\n")


def write_status(path: str, status: dict) -> None:
    status["updated_at"] = utc_now()
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(status, f, indent=2, ensure_ascii=False)
    os.replace(tmp, path)
