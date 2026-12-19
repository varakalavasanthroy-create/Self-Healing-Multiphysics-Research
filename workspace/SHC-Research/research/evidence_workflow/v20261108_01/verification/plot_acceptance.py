"""Render real FE mesh and numerical errors; no generated simulation imagery."""
from pathlib import Path
import json
import math
import hashlib
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection

PACKAGE=Path(__file__).resolve().parents[1]


def render():
    case=PACKAGE/'runs/efff5620-6ca7-4e6a-899a-8c7d7d7391d8'
    report=json.loads((case/'comparison/analytical_comparison.json').read_text())
    output=PACKAGE/'figures';output.mkdir(exist_ok=True)
    mesh=json.loads((case/'mesh_2/manifest.json').read_text())
    nodes={int(k):v for k,v in mesh['nodes'].items()}
    lines=[]
    for element in mesh['elements']:
        ids=element['nodes']
        boundary=[ids[k] for k in [0,4,1,5,2,6,3,7,0]]
        lines.append([[nodes[n][0]*1e6,nodes[n][1]*1e6] for n in boundary])
    fig,axes=plt.subplots(1,2,figsize=(10,5),layout='constrained')
    for ax,zoom,title in zip(axes,[None,1.35*20.14],['Actual axisymmetric finite-domain mesh','Capsule and surrounding matrix (zoom)']):
        ax.add_collection(LineCollection(lines,colors='#326984',linewidths=.3))
        if zoom:
            ax.set_xlim(0,zoom);ax.set_ylim(0,zoom)
        else:ax.autoscale()
        ax.set_aspect('equal');ax.set_xlabel('Radial coordinate (µm)');ax.set_ylabel('Axial coordinate (µm)');ax.set_title(title,fontsize=10)
    fig.suptitle('Conditional intact capsule: actual ANSYS mesh, level 2\nNo crack, rupture or periodic-RVE claim',fontsize=12)
    fig.savefig(output/'actual_ansys_mesh.png',dpi=180);plt.close(fig)
    metrics=report['capsuleComparisons'];fig,axes=plt.subplots(1,3,figsize=(11,3.8),layout='constrained')
    for ax,key,title,limit in zip(axes,['displacementRelativeL2','stressCentroidRelativeRMS','pressureRelativeError'],
        ['Displacement at matched queries','Shell tensor at centroids','Core gauge pressure'],[1,2,.5]):
        values=[100*m[key] for m in metrics]
        if any(not math.isfinite(v) or v<=0 for v in values):raise ValueError('Nonpositive/nonfinite convergence observable')
        ax.semilogy([m['meshLevel'] for m in metrics],values,'o-',color='#206c69')
        ax.axhline(limit,color='#a94442',linestyle='--',label=f'Acceptance {limit:g}%')
        ax.set_xticks([0,1,2]);ax.set_xlabel('Mesh refinement level');ax.set_ylabel('Analytical disagreement (%)');ax.set_title(title,fontsize=9);ax.grid(alpha=.2);ax.legend(fontsize=8)
    fig.suptitle('Numerical agreement only — target calibration and physical validation remain open',fontsize=10)
    fig.savefig(output/'analytical_ansys_convergence.png',dpi=180);plt.close(fig)
    (output/'FIGURE_PROVENANCE.json').write_text(json.dumps({'execution_id':case.name,'software':'matplotlib '+matplotlib.__version__,
        'source_configuration':report['configuration'],'source_manifest_sha256':hashlib.sha256((case/'mesh_2/manifest.json').read_bytes()).hexdigest(),
        'scope':'Actual solver mesh and numerical comparisons, not physical rupture or healing images',
        'figures':{f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in output.glob('*.png')}},indent=2))


if __name__=='__main__':render()
