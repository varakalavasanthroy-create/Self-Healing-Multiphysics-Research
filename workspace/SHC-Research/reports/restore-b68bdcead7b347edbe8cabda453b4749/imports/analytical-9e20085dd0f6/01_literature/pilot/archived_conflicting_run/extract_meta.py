import fitz
import sys

files = [
    r'C:\Users\vasan\OneDrive\Desktop\self healinh\papers\pmma\1-s2.0-S0020768317305024-main.pdf',
    r'C:\Users\vasan\OneDrive\Desktop\self healinh\papers\analytical papers\015157_1_5.0160256.pdf',
    r'C:\Users\vasan\OneDrive\Desktop\self healinh\papers\experimental\s41598-019-54242-7.pdf',
    r'C:\Users\vasan\OneDrive\Desktop\self healinh\papers\simulation papers\1-s2.0-S1359835X22003803-main.pdf'
]

for f in files:
    try:
        doc = fitz.open(f)
        meta = doc.metadata
        print(f'File: {f}')
        print(f'Title: {meta.get("title", "N/A")}')
        print(f'Author: {meta.get("author", "N/A")}')
        print(f'First page text: {doc[0].get_text()[:200].replace(chr(10), " ")}')
        print("-"*40)
    except Exception as e:
        print(f'Error reading {f}: {e}')
