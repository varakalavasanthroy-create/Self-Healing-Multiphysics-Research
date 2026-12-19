"""Fresh official2D diagnostic with explicit documented SET,LAST.
The first attempt's zero/unloaded POST1 parameters remain quarantined.
"""
import shutil,json
from common import HERE,save,sha
from native_energy import solve
def main():
    old=HERE/'official_VM256_2D';new=HERE/'official_VM256_2D_SET_A02';new.mkdir(exist_ok=False)
    deck=(old/'crack.inp').read_text().replace('/POST1\n','/POST1\nSET,LAST\n')
    (new/'crack.inp').write_text(deck)
    save(new/'source_manifest.json',dict(parent=str(old),parent_deck_sha256=sha(old/'crack.inp'),deck_sha256=sha(new/'crack.inp'),only_change='Explicit SET,LAST after /POST1; original official subset no SET gave no crack tip data warnings and zero parameters; original retained',units='Official psi/inch, not SI capsule data'))
    print(solve(new))
if __name__=='__main__':main()
