# Employee Support Routing Pilot

## Challenge
- **Problem:** Employee-selected categories can misroute support tickets, causing team hand-offs, longer resolution times, and repeat contacts.
- **Business objectives:** Reduce average resolution time from **18 hours to below 10 hours**, reduce incorrect routing without increasing unresolved tickets, and improve employee experience in a practical **3-month pilot**.
- **Constraints:** **2 request categories**, **3 pilot team members**, human approval for privileged actions, and access to historical ticket descriptions and final resolving teams.

## Repository Structure
- `main.py` — loads the workbook, normalizes five factors, and ranks request types.
- `RCAHypotheses.py` — calculates normalized scores, factor contributions, and top-two root causes.
- `ericsson_chall_data.xlsx` — request-category data.
- `main1.png`, `main2.png`, `RCAHypotheses.png` — script output screenshots.
- `requirements.txt` — Python dependencies.

## Task 1 — Two Pilot Categories & Data-Driven Selection

The scripts encode privileged action as **Yes = 1, Depends = 0.5, No = 0**, min-max normalize five factors to 0–1, give each factor **20%** weight, and rank the results. The pilot focuses on **Other / unclear (Top 1)** and **VPN access (Top 2)**.

| Rank | Request type | Normalized volume | Incorrect routing | Avg. hours | Repeat contact | Privileged | Total score | Equal-weight score |
|---:|---|---:|---:|---:|---:|---:|---:|---:|
| 1 | Other / unclear | 0.8125 | 1.000 | 0.92 | 1.0000 | 0.5 | 4.2325 | **0.8465** |
| 2 | VPN access | 0.6250 | 0.600 | 0.60 | 0.5455 | 1.0 | 3.3705 | **0.6741** |
| 3 | Finance system access | 0.0000 | 0.675 | 1.00 | 0.6364 | 1.0 | 3.3114 | 0.6623 |
| 4 | Software installation | 0.3750 | 0.500 | 0.52 | 0.3636 | 1.0 | 2.7586 | 0.5517 |
| 5 | Laptop performance | 0.5000 | 0.400 | 0.68 | 0.6818 | 0.0 | 2.2618 | 0.4524 |
| 6 | Travel expense | 0.7500 | 0.250 | 0.52 | 0.2727 | 0.0 | 1.7927 | 0.3585 |
| 7 | Password reset | 1.0000 | 0.000 | 0.00 | 0.0000 | 0.0 | 1.0000 | 0.2000 |
| 8 | Email issue | 0.4375 | 0.100 | 0.20 | 0.1364 | 0.0 | 0.8739 | 0.1748 |

| Request type | Volume share | Routing share | Avg. hours share | Repeat share | Privileged share |
|---|---:|---:|---:|---:|---:|
| Other / unclear | 19.2% | 23.6% | 21.7% | 23.6% | 11.8% |
| VPN access | 18.5% | 17.8% | 17.8% | 16.2% | 29.7% |
| Finance system access | 0.0% | 20.4% | 30.2% | 19.2% | 30.2% |
| Software installation | 13.6% | 18.1% | 18.9% | 13.2% | 36.3% |
| Laptop performance | 22.1% | 17.7% | 30.1% | 30.1% | 0.0% |
| Travel expense | 41.8% | 13.9% | 29.0% | 15.2% | 0.0% |
| Password reset | 100.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| Email issue | 50.1% | 11.4% | 22.9% | 15.6% | 0.0% |

Shares are each normalized factor divided by that request type's total score; they are not observed causal percentages.

![Normalized data and category inputs](main1.png)
![Ranked equal-weight scores and Top 2](main2.png)

## Task 2 — Process to Diagnose Misrouting & Delays

1. **Mine historical tickets:** Match descriptions and employee-selected categories to final resolving teams; measure created-to-closed time, hand-offs, reroutes, and repeat contacts.
2. **Separate approval delays:** Compare privileged with non-privileged work. The original RCA narrative reports **22.7 vs. 13.2 hours** and **31.7% vs. 15.5% misrouting**, pointing to approvals and hand-offs as a delay driver.
3. **Test volume vs. process:** Password reset has **2,200 tickets/week**, **8%** misrouting, and **5 hours** resolution; Finance system access has **600/week** and **30 hours**. Volume alone does not explain delay.
4. **Inspect non-privileged outliers:** Laptop performance takes **22 hours** with **24%** misrouting; unclear descriptions and technical complexity are distinct causes.
5. **Rank drivers for the pilot categories:** Combine normalized incorrect routing and repeat contact as “Routing & Repeat”; report the largest driver first and a secondary driver only when it is at least **20%**.

| Request type | Total score | Privileged | Volume | Routing & repeat | Avg. hours | Primary driver | Secondary driver |
|---|---:|---:|---:|---:|---:|---|---|
| Other / unclear | 4.2325 | 11.8% | 19.2% | **47.3%** | 21.7% | Routing & Repeat (47.3%) | Avg. Hours (21.7%) |
| VPN access | 3.3705 | 29.7% | 18.5% | **34.0%** | 17.8% | Routing & Repeat (34.0%) | Privileged Action (29.7%) |

![Root-cause scoring and contribution tables](RCAHypotheses.png)

**Figure reconciliation:** The workbook gives Other / unclear **28 hours** and **48%** misrouting; earlier README prose/architecture cited **26 hours** and **46%**. The calculated RCA table gives **47.3%** Routing & Repeat and **21.7%** Avg. Hours for Other / unclear, and **34.0%** Routing & Repeat and **29.7%** Privileged Action for VPN access; earlier prose cited **48.2%**, **20.2%**, **34.6%**, and **29.4%**. Likewise, the earlier narrative totals **4.15** and **3.40** differ from code totals **4.2325** and **3.3705**. Use ticket-level timestamps and the reproducible code calculations to confirm pilot baselines.

## Task 3 — Improved End-to-End Handling Approach

```text
Historical tickets → Knowledge Base → AI intake + 3-line summary → Smart AI Router
   → Other / unclear: instant AI fix or human support
   → VPN access: IAM finds approver → one-click email approval → user-approved auto-fix script
```

| Stage | What it does | Why it is needed |
|---|---|---|
| 1. Historical Mining / Knowledge Base | Find repeat issues and validated fixes in past tickets. | Reduce repeat contacts (**28%** Other / unclear; **18%** VPN access). IT staff approve fixes and scripts before use. |
| 2. AI Intake & 3-Line Summary | Ask **1–2** clarifying questions; summarize the issue and suggested fix. | Make vague descriptions actionable; user confirms the summary. |
| 3. Smart AI Router | Route the confirmed summary to the right team or path. | Address source-data misrouting of **48%** and **32%**, respectively. |
| 4. IAM One-Click Email Approval / Instant AI Fix | Offer a ready fix for standard unclear requests; for VPN, identify the authorized approver and email the summary for approval. | Speed up the **28-hour** and **20-hour** workbook baselines without automating privileged approval. |
| 5. Auto-Fix Scripts | After approval, run a tested VPN repair/access script, notify the user, and close the ticket. | Reduce manual work across **1,600 VPN tickets/week**. User must also click **Allow** before a laptop script runs. |

## Task 4 — Automated vs. Human-in-the-Loop Decisions

| Step | AI / system automation | Human control |
|---|---|---|
| Knowledge Base and fixes | Mine recurring issues; prepare suggested fixes. | IT staff review and approve every fix and script. |
| Intake | Ask clarifying questions; prepare a 3-line summary. | Employee verifies and confirms the summary. |
| Routing | Route clear, confirmed requests. | Support agent reviews unclear or low-confidence cases. |
| Privileged VPN access | Check IAM for the correct approver; send a one-click email. | Authorized manager/owner explicitly approves before access is granted. |
| Script execution | Run an approved, tested script and report the result. | Employee clicks **Allow**; failed scripts fall back to a human engineer. |

The source data reports Other / unclear at **1,900/week**, **28%** repeat contact, and **48%** incorrect routing; VPN access at **1,600/week**, **18%** repeat contact, **32%** incorrect routing, and **Privileged = Yes**. Human approval remains mandatory for privileged actions.

## Task 5 — Pilot Success Measures

**Before launch — safety checks**
- Grade **20–30** historical sample questions with IT experts: target **90%+** human-approved accuracy and **100%** human hand-off when confidence is low.
- Dry-run scripts on varied test laptops: target **95%+** success, under **3 minutes**, and **zero** laptop errors.

**Live scorecard — five measures**

| Measure | Baseline | Pilot target |
|---|---|---|
| Repeat contacts / first-time resolution | Other / unclear **28%**; VPN **18%** repeat | Cut repeats by half: under **14%** and **9%**. |
| Created-to-closed resolution time | Overall challenge baseline **18 hours**; workbook categories **28** and **20 hours**. Earlier README scorecard used **26** and **20 hours**. | Overall average **below 10 hours**; original category stretch targets: under **8** hours and under **4** hours (50–70% faster than the cited 26/20-hour baselines). |
| First-try routing accuracy | Other / unclear **48%** and VPN **32%** incorrectly routed in workbook; earlier prose used **46%** for Other / unclear. | At least **85%** correct; incorrect routing below **15%**. |
| AI summary / suggested-fix acceptance | New pilot metric | At least **90%** accepted without edits by users and approvers. |
| Approved auto-fix execution | New pilot metric | At least **95%** clean execution with no manual engineer touch. |

Track ticket-created and ticket-closed timestamps, hand-offs, reopen/repeat status, routing outcomes, human approvals, and script pass/fail. Confirm the baseline before launch; do not improve resolution time by increasing unresolved tickets.

## Task 6 — Major Risks, Assumptions & Contingency Plan

| Risk | Control |
|---|---|
| Script incompatibility across laptop models / OS versions | Test a varied sample; on failure, safely route to an engineer with diagnostics. |
| Script interrupts employee work | Never run silently; require the employee’s **Allow** click or let them schedule it. |
| AI misreads vague tickets | Require user confirmation; send low-confidence cases to a human. |
| Approver unavailable | Configure an IAM backup delegate; after a proposed **2-hour** wait, notify the backup. |

| Assumption | Basis / implication |
|---|---|
| Historical ticket descriptions and final resolving teams are available and usable. | Needed to mine patterns and build a validated Knowledge Base. |
| Five scoring factors have equal **20%** weights. | Neutral starting point; leadership can reprioritize later. |
| `Depends` is scored **0.5 (50%)** between No (**0**) and Yes (**1**). | Midpoint assumption for unclear requests that may need privileged action. |
| A technically capable **3-person** team can tune prompts, IAM rules, and scripts. | Keeps the 3-month pilot practical without assuming a larger team. |

| If a target is missed | Diagnose | Contingency |
|---|---|---|
| Resolution remains slow | Split created-to-closed time into intake, approval wait, and script run. | Add approval reminders / backup approvers; optimize slow scripts or investigate affected laptops. |
| Scripts fail on some laptops | Review infra reports by OS, device health, and network state. | Add a health check; skip incompatible devices and route to Desktop Support with logs. |
| Misrouting or repeats remain high | Review bounced/reopened tickets and summary or Knowledge Base errors. | Add missed examples, improve intake questions, and raise the confidence threshold so uncertain cases reach a human sooner. |

## Conclusion

Focus the 3-month pilot on **Other / unclear** and **VPN access**, the two highest-scoring categories and major sources of routing friction.
Use confirmed summaries, better routing, validated fixes, and timestamp-based measurement to move the overall average from **18 hours to below 10**.
Keep every privileged action behind an authorized human approval, with employee consent before laptop scripts run.
