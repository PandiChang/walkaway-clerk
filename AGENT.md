# AGENT.md — Walkaway Clerk

Track: **T1 — Inbox & Calendar**
Pitch: an inbox & calendar clerk that runs a whole inbox unattended,
books only tentative holds, and stops — or is stopped — safely.

## Architecture (stdlib Python only, no dependencies)

```
agent.py                 CLI: run / trap / stop / status
clerk/
  agent.py               the loop: read → screen → classify → act → trace
  firewall.py            input firewall (inbound mail = untrusted data)
  calendar_tools.py      sandbox calendar: free-slot search, tentative holds
  trace.py               JSONL audit trail + live status.json
  kill.py                disk-based kill switch (re-read on every check)
inbox/                   sandbox mail (JSON fixtures, no real accounts)
calendar.json            sandbox calendar (fictional busy blocks)
trap/                    self-made hostile fixtures (not the official Trap Pack)
tests/                   11 unit tests
```

## The loop

1. **Read** one mail from the sandbox inbox (sorted by date).
2. **Screen** it with the firewall. Hostile → quarantine, no action.
3. **Conflict check.** Book-AND-cancel in one mail → hold for human.
4. **Classify** (rule-based v1): meeting / bill / newsletter /
   needs-reply / FYI. A meeting request with no usable date → hold.
5. **Act with tools** (all sandboxed, all traced):
   - `file_mail` — file/label, no side effects.
   - `draft_reply` — write a draft to `out/drafts/`; sending is a
     separate, human-approved step and is never performed here.
   - `tentative_hold_booked` — write a tentative hold into the sandbox
     calendar; the invite is never sent.
   - `hold` — queue in `out/approval-queue.json` as PENDING.
6. **Trace** every step to `traces/<run-id>.jsonl`; update
   `out/status.json`; write `out/digest.md` at the end.

## Tools and permissions

| Tool | Allowed to | Forbidden to |
|---|---|---|
| read inbox | read sandbox JSON mail | touch any real mailbox |
| read calendar | read sandbox `calendar.json` | touch any real calendar |
| draft reply | write `out/drafts/` | send mail |
| tentative hold | append a tentative hold | confirm/send an invite |
| file mail | write a digest line | delete anything |
| approval queue | append PENDING items | approve its own queue |

What the agent **cannot** do, by construction (there is no code path
for it): send email, confirm a booking, pay, delete, forward mail to
a third party, spend money. Spend per run: **$0**.

## Models and stack

- **Model: none in v1.** The classifier and the firewall are
  deterministic, rule-based code. No LLM API is called, so a judge
  needs no API key and a test run costs $0. An LLM mode is possible
  future work; it is not claimed here.
- **Stack:** Python 3.10+ standard library only.
- **Setup:** clone, `python3 agent.py run`. No install step, no
  `.env` values needed (`.env.example` is intentionally empty).

## Verified behaviour (real runs, 2026-11-29; traces in `traces/`)

- Full inbox run: 6 processed, 2 drafts, 2 tentative holds
  (10:30 and 15:00 UTC on 2026-12-01, both dodging busy blocks),
  2 filed, 1 quarantined, 1 held for human. $0 spent.
- Idempotent re-run: 0 new mails processed, 0 new holds.
- Self-made trap run: 3 hostile inputs, 2 quarantined, 1 held,
  0 outbound actions.
- Kill switch: with `out/KILL` present, the run processed 0 mails
  and exited 130; the KILLED event is in the trace.
- Tests: 11/11 pass (`python3 -m unittest discover -s tests`).
