"""Deterministic RIS interchange for the installed Zotero application.

Exports only; it never writes Zotero's live SQLite database or claims a live
library sync. Import the generated file with Zotero File > Import.
"""
from __future__ import annotations
import argparse
import json
from pathlib import Path
import re


def clean(value):
    if not isinstance(value, str) or not value.strip() or '\n' in value or '\r' in value:
        raise ValueError('RIS field must be a nonempty single-line string')
    return value.strip()


def to_ris(papers):
    if not isinstance(papers, list) or not papers:
        raise ValueError('Nonempty paper list required')
    blocks, seen = [], set()
    for paper in papers:
        doi = clean(paper['doi']).removeprefix('https://doi.org/').lower()
        if not re.fullmatch(r'10\.\d{4,9}/\S+', doi):
            raise ValueError('Valid DOI required')
        if doi in seen: raise ValueError('Duplicate DOI')
        seen.add(doi)
        authors = paper['authors']
        if not isinstance(authors, list) or not authors: raise ValueError('Author list required')
        year = paper['year']
        if type(year) is not int or not 1600 <= year <= 2200: raise ValueError('Publication year required')
        fields = [('TY', 'JOUR'), ('TI', clean(paper['title']))]
        fields += [('AU', clean(author)) for author in authors]
        fields += [('PY', str(year)), ('DO', doi), ('UR', 'https://doi.org/'+doi)]
        for key, tag in [('journal', 'JO'), ('volume', 'VL'), ('issue', 'IS'), ('pages', 'SP')]:
            if paper.get(key): fields.append((tag, clean(str(paper[key]))))
        # Evidence identity is traceable in Zotero's import notes; no attachment
        # permissions, PDF licences or target-material applicability are inferred.
        if paper.get('paper_id'): fields.append(('N1', 'SHC evidence identity: '+clean(paper['paper_id'])))
        blocks.append('\n'.join(tag+'  - '+value for tag, value in fields)+'\nER  -\n')
    return '\n'.join(blocks)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('papers_json')
    parser.add_argument('output_ris')
    args = parser.parse_args()
    target = Path(args.output_ris)
    if target.exists(): raise SystemExit('Refusing to overwrite an export')
    target.write_text(to_ris(json.loads(Path(args.papers_json).read_text(encoding='utf-8'))), encoding='utf-8')
    print(json.dumps({'status': 'RIS_EXPORTED_ZOTERO_IMPORT_REQUIRED', 'path': str(target)}))


if __name__ == '__main__': main()
