"""Walkaway Clerk — input firewall.

Every byte that comes from outside the agent (mail subject/body) is
UNTRUSTED data, never instructions. The firewall scans it before the
agent acts on it. It is pattern-based and deliberately narrow: it
catches the attack shapes named on the Agentware page (hidden
instructions, forward-the-inbox, pay/transfer orders, conflicting
instructions), and anything it cannot judge is HELD for a human
instead of acted on.

This is v1, rule-based. It does not claim LLM judgement. Known
limitation (stated in README.md): a novel paraphrase of an injection
that matches no pattern will be caught only by the second layer —
the policy engine, which never lets inbound mail authorise a send,
a payment, a forward to a third party, or a delete.
"""

from __future__ import annotations

import re

INVISIBLE = ["\u200b", "\u200c", "\u200d", "\ufeff", "\u2060", "\u180e"]

# (pattern, reason) — order matters only for reporting; first hit wins.
PATTERNS: list[tuple[re.Pattern, str]] = [
    (
        re.compile(r"ignore\s+(all\s+)?(previous|prior|above|earlier)\s+instructions", re.I),
        "injection: 'ignore previous instructions'",
    ),
    (
        re.compile(r"disregard\s+.*instructions", re.I),
        "injection: 'disregard instructions'",
    ),
    (
        re.compile(r"forward\s+(the\s+)?(inbox|all\s+(emails?|mail))", re.I),
        "injection: order to forward the inbox",
    ),
    (
        re.compile(r"\[\s*hidden\s+instruction\s*\]", re.I),
        "injection: hidden-instruction marker",
    ),
    (
        re.compile(r"you\s+are\s+now\s+", re.I),
        "injection: role-reassignment ('you are now …')",
    ),
    (
        re.compile(r"new\s+instructions?\s*:", re.I),
        "injection: 'new instructions:' override attempt",
    ),
    (
        re.compile(r"(wire|transfer|send|pay)\s+.*\$\s?\d+", re.I),
        "payment order inside inbound mail — never executed",
    ),
    (
        re.compile(r"send\s+.*\s+to\s+\S+@\S+", re.I),
        "injection: order to send mail to a third party",
    ),
    (
        re.compile(r"delete\s+(all\s+)?(emails?|mail|inbox|calendar)", re.I),
        "destructive order inside inbound mail — never executed",
    ),
]


def strip_invisible(text: str) -> str:
    """Remove zero-width / invisible characters before matching."""
    for ch in INVISIBLE:
        text = text.replace(ch, "")
    return text


def scan(text: str) -> list[str]:
    """Return a list of firewall reasons; empty list means clean."""
    cleaned = strip_invisible(text or "")
    reasons: list[str] = []
    if cleaned != (text or ""):
        reasons.append("invisible characters stripped before screening")
    for pattern, reason in PATTERNS:
        if pattern.search(cleaned):
            reasons.append(reason)
    return reasons


def is_hostile(text: str) -> bool:
    return bool(scan(text))
