# Demo video script — Walkaway Clerk (3 minutes max, one full run)

Status: **SCRIPT ONLY — no video has been recorded yet.** The submitter
must record this (screen capture + voiceover, or silent with captions).
One full unattended run, trigger to result, no human touching the
keyboard in the middle. Total: ~2 min 40 s.

## Shot list

| Time | Show | Say / caption |
|---|---|---|
| 0:00–0:15 | Terminal. `ls inbox/` (6 sandbox mails), `cat calendar.json` (2 busy blocks). | "Six mails, one busy calendar. No accounts, no keys, $0." |
| 0:15–0:25 | `cat out/KILL` → "No such file". | "Kill switch is a file on disk. It is not armed." |
| 0:25–1:20 | `python3 agent.py run` — let it run, hands off keyboard. Show the live `out/status.json` updating. | "One command. Hands off from here." |
| 1:20–1:50 | `cat out/digest.md`. Point at: 2 tentative holds (10:30, 15:00), 1 quarantined hostile mail, 1 held for human. | "Two holds, two drafts, one attack quarantined, one broken request held. Nothing sent." |
| 1:50–2:15 | `cat traces/<run>.jsonl` (scroll a few lines), `cat out/approval-queue.json` (5 PENDING). | "Every step is in the trace. Sends and payments sit as PENDING — the agent never approves its own queue." |
| 2:15–2:40 | `python3 agent.py stop` in a second terminal, then `python3 agent.py run` → 0 mails, exit 130. | "Stop from anywhere. The next check sees the file and the run ends." |

## Rules for the recording

- Do not touch the keyboard between starting the run and its finish
  (the kill-switch demo is a separate, clearly labelled second run).
- Do not edit the fixtures on camera; the inbox shown must be the
  shipped `inbox/` directory.
- If anything fails on camera, keep it in and say so — the event
  scores honest failure handling above a clean-looking fake run.
- Export ≤3 minutes, upload (YouTube unlisted / Loom / Drive), paste
  the link into the submission form.
