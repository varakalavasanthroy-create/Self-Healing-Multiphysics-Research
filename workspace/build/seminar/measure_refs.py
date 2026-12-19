from PIL import ImageFont
refs=[
'[1] S. R. White, N. R. Sottos, P. H. Geubelle, J. S. Moore, M. R. Kessler, S. R. Sriram, E. N. Brown, and S. Viswanathan, “Autonomic healing of polymer composites,” Nature, vol. 409, pp. 794–797, 2001. doi: 10.1038/35057232.',
'[2] J. D. Rule, N. R. Sottos, and S. R. White, “Effect of microcapsule size on the performance of self-healing polymers,” Polymer, vol. 48, no. 12, pp. 3520–3529, 2007. doi: 10.1016/j.polymer.2007.04.008.',
'[3] F. Ahangaran, M. Hayaty, A. H. Navarchian, and F. Picchioni, “Micromechanical assessment of PMMA microcapsules containing epoxy and mercaptan as self-healing agents,” Polymer Testing, vol. 64, pp. 330–336, 2017. doi: 10.1016/j.polymertesting.2017.10.014.',
'[4] F. A. Gilabert, D. Garoz, and W. Van Paepegem, “Macro- and micro-modeling of crack propagation in encapsulation-based self-healing materials: Application of XFEM and cohesive surface techniques,” Materials & Design, vol. 130, pp. 459–478, 2017. doi: 10.1016/j.matdes.2017.05.050.',
'[5] S. A. McDonald, S. B. Coban, N. R. Sottos, and P. J. Withers, “Tracking capsule activation and crack healing in a microcapsule-based self-healing polymer,” Scientific Reports, vol. 9, art. 17773, 2019. doi: 10.1038/s41598-019-54242-7.',
'[P] V. V. Roy, MATLAB Engineering Report, §§1, 4, 15.1; MATLAB Self-Healing 15-Stage Original Figures, slides 1, 4, 15; seminar report, §§3.1, 3.6–3.7, 2026.'
]
f=ImageFont.truetype('C:/Windows/Fonts/times.ttf',19)
def wrap(s,width):
    lines=[]; line=''
    for w in s.split():
        t=(line+' '+w).strip()
        if f.getlength(t)>width and line: lines.append(line);line=w
        else:line=t
    lines.append(line);return lines
for width in [570,1180,375]:
    print('WIDTH',width)
    for i,r in enumerate(refs): print(i+1,len(r),len(wrap(r,width)),wrap(r,width))
