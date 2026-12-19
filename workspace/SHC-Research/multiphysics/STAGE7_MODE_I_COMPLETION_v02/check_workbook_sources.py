"""Read-only reconciliation of the saved XLSX against native and MATLAB JSON."""
import hashlib
import json
import math
from pathlib import Path
import xml.etree.ElementTree as ET
import zipfile

HERE=Path(__file__).resolve().parent
NS={'s':'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}

def read(name):return json.loads((HERE/name).read_text(encoding='utf-8-sig'))
def sha(path):
    with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()

def close(actual,expected,where):
    if expected is None:
        assert actual is None,(where,actual,expected)
    elif isinstance(expected,(int,float)):
        assert isinstance(actual,(int,float)) and math.isclose(actual,expected,rel_tol=2e-14,abs_tol=1e-300),(where,actual,expected)
    else:assert actual==expected,(where,actual,expected)

def main():
    path=HERE/'G01_MATLAB_MECHANICAL_COMPARISON.xlsx'
    with zipfile.ZipFile(path) as z:
        assert z.testzip() is None
        strings=[]
        if 'xl/sharedStrings.xml' in z.namelist():
            for entry in ET.fromstring(z.read('xl/sharedStrings.xml')).findall('s:si',NS):
                strings.append(''.join(node.text or '' for node in entry.findall('.//s:t',NS)))
        sheets=[]
        for i in range(1,5):
            values={};formulas={}
            root=ET.fromstring(z.read(f'xl/worksheets/sheet{i}.xml'))
            for cell in root.findall('.//s:c',NS):
                address=cell.attrib['r'];value=cell.find('s:v',NS);typ=cell.attrib.get('t')
                if typ=='inlineStr':v=''.join(n.text or '' for n in cell.findall('.//s:t',NS))
                elif value is None or value.text is None:v=None
                elif typ=='s':v=strings[int(value.text)]
                elif typ in ('str','e'):v=value.text
                elif typ=='b':v=value.text=='1'
                else:v=float(value.text)
                values[address]=v
                formula=cell.find('s:f',NS)
                if formula is not None:formulas[address]=formula.text
            sheets.append((values,formulas))
    sources={n:read(f'G01_COMPOSITE{n}_NATIVE_READBACK.json') for n in (16,64)}
    keys=['support_separation_m','max_exact_parent_face_opening_m','max_native_gauss_opening_m',
          'native_paired_secant_cohesive_energy_J','native_solid_energy_J',
          'cavity_absolute_pressure_Pa_conditional','relative_secant_work_energy_difference',
          'native_nonzero_raw_damage_elements']
    count=0
    for n,start in ((16,6),(64,11)):
        for offset,row in enumerate(sources[n]['states']):
            r=start+offset;close(sheets[1][0].get(f'B{r}'),n,f'Native states!B{r}');count+=1
            for col,key in zip('CDEFGHIJ',keys):
                close(sheets[1][0].get(f'{col}{r}'),row[key],f'Native states!{col}{r}');count+=1
    metric_keys=['max_exact_parent_face_opening_m','max_native_gauss_opening_m',
                 'native_paired_secant_cohesive_energy_J','native_solid_energy_J',
                 'cavity_absolute_pressure_Pa_conditional']
    cache_count=0;empty_cache=[]
    for r,key,scale in zip(range(9,14),metric_keys,[1e12,1e12,1,1,1]):
        x=sources[16]['states'][-1][key]*scale;y=sources[64]['states'][-1][key]*scale
        expected={'C':x,'D':y,'E':abs(x-y)/abs(y),'F':'Within 5%' if abs(x-y)/abs(y)<=.05 else 'Over 5%'}
        for col,value in expected.items():
            address=f'{col}{r}';assert address in sheets[0][1]
            actual=sheets[0][0].get(address)
            if actual is None:empty_cache.append(address)
            else:close(actual,value,'Comparison!'+address);cache_count+=1
    matlab=read('matlab/MATLAB_COMPOSITE_TRACE.json');python=read('verification/COMPOSITE_TRACE_ALGEBRA.json')
    for i,(a,b) in enumerate(zip(matlab['levels'],python['levels']),6):
        for col,value in [('B',a['child_triangles']),('C',a['max_relative_Gram_energy_operator_error']),
                          ('D',b['max_relative_Gram_energy_operator_error']),('F',a['local_trace_rank'])]:
            close(sheets[2][0].get(f'{col}{i}'),value,f'MATLAB Python!{col}{i}');count+=1
    status=read('FOURTEEN_STAGE_STATUS.json')
    for r,(n,row) in enumerate(status['stages'].items(),6):
        close(sheets[3][0].get(f'B{r}'),int(n),f'14 stages!B{r}')
        close(sheets[3][0].get(f'C{r}'),row['status'],f'14 stages!C{r}')
    assert not read('STAGE7_ADMISSION.json')['physical_Stage7_admitted']
    assert sheets[0][0]['C5']=='Calibration required'
    result={'status':'PASS_SAVED_SOURCE_RECONCILIATION','native_and_mathematical_input_cells_verified':count,
            'stage_status_rows_verified':14,'comparison_cached_formula_values_verified':cache_count,
            'comparison_missing_formula_caches':empty_cache,'physical_stage7_admitted':False,
            'original_rejection_and_limited_numerical_scope_preserved':True,
            'workbook_sha256':sha(path),'saved_zip_crc_pass':True,'native_Excel_application_used':False}
    with (HERE/'WORKBOOK_SOURCE_RECONCILIATION.json').open('x',encoding='utf8') as f:json.dump(result,f,indent=2)
    print(json.dumps(result,indent=2))

if __name__=='__main__':main()
