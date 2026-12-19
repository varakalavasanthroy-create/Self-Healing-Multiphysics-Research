"""Resume prepared baseline attempts; no regeneration of successful solver files."""
import argparse,json,re
from campaign import HERE,deck,solve,sha
from reduce import reduce
def main():
 p=argparse.ArgumentParser();p.add_argument('--mode',type=int,choices=[1,2,3,4],required=True);p.add_argument('--level',type=int,choices=[0,1,2],default=0);p.add_argument('--attempt',required=True);p.add_argument('--bulk',type=float,default=2e9);a=p.parse_args()
 if not re.fullmatch('A[0-9]{2,4}',a.attempt):raise ValueError('Unsafe attempt ID')
 folder=HERE/'runs'/f'G01_C01_M{a.mode}'/f'L{a.level}_{a.attempt}'
 if not folder.exists():folder=deck(a.level,a.mode,a.attempt,a.bulk)
 inp=json.loads((folder/'input.json').read_text())
 if inp['deck_sha256']!=sha(folder/'model.inp'):raise ValueError('Prepared input changed; use a new attempt')
 state=folder/'execution.json'
 if state.exists():
  s=json.loads(state.read_text())['status']
  if s!='SOLVED_NOT_VERIFIED':raise RuntimeError('Failed/unknown/running attempt retained. Diagnose before new attempt.')
 else:solve(folder)
 if not (folder/'metrics.json').exists():reduce(folder)
if __name__=='__main__':main()
