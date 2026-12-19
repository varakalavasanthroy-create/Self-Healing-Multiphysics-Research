"""Bounded qualification campaign; resumes verified immutable attempts only."""
import json
from campaign import HERE,deck,solve
from reduce import reduce
def main():
 for mode in [2,3,4]:
  folder=HERE/'runs'/f'G01_C01_M{mode}'/'L0_A01'
  if folder.exists():
   if not (folder/'execution.json').exists():solve(folder)
   else:
    state=json.loads((folder/'execution.json').read_text())
    if state['status']!='SOLVED_NOT_VERIFIED':raise RuntimeError('Preserve failed/unknown attempt; diagnose and use new attempt ID')
  else:solve(deck(0,mode,'A01'))
  m=reduce(folder)
  if m['energy_work_relative_error']>1e-3 or m['reaction_balance_normalized']>1e-6:raise RuntimeError('Equilibrium benchmark gate failed')
if __name__=='__main__':main()
