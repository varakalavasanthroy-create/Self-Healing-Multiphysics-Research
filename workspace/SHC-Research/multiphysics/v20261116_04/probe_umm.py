"""Next isolated diagnostic: test native activated lists with UMM enabled.
No automatic admission, contact or production expansion follows this probe.
"""
import json,shutil
from run import HERE,solve,save,sha
def main():
 src=HERE/'HOMOGENEOUS_BENCHMARK/I_L0_A02';out=src.parent/'I_L0_UMM_A03';out.mkdir(exist_ok=False)
 for n in ['manifest.json','input.json']:shutil.copy2(src/n,out/n)
 s=(src/'crack.inp').read_text().replace('CINT,TYPE,SIFS,2','CINT,TYPE,SIFS,2\nCINT,UMM,ON').replace('CINT,TYPE,JINT','CINT,TYPE,JINT\nCINT,UMM,ON');(out/'crack.inp').write_text(s)
 d=json.loads((out/'input.json').read_text());d.update(deck_sha256=sha(out/'crack.inp'),method_variant='UMM_DIAGNOSTIC_ONLY',parent_attempt=src.name);save(out/'input.json',d);print(solve(out))
if __name__=='__main__':main()
