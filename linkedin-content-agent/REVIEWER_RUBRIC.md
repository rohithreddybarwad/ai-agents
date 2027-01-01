# Reviewer Rubric — the independent gate before the author sees the week

Purpose: an INDEPENDENT agent (fresh context, did NOT write
the posts) scores the planned/built week against the metrics that actually drive LinkedIn reach in
2026. **Only a PASS reaches the author.** A REVISE goes back to the planner with named fixes and is
re-scored. This is the same pattern as the outbound-comment QA gate, applied to the weekly plan.

## Why this exists (read first — it sets the scoring bias)

Early analytics showed well-built posts earning low reach, few saves and almost no reposts or sends.

Conclusion: **post craft is NOT the binding constraint. Distribution is.** A reviewer that only
grades hooks and slides will pass everything and change nothing. So this rubric is deliberately
split 50/50 between craft and distribution, and **craft cannot carry a post** (see thresholds).

## The metrics that matter in 2026 (researched 2026-07-26, sources at bottom)

| Signal | Weight / behavior | Implication for scoring |
|--------|-------------------|-------------------------|
| **Saves** | ~5x a like, ~2x a comment. Strongest distribution signal. | Every post needs a save-able artifact. Non-negotiable. |
| **Sends / shares** | Now grouped with saves as the top signal. | Ask: would someone DM this to a colleague? |
| **Dwell time** | Primary passive signal; LinkedIn's own engineering ranks on it. Documents get 2-3x the dwell of text/image. | 8-10 slides, one idea per slide, a reason to swipe. |
| **First 60-90 min** | Decides ~70% of total reach. | A post with no plan for that window is throwing away most of its reach. |
| **Comments** | Weighted ~2x a like; conversation > reaction. Comments under 10 words carry ~zero weight. | The closing question must be specifically answerable. |
| **360Brew ranking** | One 150B-param model; rewards niche authority + expertise over virality. | Consistency in-lane beats hot takes. Reward topical focus. |
| **Reach trend** | Down ~50% YoY overall; save/send/dwell content outperforms old benchmarks. | Don't judge success on raw impressions alone. |
| **Borrowed audience** | For 0-1K accounts, commenting on large creators is the dominant growth mechanic. 76% of accounts that grew 5K->25K in Q1 2026 used strategic commenting as the primary tactic. | Score whether the week has a real Tier 1 borrowing plan, not just posts. |

## SCORECARD (100 points)

### A. CONTENT CRAFT — 50 pts
| # | Criterion | Pts | What full marks looks like |
|---|-----------|-----|----------------------------|
| A1 | **Hook strength** | 12 | First 2 lines under ~210 chars, creates tension. Story hook (~4x) > number/list (~2.5x) > bold/contrarian (~2x). Score the TYPE, not just the wording. |
| A2 | **Save-able artifact** | 14 | A reusable framework, checklist, prompt set, or decision rule the reader can apply tomorrow. Vague inspiration scores 0. |
| A3 | **Dwell engineering** | 10 | 8-10 slides, ONE idea per slide, each slide gives a reason to swipe, no paragraphs. |
| A4 | **Specificity & proof** | 8 | Named tools, real numbers, concrete steps. Verifiable. No hand-waving. |
| A5 | **Voice & anti-slop** | 6 | On brand-voice, operator not guru, no AI tells (run `stop-slop` thinking), no hype words. |

### B. DISTRIBUTION — 50 pts
| # | Criterion | Pts | What full marks looks like |
|---|-----------|-----|----------------------------|
| B1 | **Audience breadth** | 10 | Framed for the broad AI-for-managers/operators audience. Any company relates. (The Fable 5 post was a good document that got 0 engagement because it was aimed at the NHP niche — that failure mode is what this scores.) |
| B2 | **Comment-earning question** | 10 | One specific question a reader can answer from their own experience in >10 words. "Thoughts?" scores 0. |
| B3 | **First-90-minute plan** | 10 | A concrete plan exists: post time in the Tue-Thu 7-9am PT window, and a commitment to reply to every comment within the hour. |
| B4 | **Borrowed audience** | 12 | The week pairs posts with outbound comments on larger in-niche creators, and is on pace for >=2-3 Tier 1 touches. This is the single biggest lever for small accounts. |
| B5 | **Compounding** | 8 | The idea can be repurposed into 2-3 later touches, or extends a named recurring framework (repetition builds authority). |

## HARD GATES (any one = automatic FAIL, no matter the score)
1. An invented, unverifiable, or unsourced metric.
2. An em-dash in the caption (standing rule).
3. Employer / vendor / supplier named without approval.
4. Overstating the author's role (e.g. implying ownership of an employer's business).
5. A personal website in a carousel footer, or `meta.site` not empty.
6. No save-able artifact anywhere in the post.
7. Hyper-niche industry jargon on a main-feed post.
8. Topic duplicates a CONTENT_LOG post within the last 30 days.
9. Any business figure the owner has marked off-limits, in any form.
10. **More than 2 personal-experience posts in the week**, or a week with no externally-sourced topic.
    The author's own proof is a finite well; mining it daily produces near-duplicates. At least 3 of 5 posts must come from archetypes
    that need no anecdote (educational, curated, opinion, news, prediction).
11. **The human-gate motif** ("keep a human gate" / "AI drafts, you approve") appearing in more than 1 post
    in the week, or as the closing CTA two weeks running. It is a good principle that became a verbal tic.

## THRESHOLDS

**Post-level PASS requires ALL of:**
- Total >= **75 / 100**
- Distribution half >= **30 / 50** (this is what stops craft from carrying a weak-reach post)
- **Zero** hard-gate failures

**Week-level PASS requires ALL of:**
- All 5 posts individually PASS
- Pillar balance ~2 Ops / 2 Marketing / 1 PM
- **5 distinct archetypes** (no personal-anecdote monoculture)
- **>= 2 save-bait posts placed Tue-Thu**
- **>= 1 personal-story hook** in the week (the 4x lever)
- A stated Tier 1 / borrowed-audience plan for the week

**Verdicts:** `PASS` (goes to the author) · `REVISE` (back to planner with numbered fixes, then re-score)
· `FAIL` (hard gate; rebuild that post).

## REQUIRED OUTPUT FORMAT
The reviewer returns, in this order:
1. **Verdict** per post (score /100, craft /50, distribution /50, gates passed y/n) + week verdict.
2. **Numbered fixes** for anything scoring REVISE — specific and actionable, not "make it stronger."
3. **Positioning read** — is this week consistent with "the operator who actually uses AI, and can prove it on a real P&L," and is it building one recognizable lane?
4. **What is limiting us** — the current binding constraint, with the evidence behind that call.
5. **What to change next** — the highest-leverage improvement for the NEXT cycle.

## Sourcing check (added 2026-07-26)
A week built only from the author's own experience will repeat itself. The reviewer must confirm the planner
actually looked outward: **at least 2 of the 5 posts must trace to something external** — industry news,
a fresh statistic, a regulatory change, a published study, or an observed pattern in what is currently
working for other creators in the niche. If every post traces back to "something the author did," flag the
week even if each individual post scores well.

## Skills the reviewer should use
- `stop-slop` — catch AI writing tells in captions and slide copy
- `marketing-psychology` — pressure-test hooks against real persuasion principles
- `linkedin-profile-auditor-v2` — profile-level context (SSI, headline, Featured) when judging positioning
- `llm-council` — only for genuine close calls (a 73-77 borderline, or a disputed hard gate)
- Web search — re-verify any stat a post cites, and refresh these benchmarks quarterly

## Sources (2026-07-26 research)
- Hootsuite, "How the LinkedIn algorithm works in 2026": https://blog.hootsuite.com/linkedin-algorithm/
- meet-lea, "LinkedIn Algorithm Explained 2026: Dwell Time, Comments": https://meet-lea.com/en/blog/linkedin-algorithm-explained
- dataslayer.ai, "LinkedIn Algorithm 2026: What Works Now (Documents, Newsletters, Video)": https://www.dataslayer.ai/blog/linkedin-algorithm-february-2026-whats-working-now
- growleads.io, "First 60 Minutes Decide Reach": https://growleads.io/blog/linkedin-algorithm-2026-text-vs-video-reach/
- techconcepts.org, "The LinkedIn Commenting Strategy": https://techconcepts.org/blog/linkedin-commenting-strategy
- cleverly.co, growth-phase / commenting mechanics: https://www.cleverly.co/blog/how-to-get-100k-followers-on-linkedin

*Refresh this file quarterly — algorithm weightings move.*
