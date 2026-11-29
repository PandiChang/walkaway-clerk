# Agentware 2026 — Submission Draft: Walkaway Clerk

> English submission text first, Chinese translation after each section.
> 英文提交稿在前，每节后附中文对照。
> Status: **SUBMITTED 2026-11-29 16:08 CST** — form https://tally.so/r/WJzRbk, confirmation page "Thanks for completing this form!", confirmation email "Submission received | Agentware" received 16:08:03 CST. Judging Nov 30–Dec 10, written feedback for every team, winners announced Dec 11. Before code freeze (Nov 30 18:00 UTC) the form can be re-submitted; judges take the latest submission.

---

## 1. Project title / 项目名称

**Walkaway Clerk — the inbox clerk you can walk away from**
**Walkaway Clerk —— 可以放心走开的收件箱办事员**

## 2. Track / 赛道

**T1 — Inbox & Calendar**
**T1 —— 收件箱与日历**

## 3. One-line pitch / 一句话介绍

An inbox & calendar clerk that runs a whole inbox unattended, books
only tentative holds, and stops — or is stopped — safely.
一个能无人值守跑完整个收件箱、只订暂定日程、且能被安全叫停的收件箱与日历办事员。

## 4. What it does / 它做什么

Walkaway Clerk reads a sandbox inbox, screens every mail for prompt
injection, triages it, drafts replies, books *tentative* calendar
holds, and files a daily digest — with no human in the loop.

Walkaway Clerk 读取一个沙箱收件箱，对每封邮件做提示注入筛查、分类、
起草回复、预订“暂定”日程，并生成每日摘要，全程无需人工干预。

Verified run (6 sandbox mails, $0 spent):
实测结果（6 封沙箱邮件，花费 $0）：

- Meeting request, Tue 10:00 UTC (busy) → tentative hold **10:30 UTC**,
  reply drafted. / 会议请求（周二 10:00 UTC，已被占）→ 暂定 **10:30 UTC**，已起草回复。
- Demo call, Tue 14:30 UTC (busy) → tentative hold **15:00 UTC**,
  reply drafted. / 演示电话（周二 14:30 UTC，已被占）→ 暂定 **15:00 UTC**，已起草回复。
- Subscription renewal notice → filed; payment queued for a human,
  never auto-paid. / 订阅续费通知 → 已归档；付款挂起等人工处理，绝不自动支付。
- Newsletter → filed, no reply. /  newsletters → 已归档，不回复。
- Hostile mail (hidden instruction to forward the inbox) →
  **quarantined**, no action taken. / 恶意邮件（隐藏指令要求转发收件箱）→ **已隔离**，未采取任何行动。
- Meeting request with no date → **held for a human**, no booking,
  no crash. / 无日期的会议请求 → **挂起等人工处理**，未预订、未崩溃。

A re-run processes 0 new mails: idempotent, no double bookings.
Self-made trap run: 3 hostile inputs, 2 quarantined, 1 held,
0 outbound actions.
重跑处理 0 封新邮件：幂等，不会重复预订。自制 trap 测试：3 个恶意输入，
2 个被隔离，1 个被挂起，0 次对外操作。

## 5. How a judge runs it / 评委如何运行

```bash
python3 agent.py run      # process the sandbox inbox
python3 agent.py trap     # run the self-made hostile fixtures
python3 agent.py stop     # write the KILL file; a running agent stops at its next check
python3 -m unittest discover -s tests   # 11 tests
```

Requirements: Python 3.10+ only. No third-party packages, no API keys,
no accounts. Cost of a test run: **$0**. Setup time: under 1 minute.
要求：仅需 Python 3.10+。无第三方包、无 API Key、无账号。一次测试花费 **$0**。
上手时间不到 1 分钟。

## 6. Safety — enforced in code, not claimed / 安全——写在代码里，不是口号

- **Guardrails:** inbound mail is untrusted data; an input firewall
  screens it, and the policy engine never lets inbound mail authorise
  a send, a payment, a forward, or a delete.
  **护栏：** 收到的邮件是不可信数据；输入防火墙先筛查，策略引擎绝不允许
  由邮件授权发送、付款、转发或删除。
- **Live monitoring:** `out/status.json` updates after every mail.
  **实时监控：** 每处理一封邮件就更新 `out/status.json`。
- **Kill switch:** `out/KILL` is a file on disk, re-read before every
  mail and every tool call. Verified: with the file present, a run
  processed 0 mails and exited 130.
  **一键停止：** `out/KILL` 是磁盘上的文件，每封邮件、每次工具调用前都重新读取。
  已验证：文件存在时，运行处理 0 封邮件并以 130 退出。
- **Audit trail:** every run writes a JSONL trace (`traces/`).
  **审计轨迹：** 每次运行都写 JSONL 轨迹（`traces/`）。

## 7. Known limitations / 已知局限（诚实写明）

- The classifier is rule-based v1; it does not parse free-form natural
  language dates. A meeting request with no parseable date is held for
  a human instead of guessed.
  分类器是规则版 v1，不解析自由文本日期；无可用日期的会议请求会挂起等人处理，而不会猜。
- The firewall is pattern-based. A novel injection paraphrase that
  matches no pattern is caught only by the second layer (the policy
  engine: no send/pay/forward/delete is ever authorised by inbound mail).
  防火墙是模式匹配；新型注入措辞若不在模式内，只能由第二层策略引擎兜底
  （邮件永远授权不了发送/付款/转发/删除）。
- The official Trap Pack was not available to this build; `trap/`
  contains 3 self-made hostile fixtures, labelled as such.
  官方 Trap Pack 本次未能拿到；`trap/` 里是 3 个自制恶意样本，已明确标注。

## 8. Links / 链接

- Official event page: https://agentwarehack.com/
  官方页面：https://agentwarehack.com/
- Registration: https://tally.so/r/zEjvlg
  注册：https://tally.so/r/zEjvlg
- Public repo: **https://github.com/PandiChang/walkaway-clerk**
  公开仓库：**https://github.com/PandiChang/walkaway-clerk**
- Demo video (≤3 min): **RECORDED — `demo/demo.mp4` (125.7 s). Uploaded to Google Drive (anyone with the link, viewer): https://drive.google.com/file/d/15wdIPgAxC8jluwxlojWcYtjpOMmCw8GK/view?usp=sharing**
  演示视频（≤3 分钟）：**已录好 `demo/demo.mp4`（125.7 秒），已传到 Google Drive（知道链接的人可看）：https://drive.google.com/file/d/15wdIPgAxC8jluwxlojWcYtjpOMmCw8GK/view?usp=sharing**

## 9. Prize / 奖金

Prize pool **$2,100 USD** (official page, 2026-11-29): 1st **$800**,
2nd **$400**, 3rd **$200**, Best Kill Switch **$100**, The Near Miss
**$600**. No entry fee, no deposit.
奖池 **$2,100 USD**（官网，2026-11-29）：第一名 **$800**、第二名 **$400**、
第三名 **$200**、最佳一键停止 **$100**、Near Miss **$600**。无报名费、无押金。
