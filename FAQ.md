# FAQ

## Getting started

**Does the job application agent apply to jobs for me automatically?**
Yes, but through Claude. This repo holds the blueprint (`job-application-agent/SETUP_KIT.md`), the document builders and the design notes. It isn't a standalone program. Claude reads the kit, builds the pipeline in your own folder, and runs it on a schedule: it scouts jobs, writes a tailored resume and cover letter for each fitting role, has a second agent check every claim, submits where it can, and logs everything.

**What do I need?**
- A Claude plan that includes scheduled tasks and access to a folder on your computer.
- A browser Claude can control (for example the Claude in Chrome extension), signed in to the job boards you use, such as LinkedIn and Indeed.
- Python 3.10+ and LibreOffice if you want DOCX-to-PDF conversion.
- About 20 minutes for the first interview, and a supervised first run.

**How do I start?**
1. Download `job-application-agent/SETUP_KIT.md`.
2. Upload it to Claude and say: "Read this kit and set up my daily job-application agent."
3. Answer the interview honestly. Your answers become the fact file every resume is built from.
4. Approve the schedule (time and time zone) when Claude asks.
5. Watch the first run on 1-2 roles before letting it run on its own.

**Can I use only the resume builder, without the agent?**
Yes. See the quickstart in `job-application-agent/README.md`. Fill in a copy of `examples/content.example.json` and run `build_resume.py`.

**Can I use only the LinkedIn carousel builder?**
Yes. See `linkedin-content-agent/README.md` and start from `examples/slides.example.json`.

## What it will and won't do

**What still needs me?**
The agent never solves captchas, creates accounts, enters passwords or payment details, or types in codes sent to your email. When a form needs any of these, it fills everything else, leaves the form for you, and lists it in the run summary as a one-step action. Free-text essay questions that need your personal stories are drafted and saved for you to finish, not invented.

**Will it make up experience to match a job?**
It's designed not to. Every claim has to trace back to your fact file, and a separate reviewer agent fails any sentence it can't support. The quality of your applications therefore depends on how accurate and complete your fact file is. Update it when something changes.

**How does it decide which jobs to apply to?**
It skips roles that ask for more years than you have, require a tool you've never used as the core of the job, are below your pay floor, or already have a very large number of applicants, and it records the quoted reason. Stretch roles where you meet most of the bar are built, with the gaps disclosed honestly in the cover letter.

**Will it apply to the same job twice?**
It checks the whole tracker by company and title before building anything. Job boards often repost the same role under a new ID, so the ID alone isn't used.

## Risks and costs

**Can my LinkedIn account get restricted?**
Yes, that's a real risk. LinkedIn's user agreement doesn't allow automated activity, and other sites have similar terms. Keep volumes modest, prefer applying on the employer's own site where possible, and read the terms of every site you point it at. You are responsible for how you use it.

**How much does it cost to run?**
It depends on your Claude plan and how many roles it drafts each day. Writing and independently reviewing each application uses a fair amount of usage, so start with 3-5 roles a day and adjust.

**Is my data shared anywhere?**
Your fact file, tracker and resumes are stored in the folder you choose. Claude processes them while it runs, under your Claude account's terms, and the agent submits your documents only to the employers you apply to. Nothing in this repo sends data anywhere else.

## Troubleshooting

**The resume file won't attach, or the form says the file is missing.**
Some application systems (Lever, for example) only count a file once a hidden upload token is set, even if the page shows the file name. Wait a few seconds after attaching, check the form's hidden fields for an upload ID, and only then submit. If a submit fails, reload the page and attach again before retrying, because a failed submit can clear the token.

**The form says a field is invalid, but it looks correct.**
On modern web forms the red error text can be left over from an earlier attempt. Check the form's own state or simply try submitting. If the form moves on, the error was stale.

**The application form is inside a frame on the company's page.**
Open the frame's own address in the tab. The form then behaves like any other page.

**It says a site needs an account.**
Some application systems really do need one (for example some Workday, SuccessFactors or Avanti sites). Others offer a guest option. The agent should confirm by looking for an actual password field or "Create account" step before giving up. Either way it never creates accounts for you.

**It reports "bot detection" or "blocked".**
Invisible captchas usually pass by themselves when the page's own submit button is used. Only a challenge you can actually see on screen is a real stop, and the agent leaves those for you.

**A tab I was supposed to finish is gone.**
Open browser tabs don't survive restarts. Every hand-off in the run summary includes the application link, the file paths and any saved answers, so you can redo it from scratch.

## Where things end up

**Where are the results?**
- `applied_jobs.csv`: one row per role with status (SUBMITTED, STAGED, KILL, SKIP) and the reason.
- `Applications/<date>/<Company_Role>/`: the content file, the rendered resume and cover letter, the QA report, and any saved screening answers.
- A daily run summary with a short list of the actions that need you.
