"""One guarded all-node/all-contour listing diagnostic; no physics admission."""
import json,shutil
from run import HERE,solve,save,sha

def main():
    src=HERE/'HOMOGENEOUS_BENCHMARK/I_L0_A02'
    out=src.parent/'I_L0_ALL_A04'
    out.mkdir(exist_ok=False)
    for name in ['manifest.json','input.json']:
        shutil.copy2(src/name,out/name)
    deck=(src/'crack.inp').read_text()
    before='/GOPR\n/OUTPUT,domains_before,txt\nCINT,LIST,1,ELEM\nCINT,LIST,2,ELEM\n/OUTPUT\n'
    after='/GOPR\n/OUTPUT,domains_after,txt\nCINT,LIST,1,ELEM\nCINT,LIST,2,ELEM\n/OUTPUT\n'
    deck=deck.replace('\nSOLVE\n','\n'+before+'SOLVE\n'+after,1)
    (out/'crack.inp').write_text(deck)
    data=json.loads((out/'input.json').read_text())
    data.update(deck_sha256=sha(out/'crack.inp'),method_variant='ALL_NODE_ALL_CONTOUR_LISTING_DIAGNOSTIC',parent_attempt=src.name)
    save(out/'input.json',data)
    print(solve(out))
if __name__=='__main__':main()
