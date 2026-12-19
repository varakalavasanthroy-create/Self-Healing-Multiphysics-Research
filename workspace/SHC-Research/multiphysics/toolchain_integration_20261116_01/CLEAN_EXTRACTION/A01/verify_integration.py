"""Offline/read-only package replay. Never contacts Prefect,plugins or solvers."""
import json,csv,io,argparse,zipfile,xml.etree.ElementTree as ET
from pathlib import Path
from SCIENTIFIC_GATE_ENGINE.engine import sha,scoped,verify_manifest,canonical_ids
from research_workflow import workers
HERE=Path(__file__).resolve().parent
def workbook_parity():
    expected=list(csv.DictReader(io.StringIO((HERE/'FOURTEEN_STAGE_TOOL_CAPABILITY_MATRIX.csv').read_text(encoding='utf-8'))));ns={'m':'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}
    with zipfile.ZipFile(HERE/'FOURTEEN_STAGE_TOOL_CAPABILITY_MATRIX.xlsx') as z:
        strings=[]
        if 'xl/sharedStrings.xml' in z.namelist():strings=[''.join(x.itertext()) for x in ET.fromstring(z.read('xl/sharedStrings.xml')).findall('m:si',ns)]
        root=ET.fromstring(z.read('xl/worksheets/sheet1.xml'));cells={}
        for c in root.findall('.//m:sheetData/m:row/m:c',ns):
            v=c.find('m:v',ns);value=v.text if v is not None else ''
            if c.attrib.get('t')=='s':value=strings[int(value)]
            elif c.attrib.get('t')=='inlineStr':value=''.join(c.find('m:is',ns).itertext())
            cells[c.attrib['r']]=value
    count=0
    for i,row in enumerate(expected,7):
        for j,value in enumerate(row.values()):
            actual=cells.get(chr(65+j)+str(i),'')
            if j==0:
                if float(actual)!=float(value):raise ValueError('Workbook numeric ID mismatch')
            elif actual!=value:raise ValueError('Workbook/CSV mismatch at '+chr(65+j)+str(i))
            count+=1
    if len(expected)!=14:raise ValueError('Expected14 stages')
    return dict(stage_rows=14,matched_data_cells=count)
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--live-root',type=Path);args=ap.parse_args()
    manifest=HERE/'INTEGRATION_MANIFEST.json'
    if not manifest.is_file():raise FileNotFoundError('Integration package not sealed')
    records=json.loads(manifest.read_text());count=verify_manifest(HERE,records)
    snap=workers.snapshots();c=workers.verify_candidates();p=workers.registered_pressure();book=workbook_parity()
    native=workers.inspect_native();j=workers.independent_j_evidence()
    if p['outcome']!='REJECTED' or c['candidate_count']!=240 or c['CFD_admitted']!=0:raise ValueError('Unsupported campaign promotion')
    result=json.loads((HERE/'WORKFLOW_DRY_RUN_RESULT.json').read_text());run=HERE/result['run_folder'];inputs=json.loads((run/'INPUT_MANIFEST.json').read_text())
    if sha(run/'INPUT_MANIFEST.json')!=result['input_manifest_sha256']:raise ValueError('Run input manifest changed')
    for path,h in inputs['implementation_sha256'].items():
        if sha(scoped(HERE,path))!=h:raise ValueError('Run code no longer matches pinned implementation')
    live=0
    if args.live_root:
        for row in json.loads((HERE/'SCIENTIFIC_SOURCE_MANIFEST.json').read_text(encoding='utf-8')):
            if sha(scoped(args.live_root,row['workspace_relative']))!=row['sha256']:raise ValueError('Original scientific source changed')
            live+=1
    print(json.dumps(dict(integrity='PASS',package_files=count,source_snapshots=snap['verified_files'],live_originals_checked=live,workbook=book,candidate_count=240,historical_conditional_capsule_cases=c['historical_conditional_capsule_cases'],Gate6A=p['outcome'],pressure_norms=p['metrics'],downstream='Stages7..14 BLOCKED',solver_launches=0,network_requests=0,experimental_validation='NONE',scope='Integrity and deterministic replay only; no physical qualification')))
if __name__=='__main__':main()
