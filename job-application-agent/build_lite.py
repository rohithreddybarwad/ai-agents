#!/usr/bin/env python3
"""Compact resume PDF (built-in Helvetica, about 6-8 KB) for upload fields with small size limits.

Usage: python3 build_lite.py path/to/content.json <Slug>
Name and contact line come from the RESUME_NAME and RESUME_CONTACT environment variables."""
import json, sys, os
from fpdf import FPDF

src = sys.argv[1]; slug = sys.argv[2]
folder = os.path.dirname(src)

# Core PDF fonts are latin-1 only, so normalize unicode dashes and quotes
def _ascii_safe(x):
    if not isinstance(x,str): return x
    for a,b in [('\u2014',', '),('\u2013','-'),('\u2212','-'),('\u2018',"'"),('\u2019',"'"),('\u201c','"'),('\u201d','"'),('\u2026','...'),('\u00a0',' ')]:
        x=x.replace(a,b)
    return x
def _deep(o):
    if isinstance(o,dict): return {k:_deep(v) for k,v in o.items()}
    if isinstance(o,list): return [_deep(v) for v in o]
    return _ascii_safe(o)

j = json.load(open(src, encoding='utf-8'))
j = _deep(j)

pdf = FPDF(format='Letter', unit='pt')
pdf.set_auto_page_break(True, margin=40)
pdf.add_page()
pdf.set_margins(50, 40, 50)
W = pdf.w - 100

def line(txt, sz=9, style='', gap=2):
    pdf.set_font('Helvetica', style, sz)
    pdf.multi_cell(W, sz+3, txt)
    if gap: pdf.ln(gap)

def sect(t):
    pdf.ln(3); pdf.set_font('Helvetica', 'B', 10.5); pdf.cell(0, 13, t.upper(), ln=1); pdf.ln(1)

pdf.set_font('Helvetica', 'B', 16); pdf.cell(0, 20, os.environ.get("RESUME_NAME","Your Name").upper(), ln=1, align='C')
pdf.set_font('Helvetica', '', 8.5)
pdf.cell(0, 12, os.environ.get("RESUME_CONTACT", "City, Province  |  you@example.com  |  555-555-5555  |  linkedin.com/in/you"), ln=1, align='C')
pdf.ln(3)
pdf.set_font('Helvetica', 'B', 11); pdf.cell(0, 14, j['title_line'], ln=1, align='C'); pdf.ln(2)
line(j['summary'], 9)

sect("Professional Experience")
for e in j['experience']:
    pdf.set_font('Helvetica', 'B', 9.5)
    pdf.multi_cell(W, 12, f"{e['title']}  |  {e['company_location']}   ({e['dates']})"); pdf.ln(1)
    if e.get('summary_italic'):
        line(e['summary_italic'], 8.5, 'I', 1)
    for b in e['bullets']:
        pdf.set_font('Helvetica', '', 8.7)
        pdf.multi_cell(W, 11, f"- {b}")
    pdf.ln(2)

sect("Education")
for ed in j['education']:
    line(ed.replace('|', '  |  '), 9, '', 1)
sect("Certifications")
line(j['certifications'], 8.7)
sect("Skills")
line(j['skills'], 8.7)

out = os.path.join(folder, f"{os.environ.get('RESUME_NAME','Your Name').replace(' ','_')}_Resume_{slug}_Lite.pdf")
pdf.output(out)
print("LITE:", out, os.path.getsize(out), "bytes")
