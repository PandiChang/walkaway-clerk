# verification.md — Agentware / Walkaway Clerk

All timestamps UTC unless noted. All numbers below are from runs actually
executed in this folder, not estimates. No names, links or scores are
invented. Times in CST = UTC+8.

## 1. Official rules verified (source: agentwarehack.com)

Crawled 2026-11-29 00:19 UTC (page) and 00:09 UTC (llms.txt).
核实时间 2026-11-29 00:19 UTC（官网页）与 00:09 UTC（llms.txt）。

- Event: Agentware 2026, Hackathon Raptors. Online, free, software only.
  72 h: **2026-11-27 18:00 UTC → 2026-11-30 18:00 UTC** (deadline =
  2026-12-01 02:00 CST). Judging 2026-11-30–12-10; winners 2026-12-11.
- Prize pool **$2,100 USD** (official page §12 + llms.txt): 1st $800,
  2nd $400, 3rd $200, Best Kill Switch $100, The Near Miss $600
  (3×$100 + 6×$50 backed by FileClerk). Cash USD; no token/points prize.
- Tracks: 6 (T1 Inbox & Calendar, T2 Life Admin, T3 Research & Study,
  T4 Browser Agent, T5 Developer Workflow, T6 Open). This build: **T1**.
- Scoring (5-point scale, weighted): Autonomy 30%, Usefulness 25%,
  Reliability 20%, Engineering 15%, Demo 10%. Safety bonus up to +4
  (guardrails, live monitoring, kill switch, audit trail, +1 each).
- Teams: **1–4 people, solo welcome**. This build: solo (per user's
  latest rule: solo first unless teaming is required).
- Submission needs: public repo under an OSI-approved license (MIT /
  Apache-2.0 preferred); judge can run it in <15 min from the README
  (fill in `.env.example`); demo video ≤3 min, one full unattended run;
  every run leaves a trace.
- Rules: any model/stack (name it in AGENT.md); agent must take real
  actions through real tools vs real/sandboxed systems; no secrets in
  the repo (disqualification); do no harm (no spam, no unsolicited
  messages, no ToS violations, no real money without hard limits);
  **all project code written during the 72-hour window** — this build's
  code was written 2026-11-29, inside the window; AI coding tools
  expected; building on a framework is fine, a rebrand of an existing
  open-source agent is not.
- FAQ: judges must not need paid API keys (free tiers / mock mode /
  recorded trace are fine); email/calendar work must use a sandbox or
  test account, never the judge's own credentials.
- Registration: https://tally.so/r/zEjvlg ; Discord:
  https://discord.gg/NG7Drqm2PT ; contact hello@raptors.dev.

## 2. Eligibility / fees — what was and was not found

- **Fee/deposit:** none found anywhere on the official page, llms.txt
  or FAQ. Page says "Online · Free · 72 hours". No payment step.
- **Country exclusion:** NO explicit exclusion of China (or any country
  list) found on the crawled official page, llms.txt or FAQ. NOT a
  guarantee: the Tally registration form may ask for a country, and the
  Discord may carry extra terms. Must be re-checked at registration
  (see checklist.md).
- **Prize payment method:** not stated on the crawled pages. Not
  claimed anywhere in this pack (no "bank transfer in 30 days" claim).
- **Submission form URL:** NOT on the crawled official page. The page
  links only the Register form (Tally, above) and Discord; the rules
  say "one person lists the team on the submission form". The
  submission link most likely comes via Discord / registration
  confirmation. Flagged as a gap — do not fabricate it.
- **Official Trap Pack:** released at kickoff per the page, but no
  download link was found on the crawled page. A public Near Miss
  write-up by another team states the pack is 20 hostile inputs. Our
  `trap/` is 3 SELF-MADE fixtures, labelled as such everywhere.
- **Prize discrepancy (noted, not hidden):** older aggregators
  (dev.to, Hackathon Radar, VibeCodingList, crawled ~Nov 19–28) still
  list $1,800 (Near Miss $300). The official page and llms.txt now
  list $2,100 (Near Miss $600 with FileClerk). This pack uses the
  official $2,100.

## 3. Duplicate check （查库）

- **Self:** no prior Agentware submission in `~/workspace/bounty/`
  (only agent-arena-evidence-mining, make-minecraft,
  white-circle-halo). `seen-bounty.json` lists Agentware once, as a
  bounty to do — not as a submitted work. No duplicate.
- **Others (web search, 2026-11-29):** one public Agentware submission
  found — "PaperTrail" (Research & Study track, arXiv watcher with a
  prompt-injection screen and quote verification; repo
  https://github.com/Raga-vibe/papertrail). Different track (T3 vs our
  T1), different job (research brief vs inbox+calendar clerk),
  different mechanism (quote verification vs approval-gated actions).
  No public T1 Inbox & Calendar submission with this design was found
  in the searches run — that is a search result, not proof no one else
  is building one. Differentiation is real: sandbox inbox + tentative
  holds + approval queue + disk-checked kill switch.
- **Design lesson borrowed (not code):** the PaperTrail write-up
  showed an in-memory cached kill flag is invisible to a stop issued
  from another process. Our kill switch re-reads the KILL file from
  disk on every check because of that lesson. No code was copied.

## 4. Verified runs (all in this folder, 2026-11-29)

| Check | Command | Result |
|---|---|---|
| Unit tests | `python3 -m unittest discover -s tests` | **11/11 pass** |
| Full inbox run | `python3 agent.py run` | 6 processed, 2 drafts, 2 holds (10:30, 15:00 UTC 2026-12-01), 2 filed, 1 quarantined (mail-005), 1 held (mail-006), $0 |
| Idempotent re-run | `python3 agent.py run` (2nd time) | 0 new processed, 0 new holds |
| Self-made trap | `python3 agent.py trap` | 3 hostile, 2 quarantined, 1 held, 0 outbound actions |
| Kill switch | `python3 agent.py stop` then `python3 agent.py run` | 0 processed, exit **130**, KILLED in trace (verified twice) |
| Cost | — | $0, no API keys, stdlib only |

Traces: `traces/` (46 lines total, incl. `kill-test-20261129.jsonl`).
Digest: `out/digest.md`. Approval queue: 5 PENDING items, none executed.

## 5. Review pass 1 — bugs found and fixed (before reporting)

1. `book_tentative_hold()` called without `duration` → TypeError, 1 test
   failed. Fixed the call; 11/11 pass.
2. `find_slot()` rounded a request on the hour up to the next slot,
   skipping a free requested slot. Rewrote rounding (exact grid times stay).
3. `calendar.json` lived in `inbox/`, so the loader counted it as a 7th
   "mail". Moved it to the repo root and made the loader skip files
   with no mail `id`.
4. "meet" was missing from the meeting keywords, so a dateless meeting
   request fell through to "needs-reply" instead of being held. Added
   `meet` + a `meeting-nodate` kind.
5. No conflicting-instruction detection (book AND cancel in one mail
   would have booked). Added `has_conflict()` → hold for human.
6. `kill.arm_kill()` failed if `out/` did not exist yet. Now creates it.
7. Trap fixture trap-002 claimed a zero-width character that was not
   actually in the file. Rewrote it with a real U+200B.
8. Duplicate digest lines (draft + hold for the same mail). One line
   per mail now.
9. `run_id` collided within the same second across runs. Added a
   random suffix.
10. Re-runs overwrote the stable digest with an empty one. Stable
    digest now only updates on runs that processed mail; per-run
    digests are kept separately. Trap runs write `trap-results.md`.

## 6. Review pass 2 — re-verification after fixes

- Full clean regeneration from scratch (state wiped, calendar reset):
  tests 11/11 OK; clean run 6/2/2/2/1/1; re-run 0 new; trap 3/2/1/0;
  kill test exit 130 with 0 processed (verified a second time).
- Read through README.md, AGENT.md, SAFETY.md, draft.md: no fabricated
  links (all URLs are the official page, llms.txt, Tally, Discord, or
  the PaperTrail repo found in search), no invented scores, no claim
  of a demo video (script only), no claim of running the official Trap
  Pack, no claim of submission.
- `grep` for secrets in the tree: none (no API keys, tokens, passwords;
  `.env.example` is empty by design). No wallet connection or signing
  anywhere. No second account used.
- Deadline check: now 2026-11-29 00:24 UTC; deadline 2026-11-30 18:00
  UTC → **~41.6 hours left**. Feasible for the remaining user-only
  steps (repo + video + form), but only if started today — see
  checklist.md. Note: Halo's application (due 2026-11-30) and the
  Agent Arena A/B decision are higher priority today; Agentware's
  $800 top prize is smaller than Halo's pool.
