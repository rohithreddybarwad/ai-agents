# Job Application Agent

A daily, scheduled, parallel multi-agent pipeline that takes a job search from scouting to a submitted application.

## Pipeline
```
 Scheduler (daily)
   │
   ├─ 0. Bootstrap: browser visibility check, storage mount probe, tracker reconciliation
   ├─ 1. Scouts (parallel): LinkedIn guest API · Indeed MCP · ATS boards (Workable, Lever, Greenhouse, Ashby)
   │        └─ every returned role gets a recorded disposition: BUILD / DEDUP / KILL (quoted requirement) / SKIP-VOL / OFF-LANE
   ├─ 2. Gates: company-level dedup against the full tracker · liveness on the employer's own board
   │        · eligibility (year bars, required tools, work authorization, pay floor)
   ├─ 3. Writer agent: content.json built from the verified fact file and the job description (no cloned skills lines)
   ├─ 4. Independent reviewer agent: sentence-by-sentence check against the fact file → PASS/FAIL, then a second pass on the rewrite
   ├─ 5. Deterministic render: build_resume.py (DOCX) · LibreOffice (PDF) · build_lite.py (small PDF for upload limits)
   ├─ 6. Submit: Easy Apply / SmartApply / ATS forms, with instrumented network checks; human-only steps are staged, never bypassed
   └─ 7. Ledgers: tracker CSV row · staged queue · QA_Report.md · run summary + a push notification to my phone
```

## Files
| File | Purpose |
|---|---|
| `SETUP_KIT.md` | Portable blueprint: give it to Claude and it interviews you and builds your own version of this agent |
| `ARCHITECTURE.md` | Agent roles, quality gates, and the operating rules learned from real runs |
| `build_resume.py` | Deterministic DOCX builder for the resume and cover letter from `content.json` |
| `build_lite.py` | Compact Helvetica PDF builder (about 7 KB) for upload fields with small size limits |
| `RESUME_FORMAT_TEMPLATE.md` | The resume structure the writer follows |

## Quickstart (tested on Python 3.11)
```bash
pip install -r ../requirements.txt
export RESUME_NAME="Your Name"
export RESUME_CONTACT="City, Province  |  you@example.com  |  555-555-5555  |  linkedin.com/in/you"

python3 build_resume.py examples/content.example.json Demo   # -> Your_Name_Resume_Demo.docx + Your_Name_CL_Demo.docx
python3 build_lite.py  examples/content.example.json Demo    # -> Your_Name_Resume_Demo_Lite.pdf (about 2-8 KB)
soffice --headless --convert-to pdf examples/*.docx          # optional: DOCX to PDF with LibreOffice
```
Outputs are written next to the `content.json` you pass in. Copy `examples/content.example.json` and replace every placeholder with facts from your own verified history.

## Set up the full agent
The builders are only the rendering step. To have Claude build the whole daily pipeline for you (interview, fact file, tracker, scouts, reviewer gate, scheduled runs), upload `SETUP_KIT.md` to Claude and say: "Read this kit and set up my daily job-application agent." It needs Claude with scheduled tasks and file access, plus a browser Claude can drive that is signed in to your job boards.
