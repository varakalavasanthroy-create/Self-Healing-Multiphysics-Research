import json,csv
from pathlib import Path
import numpy as np
import pyvista as pv
from ansys.mapdl import reader
R=Path(__file__).resolve().parents[2];O=R/'SELF_HEALING_RESEARCH_PAPER';source=R/'SHC-Research/research/advanced_multiphysics/v20261109_01/mechanical/crack_I_2/crack.rst'
result=reader.read_binary(str(source));nodes,values=result.principal_nodal_stress(0);grid=result.grid.copy()
lookup=dict(zip(nodes,values[:,0]/1e6));grid.point_data['Maximum principal stress (MPa)']=np.array([lookup.get(n,np.nan) for n in grid.point_data['ansys_node_num']])
slice=grid.slice(normal='z',origin=grid.center)
p=pv.Plotter(off_screen=True,window_size=(1800,1000));p.set_background('white');p.add_mesh(slice,scalars='Maximum principal stress (MPa)',cmap='viridis',show_edges=False,scalar_bar_args={'color':'black','title':'Max principal stress (MPa)'})
p.add_text('Native MAPDL crack_I_2 | Mode I leading-field benchmark\nMid-depth slice; nodal recovered stress; coordinates in m\nConditional capsule-free result; not capsule rupture',font_size=14,color='black');p.view_xy();p.camera.zoom(1.2);p.screenshot(str(O/'RESEARCH_FIGURES/figure06_structural_native.png'));p.close()
with (O/'FIGURE_PROVENANCE.csv').open('a',newline='',encoding='utf8') as f:
 csv.writer(f).writerow(['figure06_structural_native',str(source.relative_to(R)),'crack_I_2','ANSYS MAPDL v261 / reader','Maximum principal stress','MPa','figure_generation_scripts/native_structural_contour.py','B native result postprocessed; singular peak not a strength criterion','Native nodal recovered stress at mid-depth; capsule-free leading-field benchmark. Stress near crack tip is mesh-dependent.'])
print('Native structural contour generated')
