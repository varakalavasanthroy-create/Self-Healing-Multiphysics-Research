"""Inspect the supplied source PDFs and make a visual candidate index."""
from pathlib import Path
import csv
import hashlib
import os
import sys

import pymupdf as fitz
from PIL import Image, ImageDraw, ImageFont

OUT = Path(__file__).resolve().parents[1]
WORK = OUT.parent
ATTACHMENTS = Path(os.environ.get('USERPROFILE', str(Path.home()))) / '.codex/codex-remote-attachments/01a20a2b-7342-7c41-bb4a-77f364575790/39288FE0-808A-41A8-8E87-B268438C71D8'
def source_pdf(variable, attachment, workspace_path):
    if os.environ.get(variable):
        return Path(os.environ[variable]).resolve()
    attached = ATTACHMENTS / attachment
    return attached if attached.is_file() else WORK / workspace_path


REPORT = source_pdf('SHC_REPORT_PDF','1-MATLAB_ENGINEERING_REPORT.pdf','MATLAB_ONLY_REPORT/MATLAB_ENGINEERING_REPORT.pdf')
ATLAS = source_pdf('SHC_ATLAS_PDF','2-ti_compressed.pdf','MATLAB_IMAGE_ATLAS/ti.pdf')
INDEX = WORK / 'MATLAB_IMAGE_ATLAS/MATLAB_IMAGE_LOCATIONS.csv'
ARCHIVE = WORK / 'claude_code project (1).zip'
IMPORTED = WORK / 'SHC-Research/imports/analytical-9e20085dd0f6'
LOCAL_MODEL = WORK / 'SHC-Research/models/analytical-v1/engineering_enhancement'
RUN = WORK / 'SHC-Research/results/matlab18/09745c7a-d259-4b67-aef0-2622db4f6605'


def sha(path):
    with Path(path).open('rb') as fd:
        return hashlib.file_digest(fd, 'sha256').hexdigest()


def atlas_rows(page):
    with INDEX.open(encoding='utf-8-sig', newline='') as handle:
        return [r for r in csv.reader(handle) if r[2] == str(page)]


def contact(images, dest, columns=3, size=(510, 325)):
    rows = (len(images) + columns - 1) // columns
    sw, sh = size
    sheet = Image.new('RGB', (columns * sw, rows * sh), '#e8eef5')
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('arial.ttf', 15)
    for i, (im, label) in enumerate(images):
        left, top = i % columns * sw, i // columns * sh
        im.thumbnail((sw - 22, sh - 38), Image.Resampling.LANCZOS)
        sheet.paste(im, (left + (sw - im.width) // 2, top + 7), im if im.mode == 'RGBA' else None)
        draw.text((left + 12, top + sh - 26), label, font=font, fill='#182e48')
    sheet.save(dest)


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    qa = OUT / 'quality_checks'
    qa.mkdir(exist_ok=True)
    candidates = [2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 19, 20, 21, 22, 27, 28, 29, 30, 32, 33, 35, 48, 97, 129, 131, 133, 135, 137, 139, 162, 203, 204, 205]
    with fitz.open(REPORT) as report, fitz.open(ATLAS) as atlas:
        print('Report and atlas page counts', len(report), len(atlas))
        for source in (REPORT, ATLAS, WORK / 'MATLAB_ONLY_REPORT/MATLAB_ENGINEERING_REPORT.pdf', WORK / 'MATLAB_IMAGE_ATLAS/ti.pdf'):
            print(source.name, sha(source))
        (qa / 'engineering_report_readback.txt').write_text(''.join(f'\n## PDF page {i+1}\n' + p.get_text(sort=True) for i, p in enumerate(report)), encoding='utf-8')
        tiles = []
        for number in candidates:
            page = atlas[number - 1]
            name = Path(atlas_rows(number)[0][1]).name
            pix = page.get_pixmap(matrix=fitz.Matrix(.85, .85), alpha=False)
            tiles.append((Image.frombytes('RGB', (pix.width, pix.height), pix.samples), f'{number:03d}   {name}'))
            print(number, name, page.get_text().splitlines()[:4], [(i[2], i[3]) for i in page.get_images()])
        for start in range(0, len(tiles), 12):
            contact(tiles[start:start+12], qa / f'atlas_review_{start//12+1}.jpg')
        math = [9, 13, 14, 15, 16, 19, 20, 24, 25, 27, 30, 31, 32]
        print('Reviewed report equation groups', math)


if __name__ == '__main__':
    main()
