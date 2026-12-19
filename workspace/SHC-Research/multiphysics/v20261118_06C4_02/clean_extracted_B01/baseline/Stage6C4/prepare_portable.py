"""Small source-bound historical fixtures, never raw private configuration."""
from common import *
import shutil
def main():
 dest=HERE/'baseline/Stage6C3';dest.mkdir(parents=True,exist_ok=False)
 for n in ['MATH_DERIVATION.md','STAGE6C3_CONTACT_ADMISSION.json','SPATIAL_PRESSURE_COMPARISON.csv','PROJECTION_DIAGNOSTICS.json','CONTACT_FORCE_ACCOUNTING.csv','FIELD_ANALYSIS_SUMMARY.json','DIAGNOSTIC_PLAN.json']:
  shutil.copyfile(PRIOR/n,dest/n)
 (dest/'native_exports').mkdir()
 for m in load(PRIOR/'NATIVE_EXPORT_MANIFEST.json'):shutil.copyfile(PRIOR/m['path'],dest/'native_exports'/pathlib.Path(m['path']).name)
 print('Portable historical fixtures copied with original hashes, without private configurations or database.')
if __name__=='__main__':main()
