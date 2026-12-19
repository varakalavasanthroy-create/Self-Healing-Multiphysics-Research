"""Read-only re-audit of the existing corpus and selected source properties.
Writes a versioned report/CSV, never a competing database or approved parameters.
"""
import csv,datetime,hashlib,json,sqlite3,sys,uuid,collections
from pathlib import Path
BASE=Path(__file__).resolve().parents[1];ROOT=BASE.parent
OUT=BASE/'20_evidence_audit/v20261110_01'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def load(p):return json.loads(p.read_text())
def csvwrite(name,rows):
    p=OUT/name
    with p.open('x',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def main():
    OUT.mkdir(parents=True,exist_ok=True)
    if (OUT/'EVIDENCE_GAP_REPORT.md').exists():raise FileExistsError('Version already exists')
    execution=str(uuid.uuid4());date=datetime.datetime.now(datetime.timezone.utc).isoformat()
    corpus=ROOT/'research/literature/v20261109_master_01'
    original=list(csv.DictReader((corpus/'paper_manifest_v3.csv').open(encoding='utf-8-sig')))
    inventory=[];materials=collections.Counter()
    for r in original:
        p=ROOT/r['derivative_path'];raw=p.read_text(encoding='utf-8');digest=sha(p)
        if digest!=r['derivative_sha256']:raise RuntimeError('Derivative source changed: '+r['doc_id'])
        pdf=Path(r['original_local_path']) if r['original_local_path'] else None
        exists=bool(pdf and pdf.is_file());header=exists and pdf.read_bytes()[:5]==b'%PDF-'
        materials[r['material_system_historical']]+=1
        inventory.append({'doc_id':r['doc_id'],'title':r['title'],'material_system_prior_classification':r['material_system_historical'],
          'doi_candidates':r['doi_candidates'],'derivative_path':str(p),'derivative_sha256':digest,'characters_read_for_index':len(raw),
          'pdf_path':str(pdf) if exists else '', 'pdf_sha256':sha(pdf) if exists else '',
          'pdf_header_valid':header,'historical_pdf_hash_matches':sha(pdf)==r['historical_pdf_sha256'] if exists else False,
          'review_status':'INDEX_REAUDITED_NOT_FULL_TEXT_SCIENTIFIC_APPROVAL','target_transfer':'NOT_APPROVED'})
    csvwrite('CORPUS_REAUDIT.csv',inventory)
    # Reuse the existing property IDs and conservative transfer classifications.
    old=list(csv.DictReader((ROOT/'research/literature/v20261108_corpus_01/PARAMETER_EVIDENCE_REGISTER.csv').open(encoding='utf-8-sig')))
    properties=[]
    for r in old:
        p=ROOT/r['source_path'];text=p.read_text(encoding='utf-8')
        valid_hash=sha(p)==r['source_sha256'];quote_matches=r['quote'] in text
        if not valid_hash:raise RuntimeError('Existing property source hash changed')
        properties.append({**r,'reaudit_status':'DERIVATIVE_EXCERPT_CONFIRMED_PDF_PENDING' if quote_matches else 'NEEDS_REVIEW_EXCERPT_NOT_EXACT',
            'target_prediction_approved':False})
    csvwrite('EXISTING_PROPERTY_REAUDIT.csv',properties)
    db=ROOT/'research/evidence_workflow/v20261108_01/research.sqlite'
    c=sqlite3.connect(db.resolve().as_uri()+'?mode=ro',uri=True)
    papers=[json.loads(r[0]) for r in c.execute('select data from papers')]
    facts=[json.loads(r[0]) for r in c.execute('select data from facts')]
    for p in papers:
        if sha(ROOT/p['full_text_path'])!=p['sha256']:raise RuntimeError('Pinned database source changed')
    (OUT/'EXISTING_DATABASE_READBACK.json').write_text(json.dumps({'database':str(db),'papers':papers,'facts':facts,'mode':'READ_ONLY'},indent=2))
    schema=['property_id','material_system','property','value_si','unit_si','original_value','conditions','evidence_type','uncertainty','doi','exact_location','source_path','source_sha256','status','target_transfer']
    rows=[]
    def prop(ident,mat,name,value,unit,original,conditions,kind,uncertainty,doi,location,p,status):
        rows.append(dict(zip(schema,[ident,mat,name,value,unit,original,conditions,kind,uncertainty,doi,location,str(p),sha(p),status,'NOT_APPROVED'])))
    p=corpus/'originals/D13.pdf'
    prop('WANG2019_E_NEAT_REVIEW2','E51/polyamide epoxy; UF/DCPD study','Neat-matrix elastic modulus',2.67e9,'Pa','2.67 +/-0.03 GPa','0 wt% capsule; formulation-specific; table origin/testing protocol not independently established here','PUBLISHED_TABLE_NOT_NEW_TARGET_MEASUREMENT','+/-0.03 GPa; uncertainty type not inferred','10.3390/app9194098','PDF4/14 Table1,0wt% column',p,'VERIFIED_PDF_TRANSCRIPTION_ONLY')
    prop('WANG2019_STRENGTH_NEAT_REVIEW2','E51/polyamide epoxy; UF/DCPD study','Neat-matrix tensile strength',51.6e6,'Pa','51.6 +/-2.7 MPa','0 wt% capsule; strength is not fracture energy','PUBLISHED_TABLE_NOT_NEW_TARGET_MEASUREMENT','+/-2.7MPa; type not established','10.3390/app9194098','PDF4/14 Table1,0wt% column',p,'VERIFIED_PDF_TRANSCRIPTION_ONLY')
    p=ROOT/'research/evidence_workflow/v20261108_01/sources/stajcic2025.pdf'
    prop('STAJCIC2025_G1_LOADING_REVIEW2','PMMA CM205 coaxial fibres; DMF:DCPD core','Reported GrubbsG1 loading in shell',.05,'1','5 wt%','Electrospun fibre formulation; not spherical capsule; denominator reported as PMMA shell','REPORTED_PREPARATION','NOT_REPORTED','10.3390/coatings15060727','PDF3/11 section2.1',p,'VERIFIED_PDF_TRANSCRIPTION_ONLY')
    prop('STAJCIC2025_CORE_DCPD_FRACTION_REVIEW2','PMMA coaxial fibres; DMF:DCPD90:10','DCPD preparation volume fraction',.10,'1','DMF:DCPD90:10 v/v','Solvent-rich core; not neat DCPD','DERIVED_FROM_REPORTED_PREPARATION','NOT_REPORTED','10.3390/coatings15060727','PDF3/11 section2.1',p,'VERIFIED_PDF_TRANSCRIPTION_ONLY')
    p=ROOT/'research/evidence_workflow/v20261108_01/sources/madbouly2025.xml'
    prop('MADBOULY2025_VISCOSITY_REVIEW2','Sigma-Aldrich DCPD, bulk GrubbsG2 study','Reported uncured viscosity',.001,'Pa s','1.0 mPa s','20degC; Materials paragraph reports property; no independent viscosity experiment established','REPORTED_MATERIAL_PROPERTY','NOT_REPORTED','10.1021/acsomega.5c09864','XML Experimental Section / Materials and Sample Preparation / paragraph1',p,'VERIFIED_XML_TRANSCRIPTION_ONLY')
    prop('MADBOULY2025_DENSITY_REVIEW2','Sigma-Aldrich DCPD, bulk GrubbsG2 study','Density implied by reported specific gravity',970,'kg/m3','0.97 g/cm3','25degC; source uses specific-gravity wording with density units; grade/isomer details need review','DERIVED_FROM_REPORTED_MATERIAL_PROPERTY','NOT_REPORTED','10.1021/acsomega.5c09864','XML Materials and Sample Preparation / paragraph1',p,'NEEDS_REVIEW_SOURCE_WORDING')
    prop('MADBOULY2025_GEL_REVIEW2','DCPD /0.04wt% GrubbsG2','Operational modulus-crossover time',1182,'s','approximately19.7min','55degC;1rad/s; Gprime/Gdoubleprime crossover, not universal conversion threshold','DERIVED_FROM_REPORTED_RHEOLOGY','Approximate; no numeric uncertainty inferred','10.1021/acsomega.5c09864','XML Results and Discussion / Real-Time Curing Kinetics of DCPD / Figure1 discussion',p,'VERIFIED_XML_TRANSCRIPTION_ONLY')
    assert .001==1e-3 and 19.7*60==1182 and .97*1000==970
    csvwrite('SOURCE_PROPERTY_CANDIDATES.csv',rows)
    gaps=[]
    for family,required,available,missing,scope in [
      ('Shell','E,nu,strength distribution,fracture energy,thickness effects','D27 PMMA/n-octadecane fitted modulus; D31 UF/DCPD mechanics','Target PMMA/DCPD failure population and calibrated crack-triggered law','Elastic mechanism comparator only'),
      ('Matrix','Epoxy grade/cure; GIc/GIIc/GIIIc; cohesive strength/energy','D13 formulation-specific elastic/strength table; D21 UF/DCPD fracture methods','Matched target fracture resistance and rate/temperature conditions','Do not infer fracture energy from tensile strength'),
      ('Interface','Matrix-shell adhesion; normal/shear traction; mixed-mode damage energy','Cohesive model papers D24/D35; different-system mechanism observations','Matched PMMA/target epoxy interface measurements','Candidate law only; approval required'),
      ('Transport','Density,viscosity,surface tension,wall contact angle','Existing assumed fixture; published bulk DCPD property comparison','Actual grade/isomers; epoxy/PMMA dynamic wetting; release-opening evidence','Prescribed-opening CFD remains independently executable'),
      ('Curing','Approved catalyst generation/loading/location;conversion kinetics;gel/rheology','Bulk DCPD/G2 study; solvent-rich PMMA/G1 fibres; D07 non-ROMP epoxy kinetics','Joint target formulation and independent conversion/rheology validation','Do not combine constants from incompatible formulations'),
      ('Recovery','Virgin/damaged/healed E,strength,fracture resistance and adhesion','D21 other-shell fracture testing; D34 dissimilar laminate interface; new PMMA/epoxy-mercaptan lead','Compatible healed-region law and matched specimens','Filled crack volume is not recovered strength')]:
        gaps.append({'family':family,'required':required,'available':available,'missing':missing,'allowed_scope':scope,'status':'BLOCKED_TARGET_PREDICTION','approval':'REQUIRED_BEFORE_TARGET_MODEL_EXECUTION'})
    csvwrite('EVIDENCE_GAP_MATRIX.csv',gaps)
    urls=[('Peng2020','10.1021/acs.langmuir.0c00399','https://pubmed.ncbi.nlm.nih.gov/32340458/','METADATA_VERIFIED_ORIGINAL_PDF_NOT_RECOVERED'),
      ('Ahangaran2019','10.1016/j.polymertesting.2018.11.041','https://research.rug.nl/en/publications/development-of-self-healing-epoxy-composites-via-incorporation-of/','AUTHOR_REPOSITORY_ABSTRACT_CHECKED_PDF_403'),
      ('Ahangaran2018_micromechanics','UNVERIFIED_IN_THIS_INCREMENT','https://www.sciencedirect.com/science/article/pii/S0142941817311935','PUBLISHER_METADATA_LEAD_FULLTEXT_403')]
    csvwrite('ADDITIONAL_SEARCH_LOG.csv',[{'paper':a,'doi':b,'url':u,'access_status':s,'reason':'Resolve PMMA-specific shell and recovery evidence; no target property auto-adoption'} for a,b,u,s in urls])
    count=sum(bool(r['pdf_path']) for r in inventory)
    summary={'execution_id':execution,'date_utc':date,'python':sys.version,'corpus_records':len(inventory),
      'derivatives_hash_verified':len(inventory),'corpus_pdf_bytes_present':count,
      'pdf_historical_hash_matches':sum(r['historical_pdf_hash_matches'] for r in inventory),
      'database_papers_reverified':len(papers),'database_facts_read':len(facts),'new_source_candidates':len(rows),
      'all_39_full_original_pdfs_reviewed':False,'new_target_parameters_approved':0,
      'independent_visual_pages_checked':['D13 PDF4 Table1','Stajcic PDF3 section2.1'],
      'existing_database_modified':False,'competing_database_created':False,'parameter_values_changed':False}
    (OUT/'EXECUTION.json').write_text(json.dumps(summary,indent=2))
    report=f'''# Material evidence-gap report

Execution {execution}; UTC {date}; Python {sys.version.split()[0]}. Existing workspace and database retained. Status: **source audit EXECUTED; target calibration BLOCKED; prescribed-opening CFD DEMONSTRATION continues independently**.

## Actual corpus and review coverage

The existing manifest contains {len(inventory)} publication records. All39 local text derivatives were read for indexing and their hashes reverified. {count} records have recovered PDF bytes; {summary['pdf_historical_hash_matches']} match the historical PDF hashes. This does not mean39 complete original PDFs have been scientifically reviewed. Existing per-paper model drafts remain NEEDS_REVIEW. The collection includes concrete, elastomer, laminate and other-shell studies; it is not39 measurements of one PMMA/DCPD/epoxy formulation.

The existing evidence-workflow database was opened read-only: {len(papers)} source papers and {len(facts)} facts, with all pinned source hashes rechecked. No competing database or silently approved parameter record was created. See CORPUS_REAUDIT.csv and EXISTING_DATABASE_READBACK.json.

## Properties checked and transfer limits

- D27/Peng2020 concerns PMMA containing n-octadecane. Its local derivative reports fitted shell modulus3.12+/-0.32GPa under short microcompression at22degC. The representative2.38um shell is not a joint population with the40.28um diameter group. The70MPa yield input was adopted, not a measured rupture distribution. Original-PDF visual verification remains pending. Existing IDs and this limitation are preserved in EXISTING_PROPERTY_REAUDIT.csv.
- D13/Wang2019 PDF4 Table1 was rendered and visually checked. At0wt% capsules it reports E2.67+/-0.03GPa and tensile strength51.6+/-2.7MPa. The source is a different epoxy/UF system, and the uncertainty type and underlying table measurement provenance are not inferred. Scratch/electrical repair is not fracture-energy recovery.
- Stajcic2025 PDF3 was rendered and checked. It uses PMMA CM205 coaxial fibres,5wt% first-generation Grubbs catalyst in the shell and DMF:DCPD90:10 core. This is solvent-rich fibre chemistry, not a spherical capsule filled with neat DCPD. No catalyst identity/loading is approved for the target.
- The existing Madbouly2025 original XML was inspected at its experimental and rheology sections. It reports DCPD viscosity1mPa s at20degC, distinct from the current4mPa s demonstration fixture. Neither value is silently selected for the target. Its approximately19.7min modulus crossover at55degC and0.04wt% G2 converts to1182s; it is not a universal gel time or a complete conversion law. Bulk postcure mechanics cannot supply a crack-wall adhesion or healed cohesive law.
- The prior D07 kinetic reproduction flags an approximately60-fold time-unit discrepancy and concerns an epoxy/BGE system, not DCPD ROMP. It remains unsuitable as automatic target kinetics.

SOURCE_PROPERTY_CANDIDATES.csv retains units, conditions, exact PDF/XML locations, source hashes, uncertainty and evidence type for7 checked candidates. EVIDENCE_GAP_MATRIX.csv covers all six requested property families. None is promoted to a target calibration.

## Additional primary literature

Ahangaran et al.2019, DOI10.1016/j.polymertesting.2018.11.041, studies PMMA-shell epoxy/mercaptan healing. Publisher/author-repository metadata and abstract were checked. The linked repository PDF returned403; full-text and exact property tables were not reviewed or downloaded. The system is a useful PMMA comparator but is chemically different from DCPD ROMP. Its abstract recovery claim is not imported as a target material law. A related PMMA micromechanics paper was recorded as a lead with unavailable full text. ADDITIONAL_SEARCH_LOG.csv records these limits. No paywall/access control was bypassed.

No Zotero, PaperQA2, Docling or OpenAlex MCP tool is exposed in this active session. Existing extracted sources, the local evidence database and legitimate primary-source web pages were used. No application was reinstalled merely to increase tool count.

## Model decision and independent Fluent execution

There is currently no defensible complete target rupture/cure/recovery calibration package to submit for approval. These three physical predictions remain BLOCKED. Any future proposal must specify one joint material formulation, compatible measured parameters and an independent validation dataset before execution.

The finite-inventory prescribed-opening Fluent calculation remains independently executable. CFD01_L1_A02 is controlled by Prefect diagnostic d474552b-fb2e-44c7-8c3a-2a255185bc13; its status must be read from ../../14_numerical_verification/isolated_time_20261110_01/RESULT.json, not inferred from this report. The original CFD01_L0_A07 resolution failure is preserved. The ongoing same-mesh time comparison can diagnose numerical sensitivity; it does not establish physical validation. Subsequent zigzag/curved/random runs depend on numerical adequacy of the straight benchmark, not on obtaining a rupture or cure law. No downstream case is marked completed before actual solve, conservation and saved-state evidence exist.

## Reproducibility

Run scripts/audit_material_evidence.py only with a new output version; it refuses overwriting this report. Originals, existing property IDs, database facts and successful simulations remain unchanged. All outputs in this increment are reports/CSVs/receipts and source-page renderings. No material value or governing equation was changed.
'''
    (OUT/'EVIDENCE_GAP_REPORT.md').write_text(report,encoding='utf-8')
    print(json.dumps(summary,indent=2))
if __name__=='__main__':main()
