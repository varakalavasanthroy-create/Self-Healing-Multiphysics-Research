"""Copy only pinned, read-only source evidence; originals remain untouched."""
import shutil
from common import *
def main():
    out=HERE/'PACKAGED_SOURCES';out.mkdir(exist_ok=True);rows=[]
    paths=[C/(n+'_fields.json') for n in ['compression_s1_fkn1','compression_s2_fkn1','compression_s3_fkn1']]
    paths += [C/n for n in ['SPATIAL_PRESSURE_CONVERGENCE.csv','criteria.json','ANALYSIS_SUMMARY.json','STAGE6C_CONTACT_ADMISSION.json','SOURCE_NATIVE_MANIFEST.json','DELIVERED_MANIFEST.json','STAGE6C_EXECUTION_AUDIT.md','ADVERSE_TEST_RESULTS.json','UNIT_INVARIANCE.json','CAMPAIGN_STATUS.json','NEXT_EXECUTABLE_ACTIONS.md']]
    paths += [B/'CORRECTED_NATIVE_CONTACT_ATTEMPTS/compression_s3_fkn1/pairing.json']
    for p in paths:
        name='fine_pairing.json' if p.name=='pairing.json' else p.name
        dest=out/name
        if dest.exists() and sha(dest)!=sha(p):raise RuntimeError('Existing snapshot differs')
        if not dest.exists():shutil.copy2(p,dest)
        rows.append(dict(original_path=str(p),package_path=dest.relative_to(HERE).as_posix(),size=p.stat().st_size,sha256=sha(p)))
    save(HERE/'PACKAGED_SOURCE_MAPPING.json',rows)
    print('Copied/verified',len(rows),'source snapshots; no originals modified')
if __name__=='__main__':main()
