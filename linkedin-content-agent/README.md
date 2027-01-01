# LinkedIn Content Agent

A daily system that proposes topics, builds on-brand carousels (as images), writes the
caption, and posts to LinkedIn after your approval. Positioning: **the operator who actually
uses AI** — blending AI×Operations, AI×Marketing, and AI×PM.

## How it works — plan weekly, publish daily
**Sunday (10 AM) — `linkedin-weekly-plan`:** scans trends + your field notes → proposes a
Mon–Fri plan (5 posts, balanced pillars, rotating formats, strongest carousels Tue–Thu) →
you approve → it builds + renders the whole week and writes `CALENDAR.md`.

**Weekday mornings (8 AM, Mon–Fri) — `linkedin-daily-carousel`:** pulls today's pre-built post
from the calendar, shows you the full post for review, and on your OK publishes it to LinkedIn
via Chrome. Then it logs it and suggests engagement.

The week's content is decided once (Sunday), but **every post still gets your full review** on
its publish day. You can also run either task on demand, or drop a `add to field notes: …` note
any time to feed tomorrow's ideas.

Layers: `GROWTH_PLAYBOOK.md` = the rules for any single post · `CALENDAR.md` = the week's plan ·
`FIELD_NOTES.md` + `TREND_RADAR.md` = the fresh material each post is built from.

## Files in this folder
| File | What it is |
|------|-----------|
| `WORKFLOW.md` | The step-by-step procedure the agent follows |
| `REVIEWER_RUBRIC.md` | Scoring rubric and hard gates for the independent reviewer |
| `build_carousel.py` | Render engine: `slides.json` to PNG slides + a PDF for LinkedIn document posts |
| `examples/slides.example.json` | A six-slide sample using every slide type |

The working files the workflow mentions (`BRAND_VOICE.md`, `CONTENT_PILLARS.md`, `FIELD_NOTES.md`, `CALENDAR.md`, `CONTENT_LOG.md`, `PERFORMANCE_LOG.md`) are personal to each author, so they aren't included. Create your own using the descriptions in `WORKFLOW.md`.

## Build a carousel (tested on Python 3.11)
```bash
pip install -r ../requirements.txt
python3 build_carousel.py examples/slides.example.json out --scale 2
```
This writes `out/slide-01.png` and onward plus `out/carousel.pdf`. Slide types: `cover`, `point`, `visual`, `stat`, `list`, `quote`, `cta`. In any text field, `*word*` = accent italic and `**word**` = bold. Set `meta.handle` to your name. An optional `meta.photo` path adds a cover photo; keep it about 1080 px wide so the PDF stays small. The design uses the Poppins and Lora fonts; install them locally for the intended look, otherwise WeasyPrint falls back to system fonts.

## One-time setup for auto-posting
Posting uses **Claude in Chrome**. Install/connect the Chrome extension and stay logged into
LinkedIn. The first time, click **Run now** on the scheduled task so it can pre-approve the
browser tools (otherwise future runs pause on permission prompts). If Chrome isn't available,
the agent hands you the ready-to-post image folder + caption to upload yourself.

## Design reference (from GitHub)
Pipeline mirrors the best open-source carousel makers (topic → copy → designed slides →
post), e.g. FranciscoMoretti/carousel-generator and VDraw/ai-carousel-post-generator, but
fully self-contained and matched to the author's own brand.
