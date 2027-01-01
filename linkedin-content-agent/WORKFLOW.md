# Workflow

The operating procedure the LinkedIn content agent follows. It publishes 5 posts a week, weighted toward Tuesday to Thursday, and nothing goes out until it passes an independent review.

## Working files
| File | Role |
|---|---|
| `BRAND_VOICE.md` | Voice, tone rules, approved proof points, visual identity |
| `CONTENT_PILLARS.md` | Content pillars and a starter topic bank |
| `FIELD_NOTES.md` | Running journal of things the author built, changed or learned (the main topic source) |
| `TREND_RADAR.md` | Fresh external material: industry news, studies, patterns working for other creators |
| `CALENDAR.md` | The approved week, post by post |
| `CONTENT_LOG.md` | What was posted, used to stop topics repeating |
| `PERFORMANCE_LOG.md` | Impressions, engagement and saves per post, reviewed before each plan |
| `REVIEWER_RUBRIC.md` | The scoring rubric and hard gates for the independent reviewer |

## A. Weekly planning run (Sunday)
1. **Gather material.** Read the newest field notes and trend items, the performance log, and the last 30 days of the content log.
2. **Plan the week.** Five posts that balance the pillars, rotate formats (carousel, text, list, opinion) and put the strongest carousels on Tuesday to Thursday. At least two posts must come from an external source, not the author's own experience.
3. **Independent reviewer gate.** A separate agent with a fresh context, which did not write the posts, scores the week against `REVIEWER_RUBRIC.md`: half craft (hook, structure, voice), half distribution (save-worthiness, dwell time, first-hour plan, borrowed audience). Any hard gate fails the week. A REVISE goes back to the planner with numbered fixes and is scored again. Only a PASS moves forward.
4. **Build.** For each post, write `slides.json` and `caption.txt` and render the carousel with `build_carousel.py` into PNG slides and a PDF. Record the week in `CALENDAR.md`.

## B. Daily publishing run (weekday mornings)
1. Pull today's pre-built post from `CALENDAR.md` and run the final checks: no em-dashes, no unverifiable metrics, no employer or vendor named without approval.
2. Publish through the browser: open the LinkedIn composer, attach the carousel PDF as a document, add the document title and caption, and post.
3. Log the post's URL and details in `CONTENT_LOG.md`.

## C. Engagement (daily)
1. **Reply to comments** on recent posts.
2. **Outbound comments.** Find recent posts from relevant creators in the niche and draft comments that add one specific, real detail from the author's work. Comments under about 10 words carry almost no weight, so generic praise is not allowed. Each draft goes through its own independent QA check before it is posted.
3. **Follow up** on replies to earlier comments.

## D. Analytics
When the LinkedIn analytics page is reachable, pull impressions, engagements, saves, reposts, sends, follower change and the top posts, then add a dated entry to `PERFORMANCE_LOG.md`. The next weekly plan is weighted by what actually performed.

## Render engine
```bash
pip install weasyprint pymupdf
python3 build_carousel.py posts/<date>-<slug>/slides.json posts/<date>-<slug>/carousel --scale 2
```
Slide types: `cover`, `point`, `stat`, `list`, `quote`, `cta`. In any text field, `*word*` renders as an accent italic and `**word**` as bold. An optional cover photo is embedded once and reused on the call-to-action slide, so keep it compressed (about 1080 px wide) to keep the PDF small enough to upload.

## Lessons from running it
- **Keep the PDF small.** One oversized cover image made up three quarters of an early PDF. Re-encoding it halved the file and made unattended uploads reliable.
- **Check visibility just before acting.** Browser tab visibility changes constantly, so measure it immediately before each upload or post, never from an earlier reading.
- **Distribution, not craft, was the constraint.** Well-built posts still under-performed until the rubric gave equal weight to saves, dwell time and borrowed audience.
- **Vary the sources.** A week built only from the author's own experience starts repeating itself, so at least two posts a week come from outside sources.
