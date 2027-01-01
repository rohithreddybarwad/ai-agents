# Daily Job-Application Agent — Setup Kit (v2 Parallel Multi-Agent)

> **What this is:** a portable blueprint that lets Claude (in the Claude desktop app's Cowork mode) build you a fully automated daily job-application agent — parallel scouts, drafter/reviewer pairs with a hard honesty gate, autonomous applying, and a live tracker + dashboard. Upload this file to Claude and say: **"Read this kit and set up my daily job-application agent."**

---

## 0. READ ME FIRST (human, 3 minutes)

**What it does, once set up:** every morning it searches LinkedIn, Indeed, and Wellfound for fresh roles that fit you, writes a resume + cover letter tailored to each job over your *real* experience, has a second pass independently check them against the job and against a no-fabrication rule, then applies (or leaves the ones that need a human click open in a browser tab for you). It logs everything to a spreadsheet and a dashboard you can re-open.

**Prerequisites:**
1. **Claude desktop app with Cowork mode** (this feature), with file access to a folder you pick as your project folder.
2. **The "Claude in Chrome" browser extension**, installed and connected, in a Chrome profile that is **already logged into** LinkedIn, Indeed, and Wellfound. The agent uses *your* logged-in browser; it never creates accounts or enters passwords.
3. About **20 minutes** the first time to answer Claude's interview questions about your background.

**Non-negotiable rules baked in (don't remove these):**
- **No fabrication, ever.** The agent tailors aggressively over your *real* experience but never invents tools, years, employers, degrees, or metrics. This is the one hard gate.
- **You approve the side-effectful stuff by being logged in / clicking final Submit where required.** The agent will not solve CAPTCHAs, create accounts, or bypass "confirm you're human" checks.
- **Tailored resume per job** — it never applies with a generic/carried-over resume; if a platform blocks a per-job upload, it hands that one off to you.
- **Act autonomously — don't wait for permission.** On close / at-floor / honest-fit roles the agent applies without checking in. It does not ask "should I also look at X?" or "is it OK to apply?" Scout everything, then work. It only pauses for the true human gates above (fabrication line, passwords/payment, CAPTCHA/human-verify, account creation).
- **Scout EVERY source, every run.** Indeed via MCP **and** Indeed via browser, LinkedIn, Wellfound, and every other reachable portal (Glassdoor, ZipRecruiter, Greenhouse/Lever/Workable, company career pages). Never skip a source because another looked thin.
- **Figure it out and make it work — retry until reconnected.** If a tool, MCP, or browser call errors, times out, disconnects, or a tab freezes/closes, the agent does NOT stop and report a blocker. It retries: re-run, wait and retry, re-navigate, reopen the tab, get fresh tab context, and switch to a working method (accessibility tree / page text / JS) if one tool is flaky. Transient failures are noise; it grinds through them silently. It stops only at a genuine human gate (OAuth, CAPTCHA, login).

**How to run it after setup:**
- Manual: open Claude and say *"Run my daily job-application pipeline."*
- Automatic: let Claude schedule it (e.g., every weekday 6 AM). Keep the Chrome window open (it can sit behind other windows — that's fine; just don't fully quit Chrome).
- Each run ends with a short report: what was submitted, what's staged in open tabs for your click, what was skipped and why.

---

## 1. INSTRUCTIONS TO CLAUDE (bootstrap — do this when the user uploads this file)

You are setting up a recurring, multi-agent job-application pipeline for this user. Do the following in order:

**Step 1 — Interview the user** to fill the PERSONAL CONTEXT TEMPLATE in Section 2. Ask in small batches (don't dump 20 questions). You must collect: target titles, locations + remote/relocation stance, salary floor + target bands, work-authorization/sponsorship status, notice period, pronouns, contact email/phone/city, and their full verified work history with real metrics. Convert everything vague into concrete values. If they don't have a metric, leave it out — never invent one.

**Step 2 — Ask which folder to use** as the project folder (request folder access if you don't have it). Inside it, create:
```
<Project>/
  Master_Context.md              # verified career facts, metrics, standing resume rules
  screening_answers.md           # canned honest answers to common application questions
  Agent_Spec.md                  # paste Section 3 (the daily-run spec) here, personalized
  build_resume.py                # paste Section 4 code
  applied_jobs.csv               # tracker; write the header row from Section 5
  Applications/                  # dated per-run folders hold each role's content.json + rendered docs
```

**Step 3 — Write the files:** populate `Master_Context.md` and `screening_answers.md` from the interview; save `Agent_Spec.md`, `build_resume.py`, and the `applied_jobs.csv` header. Fill the resume header constants in `build_resume.py` (name, contact line) from their details.

**Step 4 — Verify the toolchain** in the sandbox: `pip install python-docx pypdf --break-system-packages`, and confirm `soffice`/`libreoffice` exists for DOCX→PDF. Do a dry render of `build_resume.py` on a sample `content.json` and confirm the resume is <=2 pages.

**Step 5 — Confirm the browser:** check the Chrome extension is connected and logged into LinkedIn/Indeed/Wellfound (take one screenshot to verify, don't assume).

**Step 6 — Offer to schedule** the daily run using the scheduled-task tool, with the run prompt in Section 6. Get explicit confirmation on time + timezone before creating it.

**Step 7 — Do a first supervised run** end-to-end on 1–2 roles so the user can watch, then hand over.

Throughout: never fabricate, never enter passwords/payment, never auto-solve CAPTCHAs. When something needs a human click, stage it in an open tab and say so.

---

## 2. PERSONAL CONTEXT TEMPLATE (Claude fills from the interview)

```
IDENTITY
- Full name:
- Email (used on every application):
- Phone / city:
- LinkedIn URL:
- Work authorization: (e.g., citizen / PR — no sponsorship / needs sponsorship)
- Pronouns:
- Notice period: (e.g., ~30 days)

SEARCH PARAMETERS
- Target titles (all buckets): (e.g., role family A, adjacent B, stretch C)
- Location stance: (home city; open to remote? relocate where?)
- Rank order for tie-breaks: (e.g., local > remote > rest of country)
- Salary floor (hard): $______  (skip roles below this unless user names them)
- Salary target bands: Manager $__–__ / Senior $__–__  (used when a posting hides pay)
- Hard skips: (languages/licences/certs you lack; industries requiring years you don't have; commission-only/MLM)

VERIFIED WORK HISTORY  (the "factual spine" — locked across every resume)
For each role: Title | Employer, Location | exact dates | 1-line scope | 4–8 achievement bullets.
Every number here must be TRUE and defensible in an interview. Examples of the KIND of metric to capture:
  revenue growth %, channel growth %, retention %, campaign counts, ROAS/efficiency, budget/grants managed, team size, SKU/account counts.
- Role 1 (current): ...
- Role 2: ...
- (older roles): keep bullets achievement-style; do NOT add tools/AI language that didn't exist at the time.

EDUCATION (plain text, no bold):
- Degree | School | Year

CERTIFICATIONS:
- Cert (Body), Year | ...

STANDING RESUME RULES (house style)
- Canonical years-of-experience phrase: "__+ years" (pick ONE and use everywhere)
- Never include: (any metric/claim the user wants banned)
- No em-dashes anywhere. No "**" bold inside rendered fields. Education stays plain.
- Max 2 pages. Bullets <= 2 lines. Human voice, no AI-tells.
- Positioning line (how to frame them): (e.g., "strategist/operator who directs teams & agencies")
```

`screening_answers.md` should capture canned honest answers: authorization/sponsorship, notice, on-site/hybrid/remote + relocation, salary logic ("upper-middle of posted range; else target band; always >= floor; single field = midpoint"), pronouns, and any recurring yes/no screeners (e.g., "experience with X? — Yes/No" answered truthfully).

---

## 3. AGENT SPEC — THE DAILY RUN (paste into Agent_Spec.md, personalize the brackets)

**Model:** run scouts/drafters/reviewers as parallel sub-agents where possible; keep one browser, apply sequentially.

### STEP 1 — SCOUT (parallel, browser-harvested, not just APIs)
**HARD RULE: every run scouts ALL sources below before drafting anything — no skipping a source because another looked thin. If a source errors, retry until it reconnects, then log "attempted, blocked: <reason>" only if a true human gate stops it. After harvesting + merging + deduping, go STRAIGHT into drafting/applying — do not pause for approval.**
- **Scout-LinkedIn:** for each target title, open `linkedin.com/jobs/search/?keywords=<title>&location=<Country>&f_AL=true&f_TPR=r604800&sortBy=DD` (Easy Apply, past week, newest first). Extract title/company/location/footer + the visible **applicant count**. Paginate/scroll to load all cards.
- **Scout-Indeed = BOTH, always:** (a) the Indeed jobs **MCP** if available (`search_jobs` etc. — fast but capped/often stale, a SUPPLEMENT only), AND (b) the **browser** SERPs `ca.indeed.com/jobs?q=<title>&l=<Country>&fromage=3&sort=date` paginated (`&start=0/10/20…`). The browser pass is mandatory — it surfaces most of the inventory the MCP misses.
- **Scout-Portals:** Wellfound (logged in; use saved searches), plus Greenhouse/Lever/Workable boards and company career pages.
- **Titles:** sweep every bucket the user listed (core, adjacent, stretch, and project/program-manager variants if relevant).

### FILTERS (apply while scouting)
- **Freshness:** last 24h → widen to 3d → 7d if thin. **Never older than 7 days.**
- **Applicants:** where visible (LinkedIn always shows it), **skip >100 applicants** unless a near-perfect fit. Prioritize freshest + lowest-applicant first.
- **Floor:** skip below the salary floor unless the user named that role. Keep unposted-salary roles (estimate).
- **Dedup:** grep the **full** `applied_jobs.csv` per candidate by company + title + URL. Never re-apply to anything already there; don't draft a 2nd role at a company already applied to this cycle.
- **Hard skips:** required language/licence/cert they lack; "X years in <industry>" far beyond theirs; commission-only/MLM; true dupes.
- **Tag each kept role CLOSE / MODERATE / STRETCH.** Ship stretches by default — the only gate is honesty.

### STEP 2 — GATHER JD (once per kept role)
Open the posting, let it render, read the full JD text. (LinkedIn detail panels lazy-load under background throttling — retry 2–3x or reload. If a listing hides its JD, you can't tailor honestly → skip it.)

### STEP 3 — DRAFT + INDEPENDENT REVIEW (parallel writer/reviewer PAIRS, ~5 roles/wave)
- **WRITER** emits a `content.json` (schema in Section 5): tailored title line, 3-sentence summary, bullet emphasis/order, per-role one-liners, skills line, and a company-researched 5–6 paragraph cover letter. **Lock the factual spine** (exact titles/employers/dates and the verified metrics identical across every job). Map real transferable work to the JD's top themes. For stretch roles, disclose the gap honestly in the cover letter; never paper over it with invented experience.
- **REVIEWER (must be a different pass/agent than the writer)** scores against the JD: metrics present; achievement-style bullets; keyword/ATS coverage; tailoring to the JD's top 3 themes + channel emphasis; overclaim/gap check; <=2 pages; human voice; bullets <=2 lines. PLUS a **no-em-dash scan, no-`**` scan, and a NO-FABRICATION audit** (verify every added detail against Master_Context). Verdict must be **HONEST + best-tailored PASS** (a stretch need not be "strong" — it must be honest). Writer revises until PASS. Save a `QA_Report.md` ending in `VERDICT: PASS` + revision count.
- Render with `build_resume.py` (writer emits `content.json` → script renders DOCX → convert to PDF with `soffice --headless --convert-to pdf`).

### STEP 4 — APPLY (parallel prep, SEQUENTIAL submit; one browser; human-paced)
**Pre-submit guard:** the attached file must be *this* role's tailored resume — verify by filename in the review/preview before any Submit. Never submit a carried-over resume.

- **LinkedIn Easy Apply (SDUI shadow-DOM modal):** click Easy Apply. Advance with the **Next/Continue** button, but the advance selector must **EXCLUDE "Submit"** until you reach the Review screen. To swap in the tailored resume on the resume step, use the relay-upload technique (Section 7). Answer screeners from `screening_answers.md`, truthfully. On the Review screen, click **Submit application**; confirm the "your application was sent" screen.
- **Indeed SmartApply:** click "Apply with Indeed". It often **jumps straight to /review-module carrying the last-used resume** — navigate back to **/resume-selection**, upload THIS role's tailored resume, re-continue. Fill screeners honestly, drive to 100% review, then attempt "Submit your application". If the Submit button is **reCAPTCHA-disabled**, leave it staged in an open tab for the user (never solve/bypass).
- **Standalone ATS (Greenhouse/Lever/Workable):** upload resume + cover letter, apply fully; react-select fields need a click + pick; an emailed human-verify code → stage + hand off (never read the code).
- **Wellfound:** applies are **profile-based** (usually no per-job resume upload) — submit the user's Wellfound profile + a tailored free-text "why this company" note. If that conflicts with the user's tailored-resume-only preference, tailor + hand off instead.
- **Account-gated / embedded (Workday, company careers, aggregator redirects):** never create accounts or log in — fill what you can and leave STAGED, open in its own tab.
- **HAND-OFFS stay OPEN, one per tab, fully prefilled**, driven to the final step with the tailored resume attached, so the user wakes up and just clicks Submit / clears a reCAPTCHA. Never block the run on a hand-off.

### STEP 5 — UPDATE RECORDS
- Append to `applied_jobs.csv` with status: `SUBMITTED` / `STAGED-NEEDS-SUBMIT [reason, tab open]` / `STAGED-NEEDS-UPLOAD` / `READY-HANDOFF` / `REVIEWED-NOT-APPLIED [reason]` / `SKIPPED [reason]`. Back up the CSV first.
- Refresh a live HTML dashboard artifact (counts + per-role cards).
- Write `run_summary_YYYY-MM-DD.md`.

### STEP 6 — REPORT (concise)
Submitted; staged-in-open-tabs (list each tab + the one click left); handed-off; skipped (with reasons incl. >100 applicants); per-role revision counts; and CLOSE/MODERATE/STRETCH scouted vs applied.

### TOKEN CONTROL
~3 scouts; draft/review ~5 roles/wave across waves; fetch each JD once; keep formatting inside `build_resume.py`; scouts return compact rows; reviewers get `content.json` + JD text only.

### CONSTRAINTS (repeat, non-negotiable)
Never create accounts / log in / enter passwords or payment; never solve CAPTCHAs or bypass human-verify email codes; never fabricate; tailored-resume-only (verify per role); independent-reviewer PASS before submit; always attempt the native apply before handing off. **Act autonomously on close/at-floor honest fits (never gate on the user's approval). Scout EVERY source every run (Indeed MCP + Indeed browser + LinkedIn + Wellfound + other portals) before working. On ANY tool/MCP/browser error, timeout, disconnect, or frozen/closed tab: RETRY UNTIL IT RECONNECTS (re-run, wait, re-navigate, reopen tab, switch to accessibility-tree/page-text/JS if screenshots fail) — do not declare "blocked" and stop; the only true stops are OAuth, CAPTCHA, and login/account creation. Before reporting any apply as failed, re-check the tab — it may have already succeeded.**

---

## 4. build_resume.py  (deterministic DOCX renderer — Claude saves this verbatim, then edits the NAME/CONTACT constants)

```python
#!/usr/bin/env python3
"""Render resume + cover letter DOCX from a content.json. Usage: python3 build_resume.py <content.json> <slug>"""
import json, sys, os
from docx import Document
from docx.shared import Pt, RGBColor, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

ACCENT = RGBColor(0xC9, 0xA8, 0x4C)   # header accent — change to taste
DARK   = RGBColor(0x1A, 0x1A, 0x1A)
GREY   = RGBColor(0x44, 0x44, 0x44)
NAME    = "YOUR NAME HERE"
CONTACT = "City, XX  |  your.email@example.com  |  000-000-0000  |  linkedin.com/in/yourhandle"
RIGHT_TAB = Inches(7.1)

def set_margins(doc, top=0.5, bottom=0.5, left=0.7, right=0.7):
    for s in doc.sections:
        s.top_margin=Inches(top); s.bottom_margin=Inches(bottom)
        s.left_margin=Inches(left); s.right_margin=Inches(right)

def bottom_border(p, color="C9A84C", size="8"):
    ppr=p._p.get_or_add_pPr(); pbdr=OxmlElement('w:pBdr'); b=OxmlElement('w:bottom')
    b.set(qn('w:val'),'single'); b.set(qn('w:sz'),size); b.set(qn('w:space'),'2'); b.set(qn('w:color'),color)
    pbdr.append(b); ppr.append(pbdr)

def add_run(p, text, bold=False, italic=False, size=10, color=DARK, font="Calibri", caps=False):
    r=p.add_run(text); r.bold=bold; r.italic=italic
    r.font.size=Pt(size); r.font.color.rgb=color; r.font.name=font
    if caps:
        rpr=r._r.get_or_add_rPr(); c=OxmlElement('w:caps'); c.set(qn('w:val'),'true'); rpr.append(c)
    return r

def sa(p, pts, before=0, ls=1.04):
    p.paragraph_format.space_after=Pt(pts); p.paragraph_format.space_before=Pt(before); p.paragraph_format.line_spacing=ls

def header_block(doc):
    p=doc.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.CENTER
    add_run(p,NAME,bold=True,size=20,color=ACCENT); sa(p,2)
    p2=doc.add_paragraph(); p2.alignment=WD_ALIGN_PARAGRAPH.CENTER
    add_run(p2,CONTACT,size=9,color=GREY); sa(p2,6)

def section_header(doc,text):
    p=doc.add_paragraph(); add_run(p,text,bold=True,size=11.5,color=ACCENT,caps=True)
    bottom_border(p); sa(p,5,before=6)

def build_resume(j,out):
    doc=Document(); set_margins(doc)
    st=doc.styles['Normal']; st.font.name='Calibri'; st.font.size=Pt(10)
    header_block(doc)
    pt=doc.add_paragraph(); pt.alignment=WD_ALIGN_PARAGRAPH.CENTER
    add_run(pt,j['title_line'],bold=True,size=12,color=DARK); sa(pt,4)
    ps=doc.add_paragraph(); add_run(ps,j['summary'],size=10,color=GREY); sa(ps,4,ls=1.06)
    section_header(doc,"Professional Experience")
    for e in j['experience']:
        p=doc.add_paragraph(); p.paragraph_format.tab_stops.add_tab_stop(RIGHT_TAB,WD_TAB_ALIGNMENT.RIGHT)
        add_run(p,e['title'],bold=True,size=10.5,color=DARK)
        add_run(p,"  |  "+e['company_location'],size=10.5,color=DARK)
        add_run(p,"\t"+e['dates'],bold=True,size=9.5,color=GREY); sa(p,1,before=4)
        if e.get('summary_italic'):
            pi=doc.add_paragraph(); add_run(pi,e['summary_italic'],italic=True,size=9.5,color=GREY); sa(pi,2)
        for b in e['bullets']:
            pb=doc.add_paragraph(style='List Bullet'); pb.paragraph_format.left_indent=Inches(0.22)
            sa(pb,2,ls=1.03); add_run(pb,b,size=9.5,color=DARK)
    section_header(doc,"Education")
    for ed in j['education']:
        txt,year=ed.rsplit('|',1)
        p=doc.add_paragraph(); p.paragraph_format.tab_stops.add_tab_stop(RIGHT_TAB,WD_TAB_ALIGNMENT.RIGHT)
        add_run(p,txt.strip(),bold=True,size=10,color=DARK); add_run(p,"\t"+year.strip(),size=9.5,color=GREY); sa(p,2)
    section_header(doc,"Certifications")
    pc=doc.add_paragraph(); add_run(pc,j['certifications'],size=9.5,color=DARK); sa(pc,4)
    section_header(doc,"Skills")
    pk=doc.add_paragraph(); add_run(pk,j['skills'],bold=True,size=9.5,color=DARK); sa(pk,2,ls=1.08)
    doc.save(out)

def build_cover(j,out):
    cl=j['cover_letter']; doc=Document(); set_margins(doc,top=0.7,bottom=0.7,left=0.9,right=0.9)
    st=doc.styles['Normal']; st.font.name='Calibri'; st.font.size=Pt(10.5)
    header_block(doc)
    pd=doc.add_paragraph(); add_run(pd,cl['date'],size=10,color=GREY); sa(pd,8)
    for line in cl['recipient']:
        pr=doc.add_paragraph(); add_run(pr,line,size=10,color=DARK); sa(pr,0)
    doc.paragraphs[-1].paragraph_format.space_after=Pt(8)
    pre=doc.add_paragraph(); add_run(pre,cl['re_line'],bold=True,size=10.5,color=DARK); sa(pre,8)
    psal=doc.add_paragraph(); add_run(psal,cl['salutation'],size=10.5,color=DARK); sa(psal,6)
    for para in cl['paragraphs']:
        pp=doc.add_paragraph(); add_run(pp,para,size=10.5,color=DARK); sa(pp,8,ls=1.1)
    psg=doc.add_paragraph(); add_run(psg,cl['signoff'],size=10.5,color=DARK); sa(psg,2)
    pn=doc.add_paragraph(); add_run(pn,NAME.title(),bold=True,size=10.5,color=DARK)
    doc.save(out)

if __name__=="__main__":
    src=sys.argv[1]; slug=sys.argv[2]; folder=os.path.dirname(src)
    j=json.load(open(src,encoding='utf-8'))
    rp=os.path.join(folder,f"Resume_{slug}.docx"); cp=os.path.join(folder,f"CoverLetter_{slug}.docx")
    build_resume(j,rp); build_cover(j,cp)
    print("RESUME:",rp); print("COVER:",cp)
```

---

## 5. content.json SCHEMA + tracker header

**content.json** (writer output; the reviewer reads this):
```json
{
  "title_line": "Role Title | 3 focus keywords for this JD",
  "summary": "3 sentences: who they are + years, two-three verified proof points, and the value they bring — tuned to this JD.",
  "experience": [
    {"title":"Role","company_location":"Employer, City","dates":"MM/YYYY - Present",
     "summary_italic":"one-line scope framed to the JD",
     "bullets":["achievement bullet with a real metric","...4-8 total, reordered to match JD priorities"]}
  ],
  "education": ["Degree | School | Year"],
  "certifications": "Cert (Body), Year  |  ...",
  "skills": "Skill A | Skill B | ... (front-load the JD's must-haves you truly have)",
  "cover_letter": {
    "date":"Month D, YYYY",
    "recipient":["Hiring Team","Company","City"],
    "re_line":"Re: <exact job title>",
    "salutation":"Dear Hiring Team,",
    "paragraphs":["hook tied to the JD","proof para w/ metrics","second proof / channel fit","stretch roles: honest gap disclosure + logistics (location, authorization, notice)","salary expectation + close"],
    "signoff":"Sincerely,"
  }
}
```
Rules the writer must honor: identical factual spine across all roles in a wave; no em-dashes; no `**`; education plain; <=2 pages; salary per `screening_answers.md`.

**applied_jobs.csv header row:**
```
job_id,source,title,company,location,url,salary,date_found,status,applicant_count,responded,response_date,outcome,follow_up_date
```

---

## 6. SCHEDULED-TASK PROMPT (Claude installs this to run daily)

> Run <NAME>'s DAILY JOB-APPLICATION PIPELINE (v2 parallel multi-agent), fully automated. Authorized to scout AND submit without asking. READ FIRST and treat as authoritative: `Agent_Spec.md`, `applied_jobs.csv` (dedup — grep the FULL file), `screening_answers.md`, `Master_Context.md`, `build_resume.py`. Use the logged-in Chrome (verify by screenshot, not label; a window sitting behind others is fine — if a browser call times out, retry 2–3x before treating anything as blocked; never tell me to un-minimize). Always use email <EMAIL>. Follow Agent_Spec Steps 1–6: scout wide (LinkedIn f_AL + Indeed browser + Wellfound), freshness 24h→7d, skip >100 applicants and below-floor, dedup vs full tracker, tag CLOSE/MODERATE/STRETCH; gather JD once; parallel writer/reviewer pairs to an HONEST PASS; render via build_resume.py; apply sequentially with the tailored resume verified per role; leave hand-offs open in their own prefilled tabs; update tracker + dashboard + run_summary; report concisely. HARD GATE: no fabrication. Never create accounts, enter passwords/payment, or solve CAPTCHAs.

---

## 7. TECHNIQUES & TROUBLESHOOTING (the hard-won details)

- **file_upload path:** the browser file-upload tool may reject cloud-synced (OneDrive/Drive) paths. Copy the rendered PDF into the session **outputs** folder and upload using the **session mount path** (e.g. `/sessions/<id>/mnt/outputs/Resume_X.pdf`), not the Windows/cloud path.
- **file_upload tool VERSION MISMATCH (important):** different Claude-in-Chrome extension versions expose `file_upload` differently — newer ones take a `paths` parameter (upload a local file by path, cheap); older ones only take `files` inline content (you'd have to base64 the file through context, which is wasteful). **First: check the live tool schema you actually have** and call it with whatever parameter it exposes. **The real fix is to update the Claude desktop app AND the Claude-in-Chrome extension to the latest version** — that restores `paths` and makes the shadow-DOM relay-upload work. **Do NOT declare the pipeline blocked** — if per-job upload truly isn't available on your version, fall back (in this order) instead of stopping: (1) **LinkedIn Easy Apply / Indeed using a resume already saved to your account** — pre-load 2–4 base tailored resumes (one per target title family) into your LinkedIn and Indeed resume lists once, and have the agent SELECT the closest match (a click, no upload); (2) **Wellfound + other profile-based applies** need no resume upload at all — submit profile + a tailored note; (3) **hand off the upload step** — the agent drives each application to the resume screen with everything else filled, and you click Upload + Submit. Keep applying; never let one flaky tool halt the whole run.
- **LinkedIn SDUI resume swap (relay-upload):** the Easy Apply modal lives in shadow DOM, so a normal file-picker won't do. (1) Inject a hidden light-DOM `<input type=file id=__relay>`; find the real shadow `<input type=file>` and stash it. (2) Use the extension's file_upload tool to load the tailored PDF into the relay input. (3) In page JS, move the file across with `DataTransfer` (`real.files = dt.files`) and dispatch **both** `change` and `input` events (bubbles:true). (4) Verify the tailored filename shows selected (green) before advancing.
- **Advance vs Submit:** when clicking through shadow-DOM modals, match only `next|continue|review` for advancing and **exclude `submit`** until you're on the Review screen — otherwise you submit a step early.
- **Indeed auto-advance:** SmartApply frequently lands on /review carrying the last resume. Always route back to /resume-selection and upload this role's file, then continue. If final Submit is reCAPTCHA-disabled, stage it (don't solve it).
- **Background throttling:** a backgrounded tab throttles JS/render; retry a timed-out call 2–3x or open a fresh tab before concluding it's blocked.
- **Screenshots failing / tabs churning:** if the extension gets unstable, drive via the accessibility tree (`read_page`) + page text + JS instead of screenshots, and never blind-click an irreversible Submit — stage it and tell the user.
- **Dedup discipline:** grep the ENTIRE tracker (company + title + URL), not just the last rows — reposts and recruiter duplicates are common.

---

## 8. SAFETY & ETHICS (keep these)
Only the human's real experience goes on a resume. Stretch roles are fine and encouraged — but the gap is disclosed, never hidden. The agent operates the human's own logged-in accounts and never authenticates, pays, or defeats bot-detection on their behalf. Anything irreversible that a platform gates behind a human check is left for the human to click.
