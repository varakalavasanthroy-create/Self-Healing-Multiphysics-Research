const fs = require('node:fs');
const path = require('node:path');
const PptxGenJS = require('pptxgenjs');
const { mathjax } = require('mathjax-full/js/mathjax.js');
const { TeX } = require('mathjax-full/js/input/tex.js');
require('mathjax-full/js/input/tex/ams/AmsConfiguration.js');
require('mathjax-full/js/input/tex/boldsymbol/BoldsymbolConfiguration.js');
const { SerializedMmlVisitor } = require('mathjax-full/js/core/MmlTree/SerializedMmlVisitor.js');
const { STATE } = require('mathjax-full/js/core/MathItem.js');
const { liteAdaptor } = require('mathjax-full/js/adaptors/liteAdaptor.js');
const { RegisterHTMLHandler } = require('mathjax-full/js/handlers/html.js');
const notes = require('./notes.cjs');

const root = path.resolve(__dirname, '..');
const map = JSON.parse(fs.readFileSync(path.join(root, 'source_mapping', 'Equation_Figure_Mapping.json')));
const assets = Object.fromEntries(map.flatMap(stage => stage.figures.map(figure => [figure.id, figure])));
const pptx = new PptxGenJS();
pptx.layout = 'LAYOUT_WIDE';
pptx.author = 'Mechanical Engineering Research';
pptx.subject = 'Source-audited MATLAB workflow and numerical evidence';
pptx.title = 'MATLAB-Based Multiphysics Analysis and Optimization of Self-Healing Microcapsule Composites';
pptx.lang = 'en-US';
pptx.theme = {headFontFace:'Aptos Display', bodyFontFace:'Aptos', lang:'en-US'};

const palette = {
  navy:'142A43', ink:'273C54', medium:'455A70', blue:'165C93', teal:'087A81',
  orange:'AA4B20', green:'346A57', line:'D8E2EC', pale:'EBF3F8', light:'F5F8FB',
  white:'FFFFFF', core:'C8E8EC', shell:'EAB186', gray:'586B7C',
};
const W = 40/3;
const X = .62;
const R = W-X;
const EW = R-X;
const FONT = 'Aptos';
const HEAD = 'Aptos Display';
const S = pptx.ShapeType;
const equations = {};
let current = 0;

RegisterHTMLHandler(liteAdaptor());
const texDocument = mathjax.document('', {InputJax:new TeX({packages:['base','ams','boldsymbol']})});
const mmlVisitor = new SerializedMmlVisitor();

function txt(s, value, x, y, w, h, opts={}) {
  s.addText(value, {x,y,w,h,margin:0,fontFace:FONT,fontSize:17,color:palette.ink,
    valign:'mid',breakLine:false,wrap:false, ...opts});
}
function rect(s,x,y,w,h,fill,stroke=fill) {
  s.addShape(S.rect,{x,y,w,h,line:{color:stroke,width:.8,transparency:stroke===fill?100:0},fill:{color:fill}});
}
function ln(s,x1,y1,x2,y2,color=palette.line,width=1,opts={}) {
  s.addShape(S.line,{x:Math.min(x1,x2),y:Math.min(y1,y2),w:Math.abs(x2-x1),h:Math.abs(y2-y1),
    flipV:(x2-x1)*(y2-y1)<0,line:{color,width,...opts}});
}
function ellipse(s,x,y,w,h,fill,stroke,width=1) {
  s.addShape(S.ellipse,{x,y,w,h,fill:{color:fill},line:{color:stroke,width}});
}
function heading(s,value,x,y,w) {
  txt(s,value,x,y,w,.29,{fontSize:16,bold:true,color:palette.blue});
}
function body(s,value,x,y,w,h=.48,opts={}) {
  txt(s,value,x,y,w,h,{fontSize:16,wrap:true, ...opts});
}
function small(s,value,x,y,w,h=.38,opts={}) {
  txt(s,value,x,y,w,h,{fontSize:13.5,color:palette.medium,wrap:true, ...opts});
}
function code(s,value,x,y,w,h=.29,opts={}) {
  txt(s,value,x,y,w,h,{fontFace:'Consolas',fontSize:11.5,color:palette.teal, ...opts});
}
function fig(s,key,x,y,w,h) {
  const a = assets[key];
  const imagePath = path.join(root,a.prepared_image);
  const [width,height] = a.size_px;
  const scale = Math.min(w/width,h/height);
  const pictureWidth=width*scale, pictureHeight=height*scale;
  s.addImage({path:imagePath,x:x+(w-pictureWidth)/2,y:y+(h-pictureHeight)/2,w:pictureWidth,h:pictureHeight,
    altText:a.caption,objectName:a.original_source_figure_filename});
}
function eq(s, tex, plain, x,y,w,h,fs=17) {
  const id = 'EQ_'+current+'_'+(Object.keys(equations).length+1);
  const mml = mmlVisitor.visitTree(texDocument.convert(tex,{display:false,end:STATE.COMPILED}));
  if (mml.includes('<merror')) throw new Error(tex+'\n'+mml);
  equations[id] = {tex,plain,mml,fontSize:fs,slide:current};
  txt(s,plain,x,y,w,h,{fontFace:'Cambria Math',fontSize:fs,color:palette.navy,objectName:id});
}
const T=String.raw;
function layout(i, takeaway, evidence, stage1=false) {
  current=i;
  const s=pptx.addSlide();
  const stage=map[i-1];
  s.background={color:palette.white};
  rect(s,0,0,W,.06,palette.navy);
  txt(s,'STAGE '+String(i).padStart(2,'0'),X,.29,1.33,.25,{fontSize:12,bold:true,charSpacing:1.4,color:palette.teal});
  ln(s,X+1.47,.415,R,.415,palette.line,1);
  if (!stage1) {
    txt(s,stage.stage_title.replace(/^Stage \d+ — /,''),X,.64,EW,.61,
      {fontFace:HEAD,fontSize:i===15?26.5:(stage.stage_title.length>67?28:30),bold:true,color:palette.navy});
  } else {
    txt(s,'Research Architecture and MATLAB Source Audit',X,.65,EW,.40,{fontFace:HEAD,fontSize:22,bold:true,color:palette.blue});
  }
  rect(s,X,6.42,EW,.53,palette.pale);
  rect(s,X,6.42,.045,.53,palette.teal);
  txt(s,takeaway,X+.17,6.47,EW-.33,.43,{fontSize:i===15?14.0:15.1,bold:true,color:palette.navy,wrap:true});
  ln(s,X,7.06,R,7.06,palette.line,.75);
  const pages=[...new Set(stage.figures.map(f=>f.atlas_page_number).filter(Boolean))];
  const range=stage.equation_numbers;
  const eqs=range.length?('   /   Eq. '+range[0]+(range.length>1?'–'+range.at(-1):'')):'';
  const figure=stage.figures.find(f=>f.prepared_image);
  const citation='MATLAB_ENGINEERING_REPORT.pdf §'+(i===11||i===15?i+'–'+i+'.1':i)+'   /   pp. '+stage.engineering_report_pdf_pages+eqs
    +(pages.length?'   /   ti.pdf p. '+pages.join(', ')+'   /   '+figure.original_source_figure_filename:'');
  txt(s,citation,X,7.15,10.0,.17,{fontSize:8.4,color:palette.gray});
  txt(s,evidence,10.23,7.13,2.20,.21,{fontSize:8.8,bold:true,color:palette.teal,align:'right'});
  txt(s,String(i).padStart(2,'0'),12.48,7.12,.22,.24,{fontSize:10.8,bold:true,color:palette.navy,align:'right'});
  const noteSources = ['MATLAB_ENGINEERING_REPORT.pdf, section '+stage.engineering_report_section+', PDF page '+stage.engineering_report_pdf_pages]
    .concat(stage.figures.filter(f=>f.prepared_image).map(f=>f.original_source_figure_filename+' (ti.pdf, p. '+f.atlas_page_number+')'));
  s.addNotes(notes[i-1].concat('Sources: '+noteSources.join(' / ')+'.').join('\n\n'));
  return s;
}
function marker(s,value,x,y,w,detail,color=palette.navy) {
  txt(s,value,x,y,w,.41,{fontSize:25,fontFace:HEAD,bold:true,color});
  small(s,detail,x,y+.46,w,.34,{fontSize:13});
}
function listRow(s,label,value,x,y,w,accent=palette.blue) {
  ln(s,x,y,w+x,y);
  txt(s,label,x+.04,y+.045,w*.55,.30,{fontSize:14.0,color:palette.medium});
  txt(s,value,x+w*.46,y+.045,w*.54-.05,.30,{fontSize:15.2,bold:true,color:accent,align:'right'});
}

// Stage 1
{
  const s=layout(1,'A source-audited computational model of capsule activation and cure. Physical healing remains to be validated.','Source audit · geometry',true);
  txt(s,'MATLAB-Based Multiphysics\nAnalysis and Optimization of\nSelf-Healing Microcapsule Composites',X,1.22,8.28,2.04,
    {fontFace:HEAD,fontSize:31.5,bold:true,color:palette.navy,wrap:false,breakLine:false});
  fig(s,'cutaway',8.83,1.22,3.82,3.77);
  small(s,'Cutaway of the specified shell and pressure-only core',8.42,4.98,4.23,.34,{align:'center'});
  heading(s,'How a capsule can contribute to healing',X,3.54,7.7);
  body(s,'A crack in the load-bearing matrix can load the protective shell. If it ruptures, the core agent can reach the crack and cure.',X,3.93,7.45,.68);
  const chain=['Project configuration','Resolved MATLAB code','MAT / CSV / JSON','Figures & checks'];
  const spacing=2.07;
  chain.forEach((label,j)=>{
    const x=X+j*spacing;
    rect(s,x,5.07,1.79,.45,palette.light);
    txt(s,label,x+.07,5.14,1.65,.28,{fontSize:11.4,bold:true,color:palette.blue,align:'center'});
    if(j<3) ln(s,x+1.83,5.30,x+2.01,5.30,palette.teal,1.15,{endArrowType:'triangle'});
  });
  code(s,'Accepted desktop run  09745c7a-d259-4b67-aef0-2622db4f6605',X,5.64,8.0);
}

// Stage 2
{
  const s=layout(2,'A reproducible run needs the input configuration, resolved source, dependencies and MATLAB release.','Desktop software verification');
  heading(s,'Execution and replay controls',X,1.42,5.1);
  const steps=[
    ['Configuration','Validate ProjectConfig and record ID and RNG seed.'],
    ['Initialization','Record MATLAB release, toolboxes and path order.'],
    ['Phase execution','Resolve functions and run in a pinned source snapshot.'],
    ['Numerical checks','Record regressions, tolerances and exclusions.'],
    ['Output export','Save phase structures and tables under the run UUID.'],
    ['Final status','Check phase records, output hashes and terminal status.'],
  ];
  const yy=1.90, gap=.64;
  ln(s,X+.155,yy+.18,X+.155,yy+gap*5+.12,palette.teal,1.6);
  steps.forEach(([label,detail],j)=>{
    const y=yy+j*gap;
    ellipse(s,X+.098,y+.12,.11,.11,palette.teal,palette.teal);
    txt(s,label,X+.37,y,2.06,.28,{fontSize:15.4,bold:true,color:palette.navy});
    txt(s,detail,X+2.47,y,4.47,.29,{fontSize:14.0,color:palette.medium});
    ln(s,X+.37,y+.47,7.76,y+.47,palette.line,.6);
  });
  ln(s,8.02,1.48,8.02,6.02,palette.line,1);
  heading(s,'Accepted desktop execution',8.31,1.46,4.35);
  txt(s,'R2026a Update 5',8.31,1.85,4.35,.47,{fontSize:26,bold:true,fontFace:HEAD,color:palette.navy});
  marker(s,'18',8.31,2.47,1.55,'software phases',palette.blue);
  marker(s,'92',10.30,2.47,2.15,'required checks passed',palette.green);
  small(s,'Two optional optimizer tests were excluded. Simulink comparison was not executed.',8.31,3.32,4.22,.59);
  heading(s,'Driver and path resolution',8.31,4.08,4.35);
  code(s,'runAllPhases  /  runDesktop18Phases',8.31,4.46,4.30);
  code(s,'which threeRegionModeKernels -all',8.31,4.78,4.30);
  small(s,'Same basename. The archive uses symbolic kernels and the accepted desktop uses portable evaluated kernels.',8.31,5.15,4.22,.64);
}

// Stage 3
{
  const s=layout(3,'The local elastic tensor feeds conditional rupture, then population analysis, design screening and evidence checks.','Archived simulation · workflow');
  heading(s,'Model dependency',X,1.46,3.4);
  small(s,'Desktop software phases',5.57,1.42,2.1,.33,{align:'right'});
  const rows=[
    ['Geometry & material inputs','capsuleGeometry','1–2'],
    ['Crack field & shell tensor','williamsCrackField / three-region solvers','3–4'],
    ['Encounter & conditional rupture','encounterProbability / volumetricWeibull','5'],
    ['Population & sensitivity','CapsulePopulation / uncertaintyQuantification','7, 10'],
    ['Design & Weibull inference','designOptimization / WEIBULL_PARAMETER_ESTIMATION','10–11, 17'],
    ['Cure & verification','ROMP functions / analytical tests / held-out scoring','13–18¹'],
  ];
  rows.forEach(([label,fn,phase],j)=>{
    const y=1.90+j*.625;
    ln(s,X,y,7.68,y);
    txt(s,label,X+.05,y+.055,6.34,.24,{fontSize:15.2,bold:true,color:palette.navy});
    code(s,fn,X+.05,y+.31,6.32,.19,{fontSize:10.2});
    txt(s,phase,6.62,y+.10,1.03,.24,{fontSize:13.4,color:palette.teal,bold:true,align:'right'});
  });
  small(s,'¹ Analytical mechanics checks also run with the earlier phases.',X,5.76,7.15,.29,{fontSize:11});
  heading(s,'Simulated capsule placement',8.07,1.46,4.60);
  fig(s,'population3d',8.07,1.82,4.58,3.77);
  small(s,'64 simulated capsule centres in a 400 µm cube. The crack plane is at z = 200 µm.',8.07,5.59,4.58,.55,{align:'center'});
}

// Stage 4
{
  const s=layout(4,'At fixed diameter, thicker shells leave less agent volume and change how stress transfers through the capsule.','Configured inputs · schematic');
  heading(s,'Spherical geometry',X,1.42,6);
  eq(s,T`b=D/2\quad a=b-h\quad V_{\mathrm{core}}=4\pi a^3/3`,'b = D/2     a = b − h     Vcore = 4πa³/3',X,1.84,6.04,.40,19);
  eq(s,T`V_{\mathrm{shell}}=4\pi(b^3-a^3)/3`,'Vshell = 4π(b³−a³)/3',X,2.28,6.04,.37,19);
  eq(s,T`\phi_{\mathrm{mono}}=n\pi D^3/6\quad \phi_{\mathrm{pop}}=n\cdot\operatorname{mean}(\pi D_i^3/6)`,'φmono = nπD³/6     φpop = n · mean(πDᵢ³/6)',X,2.72,6.04,.40,18);
  heading(s,'Nominal fixture inputs',X,3.32,5.9);
  listRow(s,'Outer diameter D / shell h','40.28 / 2.38 µm',X,3.76,5.90);
  listRow(s,'Outer radius b / inner a','20.14 / 17.76 µm',X,4.15,5.90);
  listRow(s,'Matrix E / ν','3.40 GPa / 0.35',X,4.54,5.90);
  listRow(s,'Shell E / ν','3.12 GPa / 0.37',X,4.93,5.90);
  listRow(s,'Core bulk modulus','1.50 GPa',X,5.32,5.90);
  code(s,'ProjectConfig  /  capsuleGeometry  /  elasticToBulkShear',X,5.85,6.10);
  heading(s,'Local section and radius definitions',6.94,1.42,5.68);
  const cx=9.88, cy=3.04, rad=1.06, r=rad*17.76/20.14;
  rect(s,7.29,1.89,5.15,2.97,palette.light);
  ellipse(s,cx-rad,cy-rad,2*rad,2*rad,palette.shell,palette.orange,1.2);
  ellipse(s,cx-r,cy-r,2*r,2*r,palette.core,palette.teal,1.1);
  ellipse(s,cx-.026,cy-.026,.052,.052,palette.navy,palette.navy);
  ln(s,cx,cy,cx+r,cy,palette.teal,1.3,{endArrowType:'triangle'});
  txt(s,'a',cx+.35,cy-.25,.23,.20,{fontSize:14,bold:true,color:palette.teal});
  ln(s,cx,cy,cx-.74,cy-.75,palette.blue,1.4,{beginArrowType:'triangle'});
  txt(s,'b',cx-.63,cy-.39,.23,.20,{fontSize:14,bold:true,color:palette.blue});
  ln(s,cx-rad,cy+1.21,cx+rad,cy+1.21,palette.navy,1.0,{beginArrowType:'triangle',endArrowType:'triangle'});
  ln(s,cx-rad,cy+.5,cx-rad,cy+1.34,palette.line,.75);
  ln(s,cx+rad,cy+.5,cx+rad,cy+1.34,palette.line,.75);
  txt(s,'D',cx-.16,cy+1.31,.32,.23,{fontSize:14,bold:true,align:'center',color:palette.navy});
  ln(s,cx+r,cy,cx+rad,cy,palette.orange,1.3,{beginArrowType:'triangle',endArrowType:'triangle'});
  txt(s,'h',cx+1.23,cy-.14,.31,.26,{fontSize:15,bold:true,color:palette.orange});
  small(s,'Core',7.55,2.52,1.00,.27,{color:palette.teal,bold:true});
  small(s,'Shell',7.55,2.96,1.00,.27,{color:palette.orange,bold:true});
  small(s,'Matrix',7.55,3.40,1.00,.27,{color:palette.gray,bold:true});
  fig(s,'geometry',7.03,4.90,2.87,1.37);
  small(s,'Archived section shows the capsule ahead of the crack tip.',9.88,5.23,2.70,.61,{fontSize:12.5});
}

// Stage 5
{
  const s=layout(5,'The leading Mode I field sets the local tensor applied to the capsule in the three-region elasticity model.','Archived analytical MATLAB plot');
  const x=X,w=6.15;
  heading(s,'Linear elasticity and the leading crack field',x,1.42,w);
  eq(s,T`\boldsymbol\varepsilon=(\nabla\mathbf u+(\nabla\mathbf u)^T)/2\quad \boldsymbol\sigma=\lambda\operatorname{tr}(\boldsymbol\varepsilon)\mathbf I+2G\boldsymbol\varepsilon`,'ε = (∇u + (∇u)ᵀ)/2     σ = λ tr(ε) I + 2Gε',x,1.81,w,.34,16.8);
  eq(s,T`G=\frac{E}{2(1+\nu)}\quad K=\frac{E}{3(1-2\nu)}\quad\lambda=K-2G/3`,'G = E/[2(1+ν)]     K = E/[3(1−2ν)]     λ = K−2G/3',x,2.20,w,.53,16.8);
  eq(s,T`\nabla\cdot\boldsymbol\sigma=0\quad G\nabla^2\mathbf u+(\lambda+G)\nabla(\nabla\cdot\mathbf u)=0`,'∇·σ = 0     G∇²u + (λ+G)∇(∇·u) = 0',x,2.75,w,.34,16.7);
  eq(s,T`p=\frac{K_I}{\sqrt{2\pi r}}\quad\sigma_{xx}=pc(1-sS)\quad\sigma_{yy}=pc(1+sS)`,'p = KⅠ/√(2πr)     σxx = pc(1−sS)     σyy = pc(1+sS)',x,3.14,w,.53,16.5);
  eq(s,T`\sigma_{xy}=pcsC\quad u_x=Lc(\kappa-1+2s^2)\quad u_y=Ls(\kappa+1-2c^2)`,'σxy = pcsC     ux = Lc(κ−1+2s²)     uy = Ls(κ+1−2c²)',x,3.72,w,.36,16.2);
  eq(s,T`\sigma_m=\operatorname{tr}(\boldsymbol\sigma)/3\quad\mathbf d=\boldsymbol\sigma-\sigma_m\mathbf I\quad\sigma_v=\sqrt{(3/2)\mathbf d:\mathbf d}`,'σm = tr(σ)/3     d = σ−σmI     σv = √[(3/2)d:d]',x,4.13,w,.40,16.2);
  small(s,'c, s are cosine and sine of θ/2. C, S use 3θ/2. Plane strain gives σzz = ν(σxx + σyy), and plane stress gives σzz = 0.',x,4.67,w,.54);
  code(s,'williamsCrackField  /  principalStresses  /  finiteFieldValidity',x,5.34,w);
  heading(s,'Stress components by crack angle',7.03,1.42,5.65);
  fig(s,'crackfield',6.88,1.88,5.82,3.18);
  ln(s,7.09,5.15,12.56,5.15);
  eq(s,T`K_I=0.4213\,\mathrm{MPa}\sqrt{\mathrm m}\quad r=201.4\,\mu\mathrm m`,'K_I = 0.4213 MPa√m     r = 201.4 µm',7.11,5.21,5.41,.32,15.3);
  small(s,'p ≈ 11.84 MPa. Validity depends on process-zone size, specimen geometry and variation over the capsule.',7.11,5.56,5.41,.52,{fontSize:13.3});
}

// Stage 6
{
  const s=layout(6,'Interface matching transfers the imposed mean and directional loads into a radially varying shell tensor.','Archived stress · desktop fixture');
  heading(s,'Hydrostatic mode n = 0',X,1.42,5.82);
  eq(s,T`u_r=Ar+B/r^2\quad \sigma_{rr}=3KA-4GB/r^3`,'ur = Ar + B/r²     σrr = 3KA − 4GB/r³',X,1.83,5.88,.40,18);
  eq(s,T`\sigma_{\theta\theta}=\sigma_{\phi\phi}=3KA+2GB/r^3`,'σθθ = σφφ = 3KA + 2GB/r³',X,2.27,5.88,.37,18);
  heading(s,'Four interface equations',X,2.80,5.86);
  small(s,'α = a/b. Match radial displacement and normal traction at both interfaces.',X,3.11,5.77,.43);
  eq(s,T`-\alpha p_c/(3K_c)-\alpha A_s-\widetilde B_s/\alpha^2=0`,'−αpc/(3Kc) − αAs − B̃s/α² = 0',X,3.60,5.86,.34,16.6);
  eq(s,T`p_c+3K_s A_s-4G_s\widetilde B_s/\alpha^3=0`,'pc + 3KsAs − 4GsB̃s/α³ = 0',X,3.98,5.86,.34,16.6);
  eq(s,T`A_s+\widetilde B_s-\widetilde D_m=\varepsilon_\infty`,'As + B̃s − D̃m = ε∞',X,4.37,5.86,.34,16.6);
  eq(s,T`3K_s A_s-4G_s\widetilde B_s+4G_m\widetilde D_m=3K_m\varepsilon_\infty`,'3KsAs − 4GsB̃s + 4GmD̃m = 3Kmε∞',X,4.75,5.86,.36,16.6);
  code(s,'solveThreeRegionHydrostatic  /  solveThreeRegionDeviatoric',X,5.27,5.90,.29,{fontSize:10});
  small(s,'crackTipShellStress adds the n = 2 directional tensor.',X,5.59,5.90,.36);
  heading(s,'Shell stress along two angular cuts',6.88,1.42,5.80);
  fig(s,'radial',6.83,1.91,5.88,3.23);
  small(s,'Saved desktop near-tip core pressure',6.98,5.22,5.62,.27,{bold:true,color:palette.blue});
  small(s,'−7.3173277 MPa under the model’s pressure sign convention. The core closure controls admissibility.',6.98,5.55,5.62,.51);
}

// Stage 7
{
  const s=layout(7,'Mode amplitudes reconstruct the shell tensor. Shell-volume quadrature then supplies physical weights for rupture hazard.','Archived traction · analytical rule');
  const w=6.28;
  heading(s,'Degree-two displacement and stress kernels',X,1.41,w);
  eq(s,T`P=P_2(\cos\theta)=(3\cos^2\theta-1)/2\quad u_r=r^kP\quad u_\theta=c_kr^kP'`,'P = (3cos²θ−1)/2     ur = rᵏP     uθ = ckrᵏP′',X,1.79,w,.36,16.1);
  eq(s,T`c_1=\frac{1}{2}\quad c_3=\frac{7-4\nu}{12\nu}\quad c_{-2}=\frac{2\nu-1}{4\nu-5}\quad c_{-4}=-\frac{1}{3}`,'c₁ = 1/2     c₃ = (7−4ν)/(12ν)     c₋₂ = (2ν−1)/(4ν−5)     c₋₄ = −1/3',X,2.19,w,.57,16.2);
  eq(s,T`H=\lambda(k+2-6c_k)P`,'H = λ(k+2−6cₖ)P',X,2.80,w,.36,16.4);
  eq(s,T`\sigma_{rr}=r^{k-1}(H+2GkP)\quad \sigma_{r\theta}=Gr^{k-1}[1+c_k(k-1)]P'`,'σrr = rᵏ⁻¹(H+2GkP)     σrθ = Grᵏ⁻¹[1+cₖ(k−1)]P′',X,3.18,w,.36,15.8);
  eq(s,T`\sigma_{\theta\theta}=r^{k-1}[H+2G(P+c_kP'')]`,'σθθ = rᵏ⁻¹[H+2G(P+cₖP″)]',X,3.58,w,.34,16.0);
  eq(s,T`\sigma_{\phi\phi}=r^{k-1}[H+2G(P+c_k\cot\theta\,P')]`,'σφφ = rᵏ⁻¹[H+2G(P+cₖcotθ P′)]',X,3.96,w,.34,16.0);
  heading(s,'Product quadrature in r³, cos θ and azimuth',X,4.55,w);
  eq(s,T`w_{ijk}=w_i^G w_j^G\frac{b^3-a^3}{6}\frac{2\pi}{n_\phi}`,'wᵢⱼₖ = wᵢᴳwⱼᴳ [(b³−a³)/6] [2π/nφ]',X,4.93,w,.62,18);
  code(s,'threeRegionModeKernels  /  solveEquilibrated  /  shellQuadrature',X,5.72,w);
  heading(s,'Outer traction and Legendre reconstruction',7.11,1.41,5.60);
  fig(s,'angular',7.01,1.82,5.68,3.10);
  small(s,'6 × 6 shear-free core   ·   8 × 8 elastic core',7.21,5.00,5.42,.30,{bold:true,color:palette.blue});
  small(s,'Shear-free case: two inner traction conditions and four displacement/traction matches at the outer interface.',7.21,5.40,5.42,.60);
}

// Stage 8
{
  const s=layout(8,'Encounter describes geometric exposure. Rupture is conditional on the load and assumed strength. Healing adds further requirements.','Archived point-Weibull sweep');
  const w=6.02;
  heading(s,'Encounter and weakest-link rupture',X,1.42,w);
  eq(s,T`\mu=2nR_aA\quad P_{\mathrm{enc}}=1-e^{-\mu}`,'μ = 2nRₐA     Penc = 1 − e⁻ᵘ',X,1.80,w,.35,18);
  small(s,'encounterProbability returns 2nRₐ in m⁻². A Poisson assumption gives the at-least-one probability over area A.',X,2.19,w,.50);
  eq(s,T`H=V_{\mathrm{ref}}^{-1}\!\int_{\mathrm{shell}}(\sigma_+/\sigma_0)^m\,dV\quad P_r=1-e^{-H}`,'H = (1/Vref) ∫shell (σ₊/σ₀)ᵐ dV     Pr = 1 − e⁻ᴴ',X,2.76,w,.48,17.6);
  eq(s,T`\sigma_+=\max(\sigma_1,0)\quad \sigma_{0,\mathrm{eff}}=\sigma_0(V_{\mathrm{ref}}/V_{\mathrm{loaded}})^{1/m}`,'σ₊ = max(σ₁,0)     σ₀,eff = σ₀(Vref/Vloaded)^(1/m)',X,3.28,w,.38,16.4);
  heading(s,'Spherical-inclusion Mori–Tanaka response',X,3.89,w);
  eq(s,T`K_{\mathrm{eff}}=K_m+\frac{\sum_i f_i(K_i-K_m)A_{Ki}}{f_m+\sum_i f_i A_{Ki}}`,'Keff = Km + Σᵢ fᵢ(Kᵢ−Km)AKᵢ / (fm+Σᵢ fᵢAKᵢ)',X,4.25,w,.49,15.5);
  eq(s,T`G_{\mathrm{eff}}=G_m+\frac{\sum_i f_i(G_i-G_m)A_{Gi}}{f_m+\sum_i f_i A_{Gi}}`,'Geff = Gm + Σᵢ fᵢ(Gᵢ−Gm)AGᵢ / (fm+Σᵢ fᵢAGᵢ)',X,4.78,w,.49,15.5);
  eq(s,T`E_{\mathrm{eff}}=\frac{9K_{\mathrm{eff}}G_{\mathrm{eff}}}{3K_{\mathrm{eff}}+G_{\mathrm{eff}}}\quad\nu_{\mathrm{eff}}=\frac{3K_{\mathrm{eff}}-2G_{\mathrm{eff}}}{2(3K_{\mathrm{eff}}+G_{\mathrm{eff}})}`,'Eeff = 9KeffGeff/(3Keff+Geff)     νeff = (3Keff−2Geff)/[2(3Keff+Geff)]',X,5.33,w,.57,15.2);
  heading(s,'Conditional probability at σ₀ = 120 MPa',6.96,1.42,5.72);
  fig(s,'rupture',6.84,1.88,5.86,3.17);
  small(s,'Point model shown. The Weibull shape m changes the slope. At H = 1, Pᵣ ≈ 0.632.',7.02,5.10,5.54,.57);
  code(s,'volumetricWeibull  /  moriTanaka',7.02,5.77,5.54);
}

// Stage 9
{
  const s=layout(9,'The mean estimate gets more precise as N grows. Individual capsules still vary according to the assigned population model.','Archived MATLAB sampling');
  heading(s,'Correlated positive capsule dimensions',X,1.42,5.30);
  eq(s,T`z_2=\rho z+\sqrt{1-\rho^2}\,\xi\quad X=e^{\mu_X+s_X z}`,'z₂ = ρz + √(1−ρ²) ξ     X = exp(μX + sX z)',X,1.81,5.31,.45,17.6);
  eq(s,T`s_X^2=\ln(1+CV_X^2)\quad\mu_X=\ln(\mathbb E[X])-s_X^2/2`,'sX² = ln(1+CVX²)     μX = ln(E[X])−sX²/2',X,2.31,5.35,.38,16.6);
  eq(s,T`n=N/L^3\quad SE=s/\sqrt N\quad h_{95}=1.96s/\sqrt N`,'n = N/L³     SE = s/√N     h₉₅ = 1.96s/√N',X,2.75,5.35,.40,17);
  heading(s,'Spatial checks',X,3.45,5.30);
  body(s,'Minimum-image periodic distances. RSA hard-core exclusion. Pair correlation and Ripley’s K.',X,3.85,5.35,.72);
  code(s,'CapsulePopulation  /  monteCarloConvergence',X,4.72,5.35);
  small(s,'Assigned latent correlation ρ = 0.60. The sampled diameter–thickness correlation is about 0.589.',X,5.16,5.35,.57);
  heading(s,'Archived diameter convergence',6.14,1.42,6.56);
  fig(s,'population',6.03,1.93,6.67,2.39);
  ln(s,6.20,4.46,12.62,4.46);
  marker(s,'40.2036 µm',6.20,4.61,2.92,'mean at N = 100,000',palette.blue);
  marker(s,'0.06205 µm',9.59,4.61,2.92,'nominal 95% mean half-width',palette.teal);
  small(s,'Nominal target 40.28 µm. Saved log–log slope −0.464.',6.20,5.55,6.42,.41);
}

// Stage 10
{
  const s=layout(10,'The archived rupture response is sensitive to the assigned Weibull shape and strength scale.','Archived MATLAB sensitivity');
  heading(s,'Three ways to vary inputs',X,1.42,4.80);
  small(s,'Latin hypercube / stratify each marginal',X,1.81,4.80,.28,{bold:true});
  eq(s,T`z_{ij}=(\pi_{ij}-1+u_{ij})/N`,'zᵢⱼ = (πᵢⱼ−1+uᵢⱼ)/N',X,2.13,4.86,.33,17);
  small(s,'Morris / perturb one coordinate per step',X,2.60,4.80,.28,{bold:true});
  eq(s,T`EE_j=\frac{f(z+\delta e_j)-f(z)}{\delta}`,'EEⱼ = [f(z+δeⱼ)−f(z)]/δ',X,2.92,4.86,.56,17);
  eq(s,T`\mu_j^*=\operatorname{mean}(|EE_j|)`,'μⱼ* = mean(|EEⱼ|)',X,3.48,4.86,.33,17);
  small(s,'Sobol / separate main and interaction effects',X,3.96,4.80,.28,{bold:true});
  eq(s,T`S_j=\frac{\operatorname{mean}[y_B(y_{AB}-y_A)]}{V}`,'Sⱼ = mean[yB(yAB−yA)]/V',X,4.25,4.86,.53,16.7);
  eq(s,T`ST_j=\frac{\operatorname{mean}[(y_A-y_{AB})^2]}{2V}`,'STⱼ = mean[(yA−yAB)²]/(2V)',X,4.82,4.86,.53,16.7);
  code(s,'uncertaintyQuantification',X,5.64,4.80);
  heading(s,'Rupture sensitivity in the archived model',5.68,1.42,7.02);
  fig(s,'sensitivity',5.56,1.82,7.14,2.88);
  listRow(s,'Sobol total order, m / σ₀','0.8619875 / 0.5974154',5.75,4.87,6.91);
  listRow(s,'Morris μ*, σ₀ / m','0.04443 / 0.03307',5.75,5.34,6.91,palette.teal);
  small(s,'Rankings are conditional on the chosen inputs and distributions.',5.80,5.83,6.84,.29,{fontSize:12.5});
}

// Stage 11
{
  const s=layout(11,'The archived and desktop grids use different candidate sets and eligibility rules. Each incumbent ranks within its own design screen.','Archived + desktop calculations');
  heading(s,'Design variables and constraints',X,1.42,4.97);
  eq(s,T`\mathbf x=[D,h,n]`,'x = [D, h, n]',X,1.79,4.98,.32,17.8);
  eq(s,T`J=-(C+0.6P_r)+0.8\frac{\max(\phi-0.05,0)}{0.05}`,'J = −(C+0.6Pr) + 0.8 max(φ−0.05,0)/0.05',X,2.14,5.16,.50,16.6);
  eq(s,T`\mathbf c=[(h_{\min}-h)/\Delta h,(h-h_{\max})/\Delta h,(\phi-\phi_{\max})/\phi_{\max}]^T\leq0`,'c = [(hmin−h)/Δh, (h−hmax)/Δh, (φ−φmax)/φmax]ᵀ ≤ 0',X,2.73,5.28,.38,14.0);
  small(s,'C measures conditional coverage. The objective penalizes φ above 5%. The current feasible envelope caps φ at 20%.',X,3.21,5.08,.63);
  small(s,'Grid screens candidates. fmincon attempts local refinement. gamultiobj trades higher C against lower φ.',X,3.90,5.08,.61);
  heading(s,'Coverage versus volume fraction',6.06,1.42,6.62);
  fig(s,'design',5.95,1.83,6.72,2.42);
  small(s,'Orange crosses exceed the later ceiling or are ineligible. Open circles mark nondominated desktop rows.',6.07,4.21,6.58,.41,{fontSize:12.5});
  const table=[
    ['Saved result','D (µm)','h (µm)','n (m⁻³)','J (dimensionless)'],
    ['Archived grid incumbent','76.3636','6.0','2 × 10¹¹','−0.0007198022'],
    ['Desktop grid incumbent','60.0','7.2','1 × 10¹¹','−0.0006293867'],
  ];
  const wx=[3.46,1.60,1.61,2.00,3.40];
  table.forEach((row,j)=>{
    let x=X;
    const y=4.79+j*.335;
    rect(s,X,y,EW,.335,j===0?palette.pale:palette.white);
    ln(s,X,y,R,y,palette.line,.7);
    row.forEach((cell,k)=>{
      txt(s,cell,x+.14,y+.052,wx[k]-.27,.22,{fontSize:13.0,bold:j===0||k===0,color:j===0?palette.blue:palette.navy,align:k===0?'left':'right'});
      x+=wx[k];
    });
  });
  small(s,'Desktop grid: 27 candidates, six nondominated rows under its rules.',X+.13,5.89,EW-.25,.29,{fontSize:12.8});
}

// Stage 12
{
  const s=layout(12,'The synthetic fixture checks parameter recovery. Physical inference needs failure observations and a reviewed censoring model.','Synthetic test · illustration');
  const w=6.18;
  heading(s,'Likelihood from the load-scaled hazard',X,1.42,w);
  eq(s,T`H_i(F)=\sum_j \frac{w_{ij}}{V_{\mathrm{ref}}}\left(\frac{q_{ij}F}{\sigma_0F_{i,\mathrm{ref}}}\right)^m`,'Hᵢ(F) = Σⱼ (wᵢⱼ/Vref)[qᵢⱼ F/(σ₀Fᵢ,ref)]ᵐ',X,1.80,w,.67,17.4);
  eq(s,T`\ell_{\mathrm{exact}}=\ln(m)+\ln H(F)-\ln F-H(F)`,'ℓexact = ln m + ln H(F) − ln F − H(F)',X,2.55,w,.37,17.1);
  eq(s,T`\ell_{\mathrm{right}}=-H(F_L)\quad S(F)=e^{-H(F)}`,'ℓright = −H(FL)     S(F) = e⁻ᴴ⁽ᶠ⁾',X,2.99,w,.38,17.1);
  eq(s,T`\ell_{\mathrm{interval}}=\ln[S(F_L)-S(F_U)]`,'ℓinterval = ln[S(FL)−S(FU)]',X,3.44,w,.36,17.1);
  eq(s,T`\ell_{\mathrm{interval}}=-H(F_L)+\ln(1-e^{-\Delta H})\quad\Delta H=H(F_U)-H(F_L)`,'ℓinterval = −H(FL)+ln(1−exp(−ΔH))     ΔH = H(FU)−H(FL)',X,3.86,w,.40,15.2);
  small(s,'Using ΔH preserves precision. Applied loads are in N and reference stresses are in Pa.',X,4.39,6.13,.48);
  code(s,'WEIBULL_PARAMETER_ESTIMATION  /  fminsearch',X,4.96,6.16);
  small(s,'Fit minimizes negative summed log likelihood over log-scale and log-shape coordinates.',X,5.29,6.08,.54);
  heading(s,'How each observation enters the fit',7.10,1.42,5.58);
  const bx=8.89, br=12.55;
  ['Exact failure','Right-censored','Interval-censored'].forEach((label,j)=>{
    const y=2.08+j*.69;
    txt(s,label,7.12,y-.10,1.70,.22,{fontSize:13.0,bold:true,color:palette.navy});
    ln(s,bx,y,br,y,palette.line,1.0);
  });
  ellipse(s,10.44,2.02,.12,.12,palette.orange,palette.orange);
  small(s,'F',10.43,2.19,.45,.22,{fontSize:11.5});
  ln(s,10.24,2.77,12.49,2.77,palette.teal,2.0,{endArrowType:'triangle'});
  ellipse(s,10.186,2.716,.108,.108,palette.white,palette.teal,1.4);
  eq(s,T`F_L`,'F_L',10.20,2.90,.52,.22,11.2);
  ln(s,9.81,3.46,11.43,3.46,palette.orange,2.0);
  [9.81,11.43].forEach(x=>ln(s,x,3.36,x,3.56,palette.orange,1.35));
  eq(s,T`F_L`,'F_L',9.77,3.60,.50,.24,11.2);
  eq(s,T`F_U`,'F_U',11.40,3.60,.50,.24,11.2);
  ln(s,bx,4.00,br,4.00,palette.medium,.9,{endArrowType:'triangle'});
  small(s,'Increasing applied load F (N)',9.23,4.04,3.29,.24,{align:'right',fontSize:11.5});
  small(s,'Reproduced mathematical illustration. No experimental data.',7.10,4.35,5.58,.32,{fontSize:11.7});
  ln(s,7.10,4.77,12.63,4.77);
  small(s,'240 exact synthetic failures',7.10,4.87,5.57,.28,{fontSize:14.5,bold:true,color:palette.blue});
  marker(s,'119.9955024 MPa',7.10,5.21,3.04,'fitted scale σ₀',palette.navy);
  marker(s,'4.012323834',10.38,5.21,2.20,'fitted shape m',palette.teal);
}

// Stage 13
{
  const s=layout(13,'Conversion precedes network growth in the synthetic fit. Mechanical recovery also depends on adhesion and fracture response.','Desktop synthetic cure fixture');
  const w=6.20;
  heading(s,'Ring-opening metathesis polymerization',X,1.42,w);
  eq(s,T`\mathbf y=[\alpha,\beta,c_p,c_a,T]^T\quad k(T)=A\exp[-E_a/(RT)]`,'y = [α, β, cp, ca, T]ᵀ     k(T) = A exp[−Ea/(RT)]',X,1.81,w,.37,17.1);
  eq(s,T`\dot\alpha=k_pc_a(1-\alpha)^{n_R}\quad \dot\beta=k_xc_a\max(\alpha-\beta,0)`,'α̇ = kp ca (1−α)ⁿᴿ     β̇ = kx ca max(α−β,0)',X,2.26,w,.38,17.0);
  eq(s,T`\dot c_p=-k_ac_p\quad \dot c_a=k_ac_p-k_dc_a`,'ċp = −ka cp     ċa = ka cp − kd ca',X,2.71,w,.36,17.0);
  eq(s,T`\dot T=(Q_\alpha\dot\alpha+Q_\beta\dot\beta)/C_p-(T-T_{\mathrm{amb}})/\tau_T`,'Ṫ = (Qαα̇+Qββ̇)/Cp − (T−Tamb)/τT',X,3.15,w,.40,17.0);
  small(s,'α and β are dimensionless. cₚ and cₐ track precursor and active catalyst. T is in K.',X,3.67,w,.47);
  heading(s,'Isothermal constant-activity fit',X,4.35,w);
  eq(s,T`\alpha(t)=1-e^{-at}\quad \beta(t)=1-\frac{be^{-at}-ae^{-bt}}{b-a}`,'α(t) = 1−e⁻ᵃᵗ     β(t) = 1−(be⁻ᵃᵗ−ae⁻ᵇᵗ)/(b−a)',X,4.73,w,.66,18);
  code(s,'rompHistory / ode15s  ·  ROMP_PARAMETER_ESTIMATION',X,5.65,w);
  heading(s,'Saved synthetic conversion and network curves',7.04,1.42,5.66);
  fig(s,'cure',7.01,1.89,5.66,3.65);
  small(s,'Effective rates a ≈ 1 × 10⁻³ s⁻¹ and b ≈ 5 × 10⁻⁴ s⁻¹.',7.12,5.50,5.50,.33,{bold:true,color:palette.blue});
  small(s,'Time in seconds. Both states approach saturation.',7.12,5.91,5.50,.25,{fontSize:12.6});
}

// Stage 14
{
  const s=layout(14,'The residuals quantify self-consistency at new synthetic times. Independent material batches are needed for prediction validation.','Desktop synthetic self-consistency');
  const w=6.14;
  heading(s,'Correlated draws and held-out scoring',X,1.42,w);
  eq(s,T`\boldsymbol\Sigma=Q\Lambda Q^T\quad \mathbf x=\boldsymbol\mu+Q\Lambda^{1/2}\mathbf z`,'Σ = QΛQᵀ     x = μ + QΛ¹ᐟ²z',X,1.81,w,.41,19);
  small(s,'Σ must be symmetric and positive semidefinite. Keep calibration and evaluation batches disjoint.',X,2.26,w,.53);
  eq(s,T`\mathrm{RMSE}=\sqrt{\operatorname{mean}(e_i^2)}\quad \mathrm{MAE}=\operatorname{mean}(|e_i|)`,'RMSE = √mean(eᵢ²)     MAE = mean(|eᵢ|)',X,2.90,w,.43,17.7);
  eq(s,T`\mathrm{MARE}=\operatorname*{mean}_{y_i\ne0}\left|e_i/y_i\right|\quad e_i=\hat y_i-y_i`,'MARE = mean over yᵢ≠0 of |eᵢ/yᵢ|     eᵢ = ŷᵢ−yᵢ',X,3.39,w,.47,17.4);
  listRow(s,'RMSE','1.41607 × 10⁻¹¹',X,4.03,5.94);
  listRow(s,'MAE','1.29594 × 10⁻¹¹',X,4.43,5.94);
  listRow(s,'MARE','2.21358 × 10⁻¹¹',X,4.83,5.94);
  code(s,'propagateParameterUncertainty  /  shcHeldOutMetrics',X,5.52,w);
  heading(s,'Held-out residual across 40 synthetic times',7.01,1.42,5.66);
  fig(s,'residual',7.00,1.89,5.70,3.70);
  small(s,'Prediction minus target, dimensionless. The fixture shares the calibration model’s generating law.',7.07,5.53,5.52,.56);
}

// Stage 15
{
  const s=layout(15,'The MATLAB framework establishes a reproducible computational foundation for studying self-healing microcapsule composites, while physical material validation remains an essential next step.','Desktop analytical verification');
  heading(s,'Verification within the analytical model',X,1.40,4.72);
  body(s,'Goodier cavity, homogeneous material and shear-free core limits. Interface continuity, Legendre reconstruction, four frozen benchmarks and peak-grid refinement.',X,1.77,4.66,1.02,{fontSize:15.1});
  listRow(s,'Continuity residual','5.96 × 10⁻¹⁶',X,2.95,4.63,palette.green);
  listRow(s,'Legendre residual','2.10 × 10⁻¹⁶',X,3.32,4.63,palette.green);
  listRow(s,'Remote cond(A), raw / scaled','4.43 × 10¹⁰ / 27.24',X,3.69,4.63,palette.green);
  listRow(s,'Archived regressions in tolerance','4 / 4',X,4.06,4.63,palette.green);
  heading(s,'Validation gaps',X,4.70,4.65);
  small(s,'Shell strength, rupture, cure and recovery need physical measurements. External-solver comparison requires a matched run.',X,5.05,4.66,.82,{fontSize:13.1});
  heading(s,'Two loads produce different peak angles',5.54,1.40,7.10);
  fig(s,'peakfields',5.42,1.78,7.25,2.50);
  marker(s,'16.8008718 MPa',5.62,4.27,3.55,'Near tip, θ = 0°',palette.blue);
  marker(s,'5.5828891 MPa',9.28,4.27,3.39,'Remote load, θ = 90°',palette.teal);
  small(s,'Both maxima occur at the inner shell surface, r/b ≈ 0.8818272. Colour scales are independent.',5.62,5.16,7.04,.44);
  small(s,'The project also screened designs and exercised synthetic Weibull inference and ROMP cure.',5.62,5.67,7.04,.49,{fontSize:13.3});
}

const genRoot=path.join(root,'quality_checks');
fs.mkdirSync(genRoot,{recursive:true});
fs.writeFileSync(path.join(genRoot,'native_equations.json'),JSON.stringify(equations,null,2)+'\n');
pptx.writeFile({fileName:path.join(genRoot,'editable_layout_draft.pptx')});
