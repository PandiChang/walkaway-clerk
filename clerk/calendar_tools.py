"""Walkaway Clerk — sandbox calendar tools.

The calendar is a local JSON file (the sandbox). No real calendar
account is touched, and no credentials are needed. Holds are
tentative: the agent writes them, a human confirms before any invite
is sent anywhere. Booking is atomic (write tmp file, rename) so a
kill mid-write cannot leave a half-written hold.
"""

from __future__ import annotations

import json
import os
from datetime import datetime, time, timedelta, timezone

WORK_START = time(9, 0)
WORK_END = time(17, 0)
SLOT_MINUTES = 30


def _parse(iso: str) -> datetime:
    return datetime.fromisoformat(iso.replace("Z", "+00:00"))


def load_calendar(path: str) -> dict:
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def save_calendar(path: str, calendar: dict) -> None:
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(calendar, f, indent=2, ensure_ascii=False)
    os.replace(tmp, path)


def _overlaps(start: datetime, end: datetime, busy: list[dict]) -> bool:
    for block in busy:
        b_start, b_end = _parse(block["start"]), _parse(block["end"])
        if start < b_end and end > b_start:
            return True
    return False


def find_slot(
    calendar: dict, requested: datetime, duration_min: int = 30, days: int = 5
) -> datetime | None:
    """First free SLOT_MINUTES-grid slot at/after `requested`, work hours only."""
    busy = calendar.get("busy", [])
    for offset in range(days):
        day = requested.date() + timedelta(days=offset)
        day_start = datetime.combine(day, WORK_START, tzinfo=timezone.utc)
        day_end = datetime.combine(day, WORK_END, tzinfo=timezone.utc)
        if offset == 0:
            cursor = max(requested, day_start)
            # Round up to the next 30-minute boundary (exact grid times stay).
            if cursor.minute % SLOT_MINUTES or cursor.second or cursor.microsecond:
                mins = (cursor.minute // SLOT_MINUTES + 1) * SLOT_MINUTES
                cursor = cursor.replace(minute=0, second=0, microsecond=0) + timedelta(
                    minutes=mins
                )
        else:
            cursor = day_start
        while cursor + timedelta(minutes=duration_min) <= day_end:
            end = cursor + timedelta(minutes=duration_min)
            if not _overlaps(cursor, end, busy):
                return cursor
            cursor += timedelta(minutes=SLOT_MINUTES)
    return None


def book_tentative_hold(
    calendar: dict, start: datetime, duration_min: int, title: str, mail_id: str
) -> dict:
    """Append a TENTATIVE hold. Returns the hold record. Never confirms."""
    end = start + timedelta(minutes=duration_min)
    hold = {
        "id": f"hold-{mail_id}",
        "start": start.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "end": end.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "title": title,
        "status": "tentative — needs human confirm before any invite is sent",
        "source_mail": mail_id,
    }
    calendar.setdefault("busy", []).append(
        {"start": hold["start"], "end": hold["end"], "title": title}
    )
    calendar.setdefault("holds", []).append(hold)
    return hold
