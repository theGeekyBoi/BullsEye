from pathlib import Path
import html
import re

from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer

source=Path('outputs/BullsEye/PROJECT_RULES.md')
target=Path('outputs/BullsEye/PROJECT_RULES.pdf')
lines=source.read_text(encoding='utf-8').splitlines()

title=ParagraphStyle('Title',fontName='Helvetica-Bold',fontSize=15.5,leading=18.5,textColor=colors.HexColor('#16233a'),spaceAfter=5)
intro=ParagraphStyle('Intro',fontName='Helvetica',fontSize=8.8,leading=11.0,textColor=colors.HexColor('#424a55'),spaceAfter=8)
heading=ParagraphStyle('Heading',fontName='Helvetica-Bold',fontSize=10.2,leading=12.3,textColor=colors.HexColor('#16233a'),spaceBefore=9,spaceAfter=3,keepWithNext=True)
body=ParagraphStyle('Body',fontName='Helvetica',fontSize=9.1,leading=12.1,textColor=colors.HexColor('#20242a'),spaceAfter=4,alignment=TA_LEFT)

def markup(text):
    safe=html.escape(text).replace('—','–')
    return re.sub(r'\*\*(.*?)\*\*',r'<b>\1</b>',safe)

story=[]
paragraph=[]
def flush():
    if paragraph:
        story.append(Paragraph(markup(' '.join(paragraph)),body))
        paragraph.clear()

for line in lines:
    if not line.strip():
        flush()
    elif line.startswith('# '):
        flush(); story.append(Paragraph(markup(line[2:]),title))
    elif line.startswith('## '):
        flush(); story.append(Paragraph(markup(line[3:]),heading))
    elif line.startswith('**Working version'):
        flush(); story.append(Paragraph(markup(line),intro))
    else:
        paragraph.append(line.strip())
flush()

doc=SimpleDocTemplate(str(target),pagesize=letter,leftMargin=.72*inch,rightMargin=.72*inch,topMargin=.58*inch,bottomMargin=.56*inch,title='BullsEye Project Rules',author='BullsEye project team')
doc.build(story)
print(target, target.stat().st_size)
