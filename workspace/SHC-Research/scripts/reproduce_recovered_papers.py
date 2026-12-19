"""Source-page checked numerical reproduction; no target parameter adoption."""
from contextlib import closing
import csv,json,math,sqlite3,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from shc.literature_inventory import file_hash
BASE=ROOT/'research/literature/v20261109_master_01'

def kissinger_A(beta_K_per_min,energy_J_per_mol,temperature_K,R=8.31):
    numbers=(beta_K_per_min,energy_J_per_mol,temperature_K,R)
    if any(isinstance(x,bool) or not isinstance(x,(int,float)) or not math.isfinite(x) or x<=0 for x in numbers):
        raise ValueError('Positive finite SI quantities/time-base conversion required')
    if energy_J_per_mol/(R*temperature_K)>700:raise ValueError('Exponential range exceeded; no clipped kinetic result')
    return (beta_K_per_min/60)*energy_J_per_mol*math.exp(energy_J_per_mol/(R*temperature_K))/(R*temperature_K**2)

def run():
    # D07 p4 equations4/5, p7 Table1 and p8 Table2; pages visually inspected.
    kinetic=[]
    for loading,E,rows in [(10,47590,[(5,407.3,2.19e5,.17),(10,425.,2.24e5,.32),(15,436.,2.27e5,.45),(20,446.1,2.15e5,.58)]),
                           (17.5,46730,[(5,408.5,1.59e5,.17),(10,425.3,1.70e5,.31),(15,438.1,1.64e5,.44),(20,447.7,1.59e5,.56)])]:
        for beta,T,A,k in rows:
            corrected=kissinger_A(beta,E,T)
            kinetic.append({'BGE_reported_mass_percent':loading,'beta_K_per_min':beta,'peak_temperature_K':T,
                'energy_J_per_mol':E,'printed_A_column_labeled_per_s':A,'printed_k_no_unit':k,
                'A_per_s_from_equation4_with_SI_time':corrected,'printed_A_divided_by_computed_SI_A':A/corrected,
                'A_per_min_from_same_equation':60*corrected,'status':'SOURCE_TIME_UNIT_INCONSISTENCY_REQUIRES_REVIEW'})
    (BASE/'D07_KINETIC_REPRODUCTION.json').write_text(json.dumps({'execution_id':'master14_20261109',
        'source_pdf_sha256':file_hash(BASE/'originals/D07.pdf'),'source_locations':['p4Eq4and5','p7Table1','p8Table2'],
        'source_internal_time_unit_check':'FAILED','records':kinetic,'target_transfer':'NOT_APPROVED',
        'interpretation':'Printed A numbers reproduce the per-minute input convention approximately, but the source labels A as1/s. Correcting beta toK/s yields A about60times smaller. This diagnoses a time-base inconsistency; it is not approved DCPD ROMP calibration.'},indent=2))
    values=[]
    for loading,E,dE,strength,dstrength in [(0,2.67,.03,51.6,2.7),(.5,2.63,.13,50.,1.9),(1,2.50,.21,46.1,3.1),(5,2.34,.17,40.3,2.9),(10,2.11,.33,32.6,3.7)]:
        for key,value,delta,scale in [('young_modulus',E,dE,1e9),('tensile_strength',strength,dstrength,1e6)]:
            values.append({'property_id':f'D13_TABLE1_{key}_WT{str(loading).replace(".","p")}','doc_id':'D13','f_id':'F11',
                'doi':'10.3390/app9194098','property':key,'value_si':value*scale,'unit_si':'Pa','reported_plusminus_si':delta*scale,
                'reported_capsule_loading_wt_percent':loading,'loading_basis':'Source wt% label; later prose refers to epoxy-matrix mass; not converted to volume fraction',
                'formulation':'UF-shell/DCPD-core; E51/diluent660/polyamide/DMP30/dibutyl-phthalate matrix; G2catalyst',
                'source_location':'OriginalPDFpage4Table1; formulationpage3section2.1.2','source_path':'research/literature/v20261109_master_01/originals/D13.pdf',
                'source_sha256':file_hash(BASE/'originals/D13.pdf'),'visual_table_check':'EXECUTED',
                'statistical_definition':'Published +/-; SD/SE/CI not established by Table1 alone',
                'mechanical_test_conditions':'Geometry/loading rate/measurement temperature not established in reviewed Table1; matrix cure25+/-1C for4days is a different condition',
                'evidence_type':'PUBLISHED_TABLE_SUMMARY','target_transfer':'NOT_APPROVED','scientific_status':'DIFFERENT_SHELL_AND_MATRIX_FORMULATION'})
    with (BASE/'D13_MECHANICAL_DATA.csv').open('x',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(values[0]));w.writeheader();w.writerows(values)
    with closing(sqlite3.connect(ROOT/'research/evidence_workflow/v20261108_01/research.sqlite')) as db:
        for v in values:db.execute('INSERT INTO literature_property_candidates VALUES(?,?)',(v['property_id'],json.dumps(v,ensure_ascii=False)))
        db.commit()
    (BASE/'PAPER_REPRODUCTION_RESULT.json').write_text(json.dumps({'execution_id':'master14_20261109','client_date':'2026-11-09',
        'software':sys.version,'source_code_sha256':file_hash(Path(__file__)),'published_property_candidates_added':len(values),
        'kinetic_rows_reproduced':len(kinetic),'source_time_unit_consistency':'FAILED','target_parameters_approved':0,
        'notes':'Original source failure is retained. Electrical/scratch recovery is not fracture-energy recovery; no PMMA shell substitution.'},indent=2))
    print('Added10source-page-checked property candidates; reproduced8kinetic rows; recorded source time-unit inconsistency.')

if __name__=='__main__':run()
