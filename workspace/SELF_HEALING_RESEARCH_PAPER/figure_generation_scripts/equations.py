from pathlib import Path
import matplotlib;matplotlib.use('Agg')
import matplotlib.pyplot as plt
O=Path(__file__).resolve().parents[1]/'RESEARCH_FIGURES'
equations=[r'\nabla\cdot\sigma=0,\quad \epsilon=\frac{\nabla u+(\nabla u)^T}{2},\quad \sigma=2G\epsilon+\lambda\,\mathrm{tr}(\epsilon)I',r'G_{\mathrm{release}}=\frac{K_I^2+K_{II}^2}{E^\prime}+\frac{K_{III}^2}{2G}',r'\Delta p\,t=\frac{6\mu x^2}{h^2}+whR_nx,\quad V_{\mathrm{filled}}=whx\leq V_0',r'\frac{\partial\alpha}{\partial t}+\nabla\cdot(\alpha v)=0,\quad \nabla\cdot v=0',r'\rho\frac{Dv}{Dt}=-\nabla p+\nabla\cdot[\mu(\nabla v+(\nabla v)^T)]+f_{\mathrm{surface}}']
for i,e in enumerate(equations,1):
 fig=plt.figure(figsize=(7,.48));fig.text(.5,.5,'$'+e+'$',ha='center',va='center',fontsize=13)
 fig.savefig(O/f'equation{i}.png',dpi=400,bbox_inches='tight');plt.close(fig)
