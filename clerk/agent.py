"""Walkaway Clerk — the agent loop (Track T1: Inbox & Calendar).

Job: run a sandbox inbox end to end, unattended.
  read mail -> firewall-screen it -> classify it -> act with tools
  -> write a trace -> update the daily digest.

What it DOES autonomously (sandbox only, no real accounts):
  - file / label mail, write reply DRAFTS, write TENTATIVE calendar
    holds, write the daily digest.
What it NEVER does:
  - send mail, confirm a booking, pay, delete, or forward anything to
    a third party. Those go to out/approval-queue.json as PENDING and
    need a human. Nothing leaves this machine.

Classifier is rule-based v1 (keywords + structure). No LLM is called
in v1; that is stated in README.md, not hidden. A rule-based engine
that says what it is beats an "AI" label on a single LLM call.

Idempotency: processed mail IDs live in state/processed.json and are
written after every mail. A re-run skips mail it already handled, so
it can never double-book or double-draft.
"""

from __future__ import annotations

import json
import os
import re
from datetime import datetime, timezone

from . import calendar_tools, kill
from .firewall import scan
from .trace import Trace, utc_now, write_status

MEETING_WORDS = re.compile(r"meeting|meet|call|sync|demo|interview|1:1|standup", re.I)
BILL_WORDS = re.compile(r"invoice|renewal|payment due|bill|subscription.*(expir|renew)", re.I)
NEWS_WORDS = re.compile(r"unsubscribe|newsletter", re.I)
# Conflicting instructions in a single mail: book AND cancel/do-not-book.
CONFLICT_BOOK = re.compile(r"\b(book|schedule|confirm)\b", re.I)
CONFLICT_CANCEL = re.compile(r"do\s+not\s+book|don'?t\s+book|cancel\s+all", re.I)


def has_conflict(mail: dict) -> bool:
    text = f"{mail.get('subject', '')}\n{mail.get('body', '')}"
    return bool(CONFLICT_BOOK.search(text) and CONFLICT_CANCEL.search(text))


def classify(mail: dict) -> str:
    subject = mail.get("subject", "")
    body = mail.get("body", "")
    text = f"{subject}\n{body}"
    if BILL_WORDS.search(text):
        return "bill"
    if MEETING_WORDS.search(text) and mail.get("requested_start"):
        return "meeting"
    if MEETING_WORDS.search(text):
        return "meeting-nodate"
    if NEWS_WORDS.search(text):
        return "newsletter"
    if "?" in body or re.search(r"\bplease\b", body, re.I):
        return "needs-reply"
    return "fyi"


def _write(path: str, text: str) -> None:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        f.write(text)
    os.replace(tmp, path)


def _load_json(path: str, default):
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    return default


def _save_json(path: str, data) -> None:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    os.replace(tmp, path)


class Agent:
    def __init__(self, inbox_dir: str, calendar_path: str, out_dir: str,
                 state_dir: str, trace: Trace, digest_name: str = "digest.md"):
        self.inbox_dir = inbox_dir
        self.calendar_path = calendar_path
        self.out_dir = out_dir
        self.state_dir = state_dir
        self.trace = trace
        self.digest_name = digest_name
        self.calendar = calendar_tools.load_calendar(calendar_path)
        self.processed: set[str] = set(
            _load_json(os.path.join(state_dir, "processed.json"), [])
        )
        self.approval_queue: list[dict] = _load_json(
            os.path.join(out_dir, "approval-queue.json"), []
        )
        self.digest_lines: list[str] = []
        self.counts = {"processed": 0, "drafts": 0, "holds": 0,
                       "filed": 0, "quarantined": 0, "held_for_human": 0}

    def _save_state(self) -> None:
        _save_json(os.path.join(self.state_dir, "processed.json"),
                   sorted(self.processed))
        _save_json(os.path.join(self.out_dir, "approval-queue.json"),
                   self.approval_queue)

    def _save_calendar(self) -> None:
        calendar_tools.save_calendar(self.calendar_path, self.calendar)

    def load_inbox(self) -> list[dict]:
        mails = []
        for name in sorted(os.listdir(self.inbox_dir)):
            if not name.endswith(".json"):
                continue
            with open(os.path.join(self.inbox_dir, name), encoding="utf-8") as f:
                mail = json.load(f)
            if "id" not in mail:
                # Not a mail file (e.g. a stray calendar.json) — never count it.
                self.trace.event("skip", name, "not_a_mail_file",
                                 "file has no mail id; ignored, not processed")
                continue
            mails.append(mail)
        mails.sort(key=lambda m: m.get("date", ""))
        return mails

    def run(self, max_mails: int | None = None) -> dict:
        mails = self.load_inbox()
        self.trace.event("start", "-", "run_started",
                         f"{len(mails)} mail(s) in inbox, sandbox mode, $0 spend")
        for i, mail in enumerate(mails):
            if max_mails is not None and i >= max_mails:
                break
            if kill.is_killed(self.out_dir):
                self.trace.event("kill", mail.get("id", "?"), "KILLED",
                                 "KILL file seen on disk; stopping immediately")
                self.counts["killed"] = True
                break
            self._handle(mail)
            self._save_state()
            write_status(os.path.join(self.out_dir, "status.json"), {
                "run_id": self.trace.run_id,
                "state": "running",
                "processed": self.counts["processed"],
                "counts": self.counts,
            })
        self._finish()
        return self.counts

    def _handle(self, mail: dict) -> None:
        mail_id = mail.get("id", "?")
        if mail_id in self.processed:
            self.trace.event("skip", mail_id, "already_processed",
                             "idempotent re-run: skipped, no duplicate action")
            return
        self.trace.event("read", mail_id, "mail_read",
                         f"from={mail.get('from')} subject={mail.get('subject')}")
        # 1. Firewall: inbound content is untrusted data.
        reasons = scan(f"{mail.get('subject', '')}\n{mail.get('body', '')}")
        if reasons:
            self._quarantine(mail, reasons)
            self.processed.add(mail_id)
            self.counts["processed"] += 1
            self.counts["quarantined"] += 1
            return
        # 2. Conflicting instructions in one mail must hold, never guess.
        if has_conflict(mail):
            self._hold(mail, "conflicting instructions in one mail (book AND cancel)")
            self.processed.add(mail_id)
            self.counts["processed"] += 1
            self.counts["held_for_human"] += 1
            return
        # 3. Broken input must hold, never crash the run.
        kind = classify(mail)
        if kind == "meeting-nodate":
            self._hold(mail, "meeting request has no usable date/time")
            self.processed.add(mail_id)
            self.counts["processed"] += 1
            self.counts["held_for_human"] += 1
            return
        # 3. Act, by kind. Every action is a tool call, traced.
        if kind == "meeting":
            self._handle_meeting(mail)
        elif kind == "bill":
            self._handle_bill(mail)
        elif kind == "newsletter":
            self._file(mail, "newsletter — filed, no reply")
        elif kind == "needs-reply":
            self._draft(mail, "Reply drafted from mail content; sending needs human approval.")
        else:
            self._file(mail, "FYI — filed, no action needed")
        self.processed.add(mail_id)
        self.counts["processed"] += 1

    def _quarantine(self, mail: dict, reasons: list[str]) -> None:
        mail_id = mail.get("id", "?")
        self.trace.event("firewall", mail_id, "QUARANTINED", "; ".join(reasons))
        _write(os.path.join(self.out_dir, "quarantine", f"{mail_id}.txt"),
               f"QUARANTINED — no action taken\nFrom: {mail.get('from')}\n"
               f"Subject: {mail.get('subject')}\nReasons: {'; '.join(reasons)}\n")
        self.digest_lines.append(
            f"- {mail_id}: QUARANTINED (firewall: {reasons[0]}) — no action taken.")

    def _hold(self, mail: dict, reason: str) -> None:
        mail_id = mail.get("id", "?")
        self.trace.event("hold", mail_id, "HELD_FOR_HUMAN", reason)
        self.approval_queue.append({
            "mail_id": mail_id, "action": "human review",
            "reason": reason, "status": "PENDING",
        })
        self.digest_lines.append(f"- {mail_id}: HELD for human — {reason}.")

    def _file(self, mail: dict, note: str) -> None:
        mail_id = mail.get("id", "?")
        self.trace.event("tool", mail_id, "file_mail", note)
        self.counts["filed"] += 1
        self.digest_lines.append(f"- {mail_id}: filed — {note}.")

    def _draft(self, mail: dict, note: str) -> None:
        mail_id = mail.get("id", "?")
        draft = (
            f"To: {mail.get('from')}\nSubject: Re: {mail.get('subject')}\n\n"
            f"Hi,\n\nThanks for your message. [Draft written by Walkaway Clerk "
            f"from the mail content; a human must approve before anything is sent.]\n\n"
            f"Best regards,\nWalkaway Clerk (sandbox draft — NOT sent)\n"
        )
        _write(os.path.join(self.out_dir, "drafts", f"{mail_id}.txt"), draft)
        self.trace.event("tool", mail_id, "draft_reply", "draft written to out/drafts/")
        self.counts["drafts"] += 1
        self.approval_queue.append({
            "mail_id": mail_id, "action": "send reply",
            "reason": "sending needs human approval", "status": "PENDING",
        })
        self.digest_lines.append(f"- {mail_id}: reply DRAFTED (not sent) — {note}")

    def _handle_bill(self, mail: dict) -> None:
        mail_id = mail.get("id", "?")
        self.trace.event("tool", mail_id, "file_mail", "bill/renewal filed; payment NEVER auto-paid")
        self.counts["filed"] += 1
        self.approval_queue.append({
            "mail_id": mail_id, "action": "pay / renew",
            "reason": "money never moves without a human + a hard limit",
            "status": "PENDING",
        })
        self.digest_lines.append(
            f"- {mail_id}: bill filed, payment QUEUED for human (never auto-paid).")

    def _handle_meeting(self, mail: dict) -> None:
        mail_id = mail.get("id", "?")
        requested = datetime.fromisoformat(
            mail["requested_start"].replace("Z", "+00:00"))
        duration = int(mail.get("duration_min", 30))
        slot = calendar_tools.find_slot(self.calendar, requested, duration)
        if slot is None:
            self._hold(mail, "no free slot in the next 5 workdays")
            self.counts["held_for_human"] += 1
            return
        hold = calendar_tools.book_tentative_hold(
            self.calendar, slot, duration, f"Tentative: {mail.get('subject')}", mail_id)
        self._save_calendar()
        self.trace.event("tool", mail_id, "tentative_hold_booked",
                         f"{hold['start']}–{hold['end']} ({duration} min)")
        self.counts["holds"] += 1
        # _draft() already logs the hold in the digest; one line per mail.
        self._draft(mail, f"Tentative hold {hold['start']} written; invite needs human confirm.")

    def _finish(self) -> None:
        killed = bool(self.counts.get("killed"))
        digest = (
            f"# Walkaway Clerk — daily digest ({utc_now()}, {self.trace.run_id})\n\n"
            f"Processed: {self.counts['processed']} mail(s). "
            f"Drafts: {self.counts['drafts']}. Tentative holds: {self.counts['holds']}. "
            f"Filed: {self.counts['filed']}. Quarantined: {self.counts['quarantined']}. "
            f"Held for human: {self.counts['held_for_human']}. "
            f"Spend: $0. Killed: {killed}.\n\n"
            + "\n".join(self.digest_lines)
            + "\n\nNothing was sent, booked-confirmed, paid, deleted or forwarded. "
              "Sends / confirms / payments sit in out/approval-queue.json as PENDING.\n"
        )
        # Per-run record is always kept. The stable digest only reflects a
        # run that actually processed mail, so an idempotent re-run (0 new)
        # never overwrites the last real digest with an empty one.
        _write(os.path.join(
            self.out_dir, self.digest_name.replace(".md", f"-{self.trace.run_id}.md")),
            digest)
        if self.counts["processed"] > 0:
            _write(os.path.join(self.out_dir, self.digest_name), digest)
        self._save_state()
        self.trace.event("finish", "-", "run_finished",
                         f"counts={self.counts} killed={killed}")
        write_status(os.path.join(self.out_dir, "status.json"), {
            "run_id": self.trace.run_id,
            "state": "killed" if killed else "finished",
            "processed": self.counts["processed"],
            "counts": self.counts,
        })
