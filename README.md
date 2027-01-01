# AI Agents I Built and Run Daily

Two production agent systems I designed and operate with Claude. They run on a schedule and work end to end, with human-approval gates where they matter.

| Agent | What it does |
|---|---|
| [`job-application-agent/`](job-application-agent/) | A parallel multi-agent pipeline. It scouts LinkedIn, Indeed and applicant-tracking-system boards every day, screens each role against hard eligibility rules, writes a tailored resume and cover letter from a verified fact file, has an independent reviewer agent check every claim, renders the documents deterministically, submits them, and records every role in a tracker. |
| [`linkedin-content-agent/`](linkedin-content-agent/) | A content system that plans the week, writes on-brand posts, renders carousels from JSON into PNG and PDF, scores each draft against a reviewer rubric, and publishes to LinkedIn after approval. |

## Design principles that apply to both
- **No fabrication gate.** Every claim in generated content has to trace back to one verified source-of-truth file. A separate reviewer agent, which never saw the draft being written, checks each sentence against that file and fails the draft on anything it can't support.
- **Two review passes on any rewrite.** Fixes tend to introduce new unsupported claims, so a corrected draft gets reviewed again as if it were new.
- **Deterministic rendering.** Python builders turn structured `content.json` / `slides.json` into DOCX, PDF and PNG, so the LLM never spends tokens on formatting and the layout stays identical from run to run.
- **Human gates stay human.** The agents never create accounts, enter passwords or solve CAPTCHAs, and they don't publish without approval where approval is required.
- **Evidence over tool messages.** A blocker counts only once the page state or network log confirms it. A tool's return string alone is not enough, and that rule came out of many real false alarms.
- **Every run leaves a ledger.** A tracker row, a staging queue, a QA report and a run summary, so anyone can audit what happened.

## Try it
```bash
pip install -r requirements.txt
cd job-application-agent && python3 build_resume.py examples/content.example.json Demo
cd ../linkedin-content-agent && python3 build_carousel.py examples/slides.example.json out
```
Each folder's README has the full quickstart.

## Stack
Claude (Opus and Sonnet, with model tiering across agents), scheduled tasks, Claude in Chrome and the built-in browser for automation, custom and off-the-shelf MCP servers (Indeed, GA4, Google Ads, Amazon SP-API), Python (`python-docx`, `fpdf2`, WeasyPrint, PyMuPDF), LibreOffice for DOCX-to-PDF conversion.

## Author
Rohith Reddy Barwadi, marketing and operations manager who builds applied AI systems. [linkedin.com/in/rohithreddybarwadi](https://www.linkedin.com/in/rohithreddybarwadi)

> Personal data (career facts, application history, resumes, contact details) has been removed. The builders read name and contact details from environment variables.
