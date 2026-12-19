"""Reproduce the source audit plot using saved, hash-identified results."""
import json
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from shc.literature_inventory import file_hash
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
BASE=ROOT/'research/literature/v20261108_corpus_01'
OUT=BASE/'figures'
target=OUT/'source_and_mathematical_checks_reproduced.png'
if target.exists():raise SystemExit('Preserve previous figure; use a new version')
execution=json.loads((BASE/'MATLAB_EXECUTION_V1.json').read_text())
source=Path(execution['result']);m=json.loads(source.read_text());p=m['inputs'];r=m['result']
t=np.linspace(0,.12,501)
x=np.minimum(np.sqrt(p['x0']**2+r['front_square_rate']*t),min(p['L'],r['supply_limited_front']))
records=json.loads((BASE/'D28_TABLE1_REPRODUCTION.json').read_text())['comparisons']
fig,axes=plt.subplots(1,2,figsize=(12,4.5),layout='constrained')
axes[0].plot(t,x*1e6,color='#2563eb',label='Independent analytical reconstruction')
axes[0].scatter(np.array(p['time'])[:2],np.array(r['front'])[:2]*1e6,color='#111827',s=35,label='Saved MATLAB outputs',zorder=3)
axes[0].set(xlim=(0,.12),xlabel='Time [s]',ylabel='Front position [µm]',title='Synthetic finite-reservoir slit fixture')
axes[0].legend(fontsize=8);axes[0].grid(alpha=.2)
temperature=[v['temperature_C'] for v in records]
axes[1].semilogy(temperature,[v['table_rate_per_min'] for v in records],'o-',label='Published Table 1 rate')
axes[1].semilogy(temperature,[v['rate_from_printed_Z_1_080e5_per_min'] for v in records],'s--',label='Using printed plain-resin E and Z')
axes[1].set(xlabel='Temperature [°C]',ylabel='Rate constant [min⁻¹]',title='D28 p5 Table 1: source inconsistency')
axes[1].legend(fontsize=8);axes[1].grid(alpha=.2,which='both')
fig.suptitle('Mathematical checks and published-data audit · physical validation not established',fontsize=12)
fig.savefig(target,dpi=160)
(OUT/'FIGURE_REPRODUCTION.json').write_text(json.dumps({'execution_id':'literature_synthesis_20261108_corpus_01',
    'client_date':'2026-11-09','software':{'numpy':np.__version__,'matplotlib':matplotlib.__version__},
    'source_code_sha256':file_hash(Path(__file__)),'matlab_result_sha256':file_hash(source),
    'paper_table_reproduction_sha256':file_hash(BASE/'D28_TABLE1_REPRODUCTION.json'),'figure_sha256':file_hash(target),
    'status':'EXECUTED','scope':'Python reconstruction and published-data audit; not an ANSYS simulation image'},indent=2))
print(str(target))
