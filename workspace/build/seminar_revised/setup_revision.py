from pathlib import Path
import shutil, hashlib, json
import pymupdf

ROOT=Path(__file__).resolve().parents[2]
B=ROOT/'build'/'seminar_revised';old=ROOT/'build'/'seminar'
O=ROOT/'output'/'seminar_revised';backup=O/'Original_Backup';backup.mkdir(exist_ok=True)
original=ROOT/'output'/'seminar'
hashes={}
for suffix in ['pptx','pdf']:
    f=original/f'Self_Healing_Composite_Seminar_8_Slides.{suffix}'
    shutil.copy2(f,backup/f.name);hashes[f.name]=hashlib.sha256(f.read_bytes()).hexdigest()
doc=pymupdf.open(original/'Self_Healing_Composite_Seminar_8_Slides.pdf')
(B/'original_deck_text.txt').write_text('\n\n'.join(f'SLIDE {i+1}\n'+p.get_text() for i,p in enumerate(doc)),encoding='utf-8')
(B/'original_backup_hashes.json').write_text(json.dumps(hashes,indent=2))
shutil.copy2(old/'build_deck.mjs',backup/'Original_generation_source.mjs')
prep=(old/'prepare_pptx.py').read_text(encoding='utf-8').replace("BUILD=ROOT/'build'/'seminar'","BUILD=ROOT/'build'/'seminar_revised'")
prep=prep.replace("{'val':'1500'}","{'val':'2200'}")
prep=prep.replace("if nm in ['Aim','Method','Findings']:","if nm in ['Aim','Method','Findings','Problem','Objectives'] or nm.startswith('Scope'):")
(B/'prepare_pptx.py').write_text(prep,encoding='utf-8')
ps=(old/'export_powerpoint.ps1').read_text(encoding='utf-8').replace('Self_Healing_Composite_Seminar_8_Slides.pdf','Self_Healing_Composite_Seminar_Revised.pdf')
(B/'export_powerpoint.ps1').write_text(ps,encoding='utf-8-sig')
fin=(old/'finalize.mjs').read_text(encoding='utf-8')
fin=fin.replace('build/seminar/validated_final_v3','build/seminar_revised/validated_final')
fin=fin.replace('build/seminar/typography_prepared.pptx','build/seminar_revised/typography_prepared.pptx')
fin=fin.replace('Self_Healing_Composite_Seminar_8_Slides.pptx','Self_Healing_Composite_Seminar_Revised.pptx')
fin=fin.replace('explicitTotalSlideCount:8','explicitTotalSlideCount:9')
fin=fin.replace('build/seminar/final_validation_v3.json','build/seminar_revised/final_validation.json')
(B/'finalize.mjs').write_text(fin,encoding='utf-8')
print('Originals backed up unchanged; revision preparation and export scripts ready.')
