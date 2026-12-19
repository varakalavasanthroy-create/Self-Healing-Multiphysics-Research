import fitz
import os
import json

files = [
    r'C:\Users\vasan\OneDrive\Desktop\self healinh\papers\pmma\1-s2.0-S0020768317305024-main.pdf',
    r'C:\Users\vasan\OneDrive\Desktop\self healinh\papers\analytical papers\015157_1_5.0160256.pdf',
    r'C:\Users\vasan\OneDrive\Desktop\self healinh\papers\experimental\s41598-019-54242-7.pdf',
    r'C:\Users\vasan\OneDrive\Desktop\self healinh\papers\simulation papers\1-s2.0-S1359835X22003803-main.pdf'
]

log_content = \"# Pilot Tool Usage Log\n\nTools used:\n- fitz (PyMuPDF) version: \" + fitz.version[0] + \"\n- Python version: \" + os.sys.version + \"\n\nNotes: Extraction performed using text block processing for initial pilot stage.\n\"
with open('PILOT_TOOL_USAGE_LOG.md', 'w', encoding='utf-8') as f:
    f.write(log_content)

evidence = [\"Parameter,Value,Unit,Paper,Context,Notes\"]
conflicts = [\"Parameter,Value_A,Source_A,Value_B,Source_B,Resolution\"]

for f in files:
    try:
        doc = fitz.open(f)
        text = \"\"
        for page in doc:
            text += page.get_text() + \"\n\"
        
        fname = os.path.basename(f)
        with open(f\"extracted_{fname}.txt\", 'w', encoding='utf-8') as txtfile:
            txtfile.write(text)
            
    except Exception as e:
        print(f'Error reading {f}: {e}')
        
with open('PILOT_SCIENTIFIC_EVIDENCE.csv', 'w', encoding='utf-8') as f:
    f.write(\"\n\".join(evidence) + \"\n\")

with open('PILOT_LITERATURE_CONFLICTS.csv', 'w', encoding='utf-8') as f:
    f.write(\"\n\".join(conflicts) + \"\n\")

print(\"Extraction complete.\")
