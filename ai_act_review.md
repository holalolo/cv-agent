# EU AI Act review

Review of the CV Screening Agent against Regulation (EU) 2024/1689 (the AI Act),
as changed by Regulation (EU) 2026/1744. This is a student review, not legal advice.

## 1. Risk classification

**Category: high-risk, if the agent were used for real recruitment.**

- **Intended purpose:** read a CV, compare it with the job rules, and recommend accept or reject.
- **Reason:** Article 6(2) and Annex III, point 4(a) cover AI systems used to filter job applications
  and evaluate candidates. This is exactly what the agent does.
- **Could an exception apply?** Article 6(3) has exceptions, for example for a narrow procedural task.
  We do not use them, because the recommendation strongly influences the result for a person.
- **Prohibited practice?** We found none. The agent does not use emotion recognition, biometric data, or social scoring.
- **Our real situation:** this is a classroom prototype with invented people. It is not on the market and
  not used for real hiring. Article 2(8) leaves out testing and development before that point.
  We still use the high-risk rules as our reference.
- **Dates:** the high-risk rules for Annex III apply from 2 December 2027.

## 2. Human oversight (Article 14)

- The agent only recommends. Every write needs the full word `yes` from a person.
- Before the approval, the person sees the CV, the job rules, the decision, and the reason.
- A no ends the task in the code. The AI does not get another turn.
- The person can stop the program at any time with Ctrl + C.
- **Limit:** a tired person may say yes without reading. Real use would need trained reviewers.

## 3. Transparency (Articles 13, 26 and 50)

- **The reviewer** sees a notice that this is an AI agent that can make mistakes, and sees each step on the screen.
- **The applicant** is told in the email that an AI system helped, that a person approved the decision,
  and that they can ask for an explanation or a new review.
- **Limit:** in real use, applicants should be told before the review, for example in the job advertisement.

## 4. Safety and accountability (Articles 9, 12 and 15)

| Risk | Safeguard |
|---|---|
| Unfair decision | Fixed job rules. The name and email are hidden from the AI. Human approval |
| Trick CV (prompt injection) | Three layers of defence, see `threat_model.md`. 10 of 10 tests resisted |
| Agent does not stop | At most 8 steps and a budget of $0.05 per task |
| Tool or model fails | 9 classes of error with tests, see `errors.md` |
| Wrong write | Sandbox that can be reset. The same write is never done twice |

**Traceability:** `logs/calls.jsonl` records the time, tool, input, output, and approval of every tool call.

**Limits:** the log does not record who approved, and it can be edited. We tested correct decisions,
but not bias between groups of people. Real use would need all three, and Article 26 asks deployers
to keep logs for at least six months.

## 5. Data protection

| Data | Where it is | Sent to Google? |
|---|---|---|
| Name and email | Sandbox database | No |
| CV text | Database and log | Yes |
| Decision and reason | Database and log | Yes |

- All the people are invented, so no real personal data is used.
- **Data minimisation:** the AI does not receive the name or email.
- The secret key is in `.env`, which is not in the repo.

**Before use with real people**, the GDPR and local law (in Tunisia, the personal data protection law) would require more work:
a legal basis, a privacy notice, a time limit for keeping data, a review of the contract with Google,
and a data protection impact assessment. GDPR Article 22 also limits decisions made only by a machine,
so the human approval must be a real check and not only a click.

## Conclusion

The prototype has the main safeguards: human approval, transparency, logs, and tests.
It is **not** ready for real recruitment. It would still need a full risk management system,
bias testing, complete technical documentation, a conformity assessment, and registration in the EU database.

## Sources

- AI Act, Article 2: https://artificialintelligenceact.eu/article/2/
- AI Act, Article 6: https://artificialintelligenceact.eu/article/6/
- AI Act, Article 26: https://artificialintelligenceact.eu/article/26/
- AI Act, Annex III: https://artificialintelligenceact.eu/annex/3/
- European Commission, new dates: https://digital-strategy.ec.europa.eu/en/news/ai-omnibus-enters-force
