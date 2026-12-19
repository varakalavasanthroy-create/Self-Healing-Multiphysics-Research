import os,sys,runpy
from pathlib import Path
O=Path(__file__).resolve().parent
os.environ['PATH']=str(O/'renderer/LibreOffice/program')+os.pathsep+os.environ['PATH']
sys.argv=['render_docx.py',str(O/'CONSOLIDATED_RESEARCH_PAPER.docx'),'--output_dir',str(O/'page_review'),'--emit_pdf']
runpy.run_path('C:/Users/Admin/.codex/plugins/cache/openai-primary-runtime/documents/26.1112.11217/skills/documents/render_docx.py',run_name='__main__')
