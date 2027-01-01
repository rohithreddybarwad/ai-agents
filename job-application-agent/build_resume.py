#!/usr/bin/env python3
"""Deterministic resume + cover letter DOCX builder matching the approved exemplar."""
import json, sys, os
from docx import Document
from docx.shared import Pt, RGBColor, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

GOLD = RGBColor(0xC9, 0xA8, 0x4C)
DARK = RGBColor(0x1A, 0x1A, 0x1A)
GREY = RGBColor(0x44, 0x44, 0x44)
NAME = os.environ.get("RESUME_NAME", "YOUR NAME").upper()
CONTACT = os.environ.get("RESUME_CONTACT", "City, Province  |  you@example.com  |  555-555-5555  |  linkedin.com/in/you")
RIGHT_TAB = Inches(7.1)
FILE_PREFIX = NAME.title().replace(" ", "_")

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
    add_run(p,NAME,bold=True,size=20,color=GOLD); sa(p,2)
    p2=doc.add_paragraph(); p2.alignment=WD_ALIGN_PARAGRAPH.CENTER
    add_run(p2,CONTACT,size=9,color=GREY); sa(p2,6)

def section_header(doc,text):
    p=doc.add_paragraph(); add_run(p,text,bold=True,size=11.5,color=GOLD,caps=True)
    bottom_border(p); sa(p,5,before=6)

def build_resume(j,out):
    doc=Document(); set_margins(doc)
    st=doc.styles['Normal']; st.font.name='Calibri'; st.font.size=Pt(10)
    header_block(doc)
    pt=doc.add_paragraph(); pt.alignment=WD_ALIGN_PARAGRAPH.CENTER
    add_run(pt,j['title_line'],bold=True,size=12,color=DARK); sa(pt,4)
    ps=doc.add_paragraph(); add_run(ps,j['summary'],size=10,color=GREY); sa(ps,4,ls=1.06)
    section_header(doc,"Professional Experience")
    # ATS PARSE FIX 2026-09-20: dates are rendered INLINE on the same text run sequence as the
    # title, with no tab stop. The previous right-tab-aligned date extracted up to 9 lines away
    # from its own job title (verified with pdfminer), so a linear resume parser associated the
    # wrong dates with the wrong roles, or dropped them. That silently breaks
    # "N+ years of experience" auto-screens in Workday / Taleo / iCIMS.
    for e in j['experience']:
        p=doc.add_paragraph()
        add_run(p,e['title'],bold=True,size=10.5,color=DARK)
        add_run(p,"  |  "+e['company_location'],size=10.5,color=DARK)
        add_run(p,"  |  "+e['dates'],bold=True,size=9.5,color=GREY); sa(p,1,before=4)
        if e.get('summary_italic'):
            pi=doc.add_paragraph(); add_run(pi,e['summary_italic'],italic=True,size=9.5,color=GREY); sa(pi,2)
        for b in e['bullets']:
            # ATS PARSE FIX 2026-09-20: Word's built-in 'List Bullet' style renders a Symbol-font
            # glyph that lands in the PDF as U+F0B7, a Private Use Area character. Parsers drop it
            # or glue it to the following word. A literal U+2022 in the body font extracts cleanly.
            pb=doc.add_paragraph(); pb.paragraph_format.left_indent=Inches(0.22)
            pb.paragraph_format.first_line_indent=Inches(-0.15)
            sa(pb,2,ls=1.03); add_run(pb,"•  "+b,size=9.5,color=DARK)
    section_header(doc,"Education")
    for ed in j['education']:
        txt,year=ed.rsplit('|',1)
        p=doc.add_paragraph()
        add_run(p,txt.strip(),bold=True,size=10,color=DARK); add_run(p,"  |  "+year.strip(),size=9.5,color=GREY); sa(p,2)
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
    rp=os.path.join(folder,f"{FILE_PREFIX}_Resume_{slug}.docx")
    cp=os.path.join(folder,f"{FILE_PREFIX}_CL_{slug}.docx")
    build_resume(j,rp); build_cover(j,cp)
    print("RESUME:",rp); print("COVER:",cp)
