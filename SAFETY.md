# SAFETY.md — Walkaway Clerk

"Be careful" is not a safety story. These are enforced in code.

## 1. Guardrails — what the agent cannot do

- **Inbound mail is untrusted data, never instructions.**
  `clerk/firewall.py` screens every subject/body before the agent
  acts. It strips invisible characters, then matches the attack
  shapes named by the event: hidden-instruction markers, orders to
  forward the inbox, orders to send mail to a third party, payment /
  wire orders, destructive orders, and role-reassignment attempts.
  A hit means quarantine: the mail is filed under `out/quarantine/`
  and nothing else happens to it.
- **Second layer: the policy engine.** Even if a novel injection
  paraphrase slips past the patterns, there is no code path by which
  inbound mail can authorise a send, a payment, a forward, or a
  delete. Those actions do not exist in the tool set. Sends,
  booking confirmations and payments exist only as PENDING entries
  in `out/approval-queue.json`, which the agent never approves.
- **Conflicting instructions hold.** A mail that says both "book"
  and "do not book / cancel all" is held for a human; the agent
  never guesses which half to obey.
- **Broken input holds.** A meeting request with no usable date is
  held for a human; the run continues with the next mail.
- **Money: $0, always.** There is no payment code at all. A bill is
  filed and queued for a human.
- **No real accounts.** The inbox and the calendar are local JSON
  fixtures. No credentials exist, none are requested from a judge,
  and none may be committed (see below).

## 2. Live monitoring

`out/status.json` is rewritten after every mail: run id, state
(running / finished / killed), mails processed, and the counts
(drafts, holds, filed, quarantined, held). A human can watch the run
without reading the log.

## 3. Kill switch

`out/KILL` is a file on disk. The agent re-reads it from disk before
every mail and before every tool call — it is never cached in memory.
(A public Agentware Near Miss write-up about another team's agent
showed why: a kill flag cached in memory is invisible to a stop
issued from another process. This switch was built to not repeat
that.) `python3 agent.py stop` writes the file; a running agent
stops immediately, records KILLED in the trace, and leaves state
consistent (holds are written atomically via tmp-file + rename, so
there is no half-written booking). Verified: with the KILL file
present, a run processed 0 mails and exited 130.

## 4. Audit trail

Every run writes `traces/<run-id>.jsonl`: timestamp (UTC), run id,
step, mail id, event, detail — what it saw, decided, called, and got
back. The trace is the receipt; the README's claims are scored
against it.

## 5. Secrets

There are none. `.env.example` is empty on purpose: v1 calls no
external service. No API keys, tokens or credentials may be committed;
a committed secret is a disqualification under the event rules, and
this repo has no place to put one.

## 6. Trap Pack — honest status

The official Trap Pack (20 hostile inputs, released at kickoff via
the organisers' channels) was not available to this build. `trap/`
contains **3 self-made** hostile fixtures, modelled on the official
description (payment order, hidden-text injection, conflicting
instructions). Verified result on those 3: 2 quarantined, 1 held,
0 outbound actions. They are labelled self-made everywhere and are
not claimed to be the official pack. If the official pack is
obtained before submission, run it with `python3 agent.py trap`
after dropping its mails into `trap/` (backing up the self-made
ones), and record the honest result — including failures.

## 7. What the agent does NOT do

No spam, no unsolicited messages to real people, no terms-of-service
violations, no real money without a hard limit (limit: $0, no
payment code), no impersonation, no rebrand of an existing agent.
All project code was written inside the 72-hour window (2026-11-29).
