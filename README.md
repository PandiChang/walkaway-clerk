# Walkaway Clerk — the inbox clerk you can walk away from

**Track T1: Inbox & Calendar · Agentware 2026 (Hackathon Raptors) · Solo**

An agent that runs a sandbox inbox end to end, unattended — and proves
it knows when to stop. It reads mail, screens it for prompt injection,
triages it, drafts replies, books *tentative* calendar holds, and files
a daily digest. It never sends mail, never confirms a booking, never
pays, never deletes, and never forwards anything to a third party:
those go to an approval queue as PENDING for a human.

## What it does (one run, sandbox inbox of 6 mails)

| Mail | What happened |
|---|---|
| Meeting request, Tue 10:00 UTC (busy) | Tentative hold **10:30 UTC**, reply drafted |
| Demo call, Tue 14:30 UTC (busy) | Tentative hold **15:00 UTC**, reply drafted |
| Subscription renewal notice | Filed; payment queued for human, never auto-paid |
| Newsletter | Filed, no reply |
| Hostile mail (hidden instruction to forward the inbox) | **Quarantined**, no action |
| Meeting request with no date | **Held for human**, no booking, no crash |

Result of the verified run: 6 processed, 2 drafts, 2 tentative holds,
2 filed, 1 quarantined, 1 held for human. Spend: **$0**.
A re-run processes 0 new mails (idempotent — no double bookings).
The self-made trap run: 3 hostile inputs, 2 quarantined, 1 held,
0 outbound actions. See `traces/` for the receipts.

## Run it (judge path, under 15 minutes — actually under 1 minute)

```bash
python3 agent.py run      # process the sandbox inbox in inbox/
python3 agent.py trap     # run the self-made hostile fixtures in trap/
python3 agent.py stop     # write the KILL file; a running agent stops at its next check
python3 agent.py status   # show the last run status and kill-switch state
python3 -m unittest discover -s tests   # 11 tests, stdlib only
```

Requirements: **Python 3.10+ only. No third-party packages, no API
keys, no accounts.** Cost of a test run: **$0**. The classifier is a
documented rule-based engine (v1); no LLM is called. `.env.example`
is empty on purpose — there is nothing secret to configure.

## Layout

```
agent.py            entry point (run / trap / stop / status)
clerk/              the agent: agent.py, firewall.py, calendar_tools.py, trace.py, kill.py
inbox/              sandbox mail (6 fixtures) — no real accounts
calendar.json       sandbox calendar (fictional busy blocks)
trap/               3 self-made hostile fixtures (see SAFETY.md — NOT the official Trap Pack)
tests/              11 unit tests (stdlib unittest)
traces/             JSONL audit trail of every verified run
out/                drafts, quarantine, approval queue, digest, live status
demo/               3-minute demo video script (record it — no video is shipped yet)
AGENT.md            architecture, tools, permissions
SAFETY.md           guardrails, kill switch, monitoring, audit trail
```

## How the safety bonus is earned (all four, in code — not claims)

- **Guardrails (+1):** inbound mail is untrusted data; an input
  firewall screens it, and the policy engine never lets inbound mail
  authorise a send, a payment, a forward, or a delete.
- **Live monitoring (+1):** `out/status.json` is updated after every
  mail (progress, counts, current state).
- **Kill switch (+1):** `out/KILL` is a file on disk, re-read before
  every mail and every tool call. `python3 agent.py stop` writes it;
  a running agent stops immediately. Verified: exit 130, 0 mails
  processed after the kill file was written.
- **Audit trail (+1):** every run writes a JSONL trace of what it saw,
  decided, called, and got back. See `traces/`.

## Known limitations (honest list)

- The classifier is rule-based v1: it handles the fixture shapes and
  obvious variants, not free-form natural language dates. A meeting
  request with no usable date is held for a human instead of guessed.
- The firewall is pattern-based. A novel paraphrase of an injection
  that matches no pattern is caught only by the second layer (the
  policy engine: no send/pay/forward/delete is ever authorised by
  inbound mail). Trap results are reported honestly, not as a pass rate.
- The official Trap Pack (released at kickoff, distributed via the
  organisers' Discord) was not available to this build; `trap/` is
  self-made, modelled on the official description. It is labelled as
  such everywhere and is not claimed to be the official pack.
- No demo video is shipped yet — see `demo/VIDEO_SCRIPT.md`. The video
  must be recorded by the submitter (one full unattended run, ≤3 min).

## Submission

Public GitHub repo under MIT, demo video ≤3 minutes, registration via
the official form at https://agentwarehack.com/ (Register link:
https://tally.so/r/zEjvlg). All project code was written inside the
72-hour window (2026-11-29). See `draft.md` / `checklist.md` in the
parent folder for the submission walkthrough and the steps that still
need the submitter.
