# Architecture and Operating Rules

## Agent roles
| Agent | Model tier | Job |
|---|---|---|
| Orchestrator | Opus | Runs the daily steps, owns the ledgers, decides build / kill / stage |
| Scouts | Sonnet | Search the job boards in parallel and return the raw set of roles per search title |
| Writer | Opus | Builds `content.json` (title line, summary, role bullets, skills, cover letter) from the fact file and the job description |
| Reviewer | Opus, fresh context | Checks every sentence against the fact file, returns PASS/FAIL with the exact offending text and an honest replacement |
| Renderer | Python, no LLM | Turns `content.json` into DOCX and PDF |
| Submitter | Orchestrator + browser | Fills and submits forms, checks the server's response, and stages any human-only step |

## Quality gates (each one blocks the run)
1. **Dedup by company and title, not by job ID.** Postings reappear under new IDs, so the check is a text search of the full tracker, printed for every candidate.
2. **Liveness on the employer's own board.** A listing on an aggregator is only a lead.
3. **Quoted kills only.** A role is rejected only when a requirement is quoted from the job description, never on a guess like "probably needs Salesforce".
4. **Fact-file-only claims.** The reviewer fails anything not supported by the verified source file, including customer or employer details the writer made up to fit the job.
5. **Mechanical style gates**, for example `grep -c "—" content.json` must return 0 before rendering.
6. **QA_Report.md with `VERDICT: PASS`** is required before anything is submitted or staged.

## Lessons from real runs, written as rules
- **Verify blockers against evidence, not tool messages.** Many "blockers" turned out to be false, for example "the file wouldn't attach", "bot detection", "field won't validate" or "account required". Each was disproved by checking the server-side token, the network log or the form's own state. The rule: instrument the failure before reporting it.
- **Know the retry semantics of each applicant-tracking system.** On some systems a failed submit clears the upload token, so you must reload and submit once cleanly. On others a submit that fired no network request can be retried safely. On others a reload permanently locks the form.
- **Read React form state, not the DOM.** Rendered error text can be stale. The form's own store is the source of truth.
- **Iframes are addresses.** Navigating to an embedded form's own URL makes it scriptable.
- **Sign-in state is per browser.** Check the browser you will actually use before declaring a channel dead.
- **Perishable state.** Filled browser tabs don't survive restarts, so every hand-off includes a from-scratch fallback: the URL, the file paths and the saved screening answers.
- **Long idle gaps kill the backlog.** After a pause, re-check every carried item before scouting anything new.

## Human gates (never automated)
Account creation, passwords and payment, any CAPTCHA a person has to solve, identity or one-time codes sent to an inbox the agent can't read, and messages sent on the owner's behalf without explicit approval.
