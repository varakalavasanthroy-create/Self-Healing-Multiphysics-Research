"""Bundled reportlab fallback: preserve manuscript content and verify page layout."""
from pathlib import Path
import json,re,html,os
from PIL import Image as PILImage
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.colors import HexColor,white,black
from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer,Image,Table,TableStyle,PageBreak,KeepInFrame
from reportlab.lib.enums import TA_LEFT,TA_CENTER
from reportlab.lib.units import inch
from pypdf import PdfReader
R=Path(os.environ.get('SHC_RESEARCH_ROOT',Path(__file__).resolve().parent));O=Path(os.environ.get('SHC_PAPER_OUTPUT',R/'reports/paper_draft/v20261116_01'));P=O/'RESEARCH_FIGURES'
pdfmetrics.registerFont(TTFont('ResearchTimes','C:/Windows/Fonts/times.ttf'))
pdfmetrics.registerFont(TTFont('ResearchTimesBold','C:/Windows/Fonts/timesbd.ttf'))
pdfmetrics.registerFontFamily('ResearchTimes',normal='ResearchTimes',bold='ResearchTimesBold',italic='ResearchTimes',boldItalic='ResearchTimesBold')
base=ParagraphStyle('Body',fontName='ResearchTimes',fontSize=11,leading=12.6,spaceAfter=6,allowWidows=0,allowOrphans=0)
styles={'p':base,'h':ParagraphStyle('Heading',parent=base,fontName='ResearchTimesBold',fontSize=13,leading=15,spaceBefore=5,spaceAfter=7),'title':ParagraphStyle('Title',parent=base,fontName='ResearchTimesBold',fontSize=18,leading=20.5,spaceAfter=10),'caption':ParagraphStyle('Caption',parent=base,fontSize=8.3,leading=9.5,spaceAfter=7),'ref':ParagraphStyle('Reference',parent=base,fontSize=9,leading=10,spaceAfter=4),'cell':ParagraphStyle('Cell',parent=base,fontSize=9,leading=10.2,spaceAfter=0),'headcell':ParagraphStyle('HeadCell',parent=base,fontName='ResearchTimesBold',fontSize=9,leading=10.2,spaceAfter=0)}
sup=str.maketrans('⁰¹²³⁴⁵⁶⁷⁸⁹⁻⁺','0123456789-+')
def text(s):
 s=html.escape(s).replace('−','-').replace('–','-').replace('ᵢ','<sub>i</sub>').replace('ᵣ','<sub>r</sub>')
 s=re.sub('[⁰¹²³⁴⁵⁶⁷⁸⁹⁻⁺]+',lambda m:'<super>'+m[0].translate(sup)+'</super>',s)
 return s
meta={v['id']:v for v in json.loads((P/'FIGURE_PROVENANCE.json').read_text())}
pages=json.loads((O/'MANUSCRIPT_CONTENT.json').read_text(encoding='utf-8'));story=[];fi=0;ei=0;checks=[]
W=6.9*inch;H=9.7*inch
for pi,blocks in enumerate(pages):
 items=[]
 for b in blocks:
  if b[0] in ['p','title','h']:
   sty=styles['ref'] if b[0]=='p' and b[1].startswith('[') else styles[b[0]];items.append(Paragraph(text(b[1]),sty))
  elif b[0]=='eq':
   ei+=1;im=P/f'equation_{ei}.png';a=PILImage.open(im);w=min(W-10,a.width/300*72);hh=w*a.height/a.width;items.extend([Image(str(im),width=w,height=hh),Spacer(1,6)])
  elif b[0]=='table':
   rows=[[Paragraph(text(str(v)),styles['headcell' if j==0 else 'cell'])for v in row]for j,row in enumerate([b[1]]+b[2])]
   t=Table(rows,colWidths=[W/len(b[1])]*len(b[1]),hAlign='LEFT');t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),HexColor('#e6e9eb')),('LINEBELOW',(0,0),(-1,0),.6,black),('LINEBELOW',(0,-1),(-1,-1),.4,HexColor('#777777')),('VALIGN',(0,0),(-1,-1),'TOP'),('TOPPADDING',(0,0),(-1,-1),4),('BOTTOMPADDING',(0,0),(-1,-1),4)]));items.extend([t,Spacer(1,8)])
  elif b[0]=='fig':
   fi+=1;im=P/(b[1]+'.png');a=PILImage.open(im);w=b[2]*inch;hh=w*a.height/a.width
   if hh>3.55*inch:w*=3.55*inch/hh;hh=3.55*inch
   items.extend([Image(str(im),width=w,height=hh),Spacer(1,3),Paragraph(text(f'Figure {fi}. '+meta[b[1]]['caption']),styles['caption'])])
 # A per-page fit frame preserves the explicitly reviewed 12-page structure.
 k=KeepInFrame(W,H,items,mode='shrink',hAlign='LEFT',vAlign='TOP');story.append(k)
 if pi<len(pages)-1:story.append(PageBreak())
def footer(c,d):
 c.saveState();c.setFont('ResearchTimes',8);c.setFillColor(HexColor('#4c5359'));c.drawString(.8*inch,10.62*inch,'SELF-HEALING COMPOSITES | PROFESSOR-REVIEW DRAFT');c.drawRightString(7.7*inch,.32*inch,f'Evidence package v20261116_01  |  {d.page}');c.restoreState()
pdf=O/'DRAFT_RESEARCH_PAPER.pdf';doc=SimpleDocTemplate(str(pdf),pagesize=(8.5*inch,11*inch),leftMargin=.8*inch,rightMargin=.8*inch,topMargin=.65*inch,bottomMargin=.6*inch,title=pages[0][0][1],author='Vasanth',pageCompression=1)
doc.build(story,onFirstPage=footer,onLaterPages=footer)
rd=PdfReader(pdf);assert len(rd.pages)==12,len(rd.pages)
for n,pg in enumerate(rd.pages):
 tt=pg.extract_text();assert len(tt)>400,(n,len(tt));checks.append({'page':n+1,'text_characters':len(tt)})
(O/'PDF_RENDER_RESULT.json').write_text(json.dumps({'renderer':'Bundled reportlab; installed Word/LibreOffice conversion unavailable','pages':12,'page_checks':checks,'docx_visual_rendering':'NOT_COMPLETED; Word COM export stalled, owned hidden export instances stopped','pdf_layout_visual_review':'PENDING'},indent=2))
print('PDF exported',len(rd.pages),'pages')
