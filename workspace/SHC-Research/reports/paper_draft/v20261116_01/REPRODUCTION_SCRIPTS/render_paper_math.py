from pathlib import Path
import json,os
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
R=Path(os.environ.get('SHC_RESEARCH_ROOT',Path(__file__).resolve().parent));O=Path(os.environ.get('SHC_PAPER_OUTPUT',R/'reports/paper_draft/v20261116_01'))
i=0
for b in sum(json.loads((O/'MANUSCRIPT_CONTENT.json').read_text(encoding='utf-8')),[]):
 if b[0]!='eq':continue
 i+=1;s=b[2].replace(r'\qquad',r'\ ').replace(r'\quad',r'\ ').replace(r'\frac',r'\dfrac').replace(r'\le ',r'\leq ')
 fig=plt.figure(figsize=(10,.65));fig.text(.5,.5,'$'+s+'$',ha='center',va='center',fontsize=16)
 for ext in ['png','svg']:fig.savefig(O/f'RESEARCH_FIGURES/equation_{i}.{ext}',dpi=300,bbox_inches='tight',pad_inches=.03)
 plt.close(fig)
print(i,'equation images generated')
