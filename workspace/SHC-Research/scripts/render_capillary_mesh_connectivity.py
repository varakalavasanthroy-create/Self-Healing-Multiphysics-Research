"""Plot actual Fluent ASCII face connectivity, not an invented solver screenshot."""
import hashlib,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'research/literature/v20261109_master_01/capillary/smoke_02'
def main():
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib.collections import LineCollection
    source=OUT/'slit.msh';lines=source.read_text(encoding='ascii').splitlines();nodes={};segments=[];mode=None;node_id=1
    for line in lines:
        if line.startswith('(10 (1 '):mode='nodes';continue
        if line.startswith('(13 (') and line.endswith('('):mode='faces';continue
        if line=='))':mode=None;continue
        if mode=='nodes':
            xy=line.split()
            if len(xy)!=2:raise ValueError('Unexpected native mesh node record')
            nodes[node_id]=tuple(float(x)*1e6 for x in xy);node_id+=1
        elif mode=='faces':
            values=[int(x,16) for x in line.split()]
            if len(values)!=4:raise ValueError('Unexpected native mesh face record')
            segments.append([nodes[values[0]],nodes[values[1]]])
    meta=json.loads((OUT/'mesh.json').read_text())
    if len(nodes)!=meta['nodes'] or len(segments)!=meta['faces']:raise ValueError('Mesh connectivity count mismatch')
    fig,axes=plt.subplots(2,1,figsize=(12,6.8),layout='constrained')
    for ax in axes:
        ax.add_collection(LineCollection(segments,colors='#244769',linewidths=.5));ax.set_xlabel('x [micrometres]');ax.set_ylabel('y [micrometres]');ax.set_ylim(-.2,10.2)
    axes[0].set_xlim(-5,1005);axes[0].set_title('Actual 120 x 8 Fluent input connectivity: 960 cells / 1089 nodes\nVertical display stretched for readability; dimensions remain labelled')
    axes[1].set_xlim(80,140);axes[1].set_aspect('equal',adjustable='box');axes[1].set_title('Local mesh detail near initial front x = 100 micrometres (equal physical scales)')
    fig.suptitle('Synthetic independent VOF smoke — not capsule geometry or validated DCPD transport',fontsize=12)
    target=OUT/'mesh_connectivity.png';fig.savefig(target,dpi=160);plt.close(fig)
    result={'execution_id':'master14_20261109','date':'2026-11-09','software':'Python3.12.14 / matplotlib','input_configuration':'Actual smoke_02/slit.msh ASCII nodes and face segments; SI coordinates converted to micrometres for plotting','source_mesh_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'nodes_plotted':len(nodes),'faces_plotted':len(segments),'figure_sha256':hashlib.sha256(target.read_bytes()).hexdigest(),'status':'EXECUTED_INPUT_CONNECTIVITY_RENDER_NOT_NATIVE_UI_SCREENSHOT','scope':'Native mesh acceptance is separately recorded; this plot does not establish mesh convergence'}
    (OUT/'MESH_CONNECTIVITY_FIGURE.json').write_text(json.dumps(result,indent=2));print(json.dumps(result))
if __name__=='__main__':main()
