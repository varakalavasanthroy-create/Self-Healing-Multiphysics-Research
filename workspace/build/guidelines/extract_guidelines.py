from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).parent / 'deps'))
import fitz, json

out = Path(__file__).parent
out.mkdir(parents=True, exist_ok=True)
files = {
    'Ilegbusi_2026': Path(r'D:\Downloads\GuidelinesonthePreparationofPowerPointSlidesByPaulHassanIlegbusi2026(1).pdf'),
    'Golden_Rules': Path(r'D:\Downloads\whatcausesclimatechangepowerpointgoldenrules(1).pdf'),
    'MATLAB_reference': Path(r'D:\Downloads\MATLAB_Self_Healing_15_Stage_Original_Figures.pdf'),
}
meta = {}
for key, path in files.items():
    doc = fitz.open(path)
    text = '\n\n'.join(f'=== PAGE {i+1} ===\n{p.get_text()}' for i,p in enumerate(doc))
    (out / f'{key}_complete.txt').write_text(text, encoding='utf-8')
    pages = [0]
    if key == 'MATLAB_reference': pages += [min(3,len(doc)-1), min(14,len(doc)-1)]
    for i in pages:
        doc[i].get_pixmap(matrix=fitz.Matrix(1.3,1.3)).save(out / f'{key}_page_{i+1}.png')
    meta[key] = {'path':str(path),'pages':len(doc), 'page_size':list(doc[0].rect)}
print(json.dumps(meta,indent=2))
