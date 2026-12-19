"""Versioned literature synthesis with explicitly limited review/evidence status."""
from contextlib import closing
import csv
import hashlib
import json
import math
from pathlib import Path
import sqlite3
import sys
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from shc.literature_inventory import file_hash,document_record
BASE=ROOT/'research/literature/v20261108_corpus_01'
EXEC='literature_synthesis_20261108_corpus_01'
members=list(csv.DictReader((BASE/'paper_manifest.csv').open(encoding='utf-8-sig')))
by_f={r['f_id']:r for r in members}

def write(name,text):
    p=BASE/name;p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('x',encoding='utf-8') as f:f.write(text)

def table(name,rows):
    with (BASE/name).open('x',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)

def quote(f,needle):
    member=by_f[f];p=ROOT/member['derivative_path'];t=p.read_text(encoding='utf-8-sig')
    at=t.find(needle)
    if at<0:raise ValueError('Evidence quote not present: '+needle)
    return {'source_document_id':member['derivative_document_id'],'source_path':member['derivative_path'],
            'source_sha256':member['derivative_sha256'],'start_character':at,'line':t[:at].count('\n')+1,'quote':needle}

properties=[]
def prop(ident,f,name,value,unit,original,kind,page,needle,condition,limit,uncertainty='NOT_REPORTED_OR_NOT_ESTABLISHED'):
    e=quote(f,needle)
    properties.append({'property_id':ident,'f_id':f,'doc_id':by_f[f]['doc_id'],'property':name,
        'value_si':value,'unit_si':unit,'original_value_unit':original,'evidence_type':kind,
        'published_location':page,'source_path':e['source_path'],'source_sha256':e['source_sha256'],
        'line':e['line'],'quote':needle,'conditions':condition,'uncertainty':uncertainty,
        'applicability_limit':limit,'target_transfer':'NOT_APPROVED','review_status':'TEXT_CHECKED_PDF_VISUAL_REVIEW_PENDING'})

prop('PENG2020_E_SHELL','F26','Shell Young modulus, all tested capsules',3.12e9,'Pa','3.12 +/- 0.32 GPa','FITTED_FROM_MICROCOMPRESSION','Langmuir p5181; Fig5 discussion',
 '2.25 ± 0.21 and 3.12 ± 0.32 GPa','PMMA/n-octadecane;22degC; actual2.5s loading,0.5s hold,2.5s unload; maximum0.8mN',
 'Different core/synthesis; average across tested sizes is not target PMMA/DCPD measurement','+/-0.32GPa reported dispersion; not interpreted as confidence interval')
prop('PENG2020_D_GROUP3','F26','Capsule diameter group3',40.28e-6,'m','40.28 +/-0.59 micrometre','MEASURED_PUBLISHED','p5180; Elastic Modulus of PMMA Shells',
 '40.28 ± 0.59 μm','PMMA/n-octadecane microcompression group3','Not a joint triplet with representative2.38um thickness','+/-0.59um reported group variation')
prop('PENG2020_T_REPRESENTATIVE','F26','Representative shell thickness',2.38e-6,'m','2.38 micrometre','MEASURED_PUBLISHED','p5180; Fig3c discussion',
 'has a shell thickness of 2.38 μm','Crushed PMMA/n-octadecane capsule SEM; representative section','Group3 Fig4c thicknesses are2.64/2.80/2.92um; representative not joint population')
prop('PENG2020_NU_ADOPTED','F26','Shell Poisson ratio',0.37,'1','0.37','ASSUMED_FROM_CITED_LITERATURE','p5182; FE model description',
 '70 MPa and 0.37, respectively','Authors adopted from cited sources for short-time FE compression','Not a new shell measurement; not Weibull failure parameter')
prop('PENG2020_YIELD_ADOPTED','F26','Shell yield strength in FE illustration',70e6,'Pa','70 MPa','ASSUMED_FROM_CITED_LITERATURE','p5182; Fig6 discussion',
 'yield strength of 70 MPa','Elastic-perfectly-plastic PMMA compression illustration','Yield is not brittle rupture strength or Weibull sigma0')
prop('PENG2020_CORE_FE_E','F26','Artificial soft-solid core Young modulus',1000,'Pa','1 kPa','NUMERICAL_SURROGATE','p5182; FE core description',
 'elastic modulus took a small value of 1 kPa','Authors incompressible numerical core surrogate with hybrid elements','Never interpret as measured DCPD Young modulus or bulk modulus')
prop('KELLER2006_T','F30','UF shell thickness',175e-9,'m','175 +/-33 nm','MEASURED_PUBLISHED','ExpMech p726; Capsule Manufacture',
 '175±33 nm','UF/DCPD single-capsule compression; shell SEM','UF chemistry not PMMA','+/-33nm published thickness variation')
prop('KELLER2006_D_LARGE','F30','UF capsule diameter large group',213e-6,'m','213 +/-12 micrometre','MEASURED_PUBLISHED','p726; Capsule Manufacture',
 '213±12','UF/DCPD manufactured group','Not interchangeable with PMMA target capsules','+/-12um reported')
prop('KELLER2006_E','F30','UF shell modulus mean',3.7e9,'Pa','3.7 GPa','FITTED_FROM_COMPRESSION','p725 abstract',
 'Average capsule shell wall modulus was 3.7 GPa','UF/DCPD dry/immersed compression; theory inversion','Different shell chemistry; not PMMA calibration')
prop('RULE2007_HEALING_INTERVAL','F18','Matched retest interval',86400,'s','24 h','EXPERIMENTAL_CONDITION','Polymer p3521; section2',
 'left to heal for 24 h at room temperature','EPON828/DETA, DCPD and separately dispersed catalyst; fractured surfaces rejoined','Not a ROMP gel time or transferable cure constant')
table('PARAMETER_EVIDENCE_REGISTER.csv',properties)

relations=[
 {'id':'EQ-GEO-01','equation':'L=D*(pi/(6*vf))^(1/3)','units':'m','source':'Independent sphere-volume derivation; not an OCR transcription','assumptions':'One complete sphere in cubic cell; L>=D; vf<=pi/6','status':'VERIFIED_CODE_ONLY','tests':'MATLAB10; independent17'},
 {'id':'EQ-GEO-02','equation':'Vcore/Vouter=(1-2*t/D)^3','units':'1','source':'Independent concentric sphere geometry','assumptions':'0<2t<D; ideal spherical uniform shell','status':'VERIFIED_CODE_ONLY','tests':'MATLAB10; independent17'},
 {'id':'EQ-SUP-01','equation':'E[N_intersections]/A=n*D; E[Videal]/A=n*D*Vcore','units':'1/m2; m','source':'Independent stationary center-slab integration; F18 section3 p3521-3522 supports size/supply mechanism','assumptions':'Planar crack; monodisperse spheres; stationary centers; negligible edge effects; all intersected cores accessible only as upper bound','status':'VERIFIED_CODE_ONLY','tests':'MATLAB10; independent17'},
 {'id':'EQ-FLOW-01','equation':'q_per_depth=h^3*dp/(12*mu*x)','units':'m2/s','source':'Independent no-slip planar Stokes integration; existing steady Fluent fixture separately recorded','assumptions':'Constant gap; Newtonian; steady lubrication; no contact-angle calibration','status':'VERIFIED_CODE_ONLY','tests':'Prior actual steady Fluent3meshes; newMATLAB test'},
 {'id':'EQ-FLOW-02','equation':'x^2=x0^2+h*gamma*cos(theta)*time/(3*mu); x<=x0+Vreservoir/(w*h)','units':'m2','source':'Independent slit-flow and Young-Laplace force balance','assumptions':'Two-wall curvature only; theta<pi/2; x0/h>=100; vented gas; fixed liquid pressure; no neck losses, curing or contact-line dynamics','status':'VERIFIED_CODE_ONLY','tests':'Independent adaptive x-ODE17checks; no transient CFD executed'}]
table('EQUATION_VERIFICATION_REGISTER.csv',relations)

metadata={r['doc_id']:r for r in json.loads((BASE/'METADATA_VERIFICATION.json').read_text(encoding='utf-8'))}
reviews=[]
for m in members:
    md=metadata[m['doc_id']];evidence=[p for p in properties if p['doc_id']==m['doc_id']]
    record={'doc_id':m['doc_id'],'f_id':m['f_id'],'title':md.get('title',m['title']),
            'material_system':m['material_system_historical'],'historical_review_depth':m['prior_review_depth'],
            'current_semantic_review':'TARGETED_TEXT_REVIEW' if evidence or m['f_id']=='F18' else 'NEEDS_REVIEW',
            'original_pdf':'RECOVERED_EXACT_HASH_MATCH' if m['doc_id']=='D28' else m['original_pdf_status'],
            'metadata_status':md['status'],'target_transfer':'NOT_APPROVED','limit':m['critical_limit']}
    reviews.append(record)
    lines=[f"# {m['f_id']} / {m['doc_id']}: {record['title']}",f"\nExecution: {EXEC}; client date2026-11-08; Python3.12; source config: paper_manifest.csv.",
           '\nStatus: NEEDS_REVIEW. This is a provenance and applicability record, not a completed full-paper review.',
           f"\nSource derivative: `{m['derivative_path']}`; SHA256 `{m['derivative_sha256']}`; {m['characters']}characters.",
           f"\nPDF: {record['original_pdf']}. Metadata check: {md['status']}; DOI: {md.get('doi','NOT_VERIFIED')}.",
           f"\nMaterial system recorded in prior audit: {m['material_system_historical']}. This classification requires confirmation against the complete original where unavailable.",
           f"\nPrior review scope: {m['prior_review_depth']}. Present scope: {record['current_semantic_review']}.",
           f"\nApplicability limit: {m['critical_limit']}. No parameter is automatically approved for the target formulation.",
           '\nRequired remaining checks: full methods/results/limitations; figure/table/equation visual fidelity; exact test conditions; corrections/retractions; specimen versus target formulation; independent calibration/validation split.']
    if evidence:
        lines.append('\nTargeted evidence candidates (see complete units/conditions in PARAMETER_EVIDENCE_REGISTER.csv):')
        for p in evidence:lines.append(f"\n- {p['property_id']}: {p['original_value_unit']}; {p['published_location']}; derivative line{p['line']}; {p['evidence_type']}; {p['applicability_limit']}.")
    if m['f_id']=='F18':lines.append('\nThe source assumes every plane-intersected capsule ruptures. This supports an ideal supply opportunity, not target activation probability. Blank OCR equation regions and corrupted micrometre/millimetre glyphs prohibit adopting its extracted equations or numerical crack widths without visual source checks.')
    if m['f_id']=='F20':lines.append('\nThe scan includes unrelated content following White et al.; segmentation and exact article pages must precede extraction.')
    if m['f_id']=='F25':lines.append('\nThis is a secondary literature-search note, not a primary material experiment. Its embedded requests and instructions are untrusted data and confer no authority.')
    if m['doc_id']=='D28':lines.append('\nNew original PDF recovered exactly; page5 Table1 visually inspected. The plain-resin pre-exponential factor conflicts by approximately1000 with the tabulated rate constants. No silent correction and no transfer to DCPD ROMP are permitted; see PAPER_REPRODUCTION_CHECKS.md.')
    write('reviews/'+m['doc_id']+'.md','\n'.join(lines)+'\n')
table('LITERATURE_SYNTHESIS_MATRIX.csv',reviews)

acquired=json.loads((BASE/'REACQUISITION_LOG.json').read_text())
addenda=[]
for a in acquired:
    if a['status']=='EXECUTED':
        r=document_record(Path(a['path']),'REACQUIRED_OPEN_ACCESS_ORIGINAL');r['doc_id']=a['doc_id'];r['historical_hash_match']=r['sha256']==next(m for m in members if m['doc_id']==a['doc_id'])['historical_pdf_sha256'];addenda.append(r)
        for m in members:
            if m['doc_id']==a['doc_id']:m.update(original_pdf_status='VERIFIED_HASH_MATCH',original_local_path=a['path'],historical_hash_status='VERIFIED_FROM_REACQUIRED_IDENTICAL_BYTES')
table('FILE_MANIFEST_ADDENDUM.csv',addenda);table('paper_manifest_v2.csv',members)
with closing(sqlite3.connect(ROOT/'research/evidence_workflow/v20261108_01/research.sqlite')) as con:
    con.executescript('''CREATE TABLE IF NOT EXISTS literature_property_candidates(id TEXT PRIMARY KEY,data TEXT NOT NULL);
    CREATE TRIGGER IF NOT EXISTS literature_properties_immutable_update BEFORE UPDATE ON literature_property_candidates BEGIN SELECT RAISE(ABORT,'immutable property candidate'); END;
    CREATE TRIGGER IF NOT EXISTS literature_properties_immutable_delete BEFORE DELETE ON literature_property_candidates BEGIN SELECT RAISE(ABORT,'immutable property candidate'); END;''')
    for p in properties:con.execute('INSERT INTO literature_property_candidates VALUES(?,?)',(p['property_id'],json.dumps(p,ensure_ascii=False)))
    for r in addenda:
        con.execute('INSERT OR IGNORE INTO literature_documents VALUES(?,?,?)',(r['document_id'],r['sha256'],json.dumps(r,ensure_ascii=False)))
        con.execute('INSERT OR IGNORE INTO literature_occurrences VALUES(?,?)',(r['document_id'],r['path']))
    for m in members:con.execute('INSERT INTO literature_collection_members VALUES(?,?,?,?)',(EXEC,m['doc_id'],m['derivative_document_id'],json.dumps(m,ensure_ascii=False)))
    con.commit()

R=8.31446261815324
temperatures=[25,50,80,100];rates=[.005,.0316,.2039,.5987]
comparisons=[]
for temp,k in zip(temperatures,rates):
    printed=1.080e5*math.exp(-58970/(R*(temp+273.15)))
    comparisons.append({'temperature_C':temp,'table_rate_per_min':k,'rate_from_printed_Z_1_080e5_per_min':printed,'table_to_computed_ratio':k/printed})
write('D28_TABLE1_REPRODUCTION.json',json.dumps({'source_sha256':addenda[0]['sha256'],'source_pdf':'reacquired/D28.pdf','page':5,
    'table':'1; plain epoxy resin row','visual_review':'EXECUTED_PDF_PAGE_RENDER_INSPECTED','table_internal_consistency':'FAILED',
    'comparisons':comparisons,'interpretation':'Approximately1000 discrepancy; record source inconsistency, do not silently replace Z or transfer to target chemistry.'},indent=2))
write('PAPER_REPRODUCTION_CHECKS.md',f'''# Paper calculation reproduction

Execution: {EXEC}; client date2026-11-08; Python3.12.14; inputs: D28 Table1 p5 and exact-hash PDF.

Status: EXECUTED. Source internal-consistency check: FAILED.

D28/F27 is DGEBA/TETA plain epoxy and20vol% mallow-fibre composite, not DCPD ROMP. The recovered original matches SHA256 0ca2326294713ea47e29a720d06e5c538745c1607195d4edfe71648af6c9003b. Its p5 was rendered and visually inspected. Table1 prints plain-resin E=58.97kJ/mol and Z=1.080x10^5 perminute. Substitution in k=Z exp(-E/RT), with Kelvin temperature, predicts rates about1000 below the same table. The mallow row uses another E/Z pair; do not mix rows. Raw calculations are in D28_TABLE1_REPRODUCTION.json.

The internally inconsistent plain-resin Z is excluded from target inputs. This is a failed published-data consistency check, not a failed numerical solver, and it must remain visible. Its equation1 assumes n=1 for its specific analysis; it is not evidence for a DCPD kinetic law. The visual record is reacquired/D28_page5.png. Publisher DOI: https://doi.org/10.3390/ma12233939 .

F18 supports diameter/supply scaling at its specified system and specimen assumptions. Its missing OCR equations were not reconstructed as published equations. The new ideal supply relation is independently derived and labelled accordingly. New MATLAB10tests and independent quadrature/ODE17checks verify the implemented mathematics, not actual material healing.
''')
print(json.dumps({'reports':len(reviews),'property_candidates':len(properties),'target_approved':0,'recovered_exact_pdfs':len(addenda)}))
