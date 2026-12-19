const fs = require('node:fs');
const path = require('node:path');
const { createRequire } = require('node:module');
const previous = path.resolve(__dirname,'../../MATLAB_15_STAGE_PRESENTATION/scripts/package.json');
const previousRequire = createRequire(previous);
function dep(id) {
  try { return require(id); } catch (error) {
    if(error.code !== 'MODULE_NOT_FOUND') throw error;
    return previousRequire(id);
  }
}
const PptxGenJS=dep('pptxgenjs');
const { mathjax }=dep('mathjax-full/js/mathjax.js');
const { TeX }=dep('mathjax-full/js/input/tex.js');
dep('mathjax-full/js/input/tex/ams/AmsConfiguration.js');
const { STATE }=dep('mathjax-full/js/core/MathItem.js');
const { liteAdaptor }=dep('mathjax-full/js/adaptors/liteAdaptor.js');
const { RegisterHTMLHandler }=dep('mathjax-full/js/handlers/html.js');
const { SerializedMmlVisitor }=dep('mathjax-full/js/core/MmlTree/SerializedMmlVisitor.js');

const root=path.resolve(__dirname,'..');
const qa=path.join(root,'quality_checks');
const manifest=JSON.parse(fs.readFileSync(path.join(root,'Figure_Source_Manifest.json'),'utf8'));
const pptx=new PptxGenJS();
pptx.layout='LAYOUT_WIDE';
pptx.title='Self-Healing Microcapsule Composites';
pptx.subject='MATLAB-based analysis and optimization';
pptx.theme={headFontFace:'Times New Roman',bodyFontFace:'Times New Roman',lang:'en-US'};
const W=40/3, X=.56, R=W-X, WIDTH=R-X;
const FONT='Times New Roman', S=pptx.ShapeType;
const T=String.raw;
let stage=0;
const equations={};
RegisterHTMLHandler(liteAdaptor());
const texDoc=mathjax.document('',{InputJax:new TeX({packages:['base','ams']})});
const visitor=new SerializedMmlVisitor();

function text(s,value,x,y,w,h,opts={}) {
  s.addText(value,{x,y,w,h,margin:0,fontFace:FONT,fontSize:24,
    color:'000000',valign:'mid',wrap:true, ...opts});
}
function equation(s,latex,plain,x,y,w,h,fs=23,opts={}) {
  const id='MATH_'+stage+'_'+(Object.keys(equations).length+1);
  const mathML=visitor.visitTree(texDoc.convert(latex,{display:false,end:STATE.COMPILED}));
  if(/<merror/.test(mathML)) throw new Error(latex+' '+mathML);
  equations[id]={mml:mathML,tex:latex,plain,fontSize:fs,align:opts.align||'left',slide:stage};
  text(s,plain,x,y,w,h,{fontSize:fs,objectName:id,wrap:false,...opts});
}
function line(s,x1,y1,x2,y2,opts={}) {
  s.addShape(S.line,{
    x:Math.min(x1,x2),y:Math.min(y1,y2),w:Math.abs(x2-x1),h:Math.abs(y2-y1),
    flipV:(x2-x1)*(y2-y1)<0,line:{color:'000000',width:1.2,...opts},
  });
}
function ellipse(s,x,y,d,fill='000000',weight=1.2) {
  s.addShape(S.ellipse,{x,y,w:d,h:d,fill:{color:fill},line:{color:'000000',width:weight}});
}
function fig(s,key,x,y,w,h) {
  const asset=manifest.figures[key];
  const [pw,ph]=asset.pixels;
  const k=Math.min(w/pw,h/ph);
  s.addImage({path:path.join(root,asset.path),x:x+(w-pw*k)/2,y:y+(h-ph*k)/2,w:pw*k,h:ph*k,
    objectName:'Figure_'+key,altText:asset.procedure||key});
}
function slide(i,ref) {
  stage=i;
  const s=pptx.addSlide();
  s.background={color:'FFFFFF'};
  text(s,manifest.mapping[i-1].title,X,.33,WIDTH,.63,
    {fontSize:i===1?40:34,bold:true,objectName:'TITLE',wrap:false});
  text(s,ref,X,7.16,WIDTH-.45,.21,{fontSize:12.5,wrap:false});
  text(s,String(i),R-.38,7.13,.38,.25,{fontSize:13,align:'right',wrap:false});
  return s;
}
function caption(s,t,x,y,w,h=.42,opts={}) {
  text(s,t,x,y,w,h,{fontSize:18,...opts});
}
function main(s,t,y,opts={}) {
  text(s,t,X,y,WIDTH,.45,{fontSize:24,...opts});
}

// 1. Motivation
{
  const s=slide(1,'MATLAB Engineering Report, §1.  Capsule cutaway, ti.pdf, p. 203.');
  text(s,'MATLAB-based analysis\nand optimization',X,1.20,5.72,.93,
    {fontSize:28,objectName:'SUBTITLE',wrap:true});
  text(s,'A crack approaching a microcapsule changes the stress in its shell.',X,2.26,5.80,.95,{fontSize:27});
  text(s,'Shell rupture can release the healing agent into the crack.',X,3.43,5.80,.90,{fontSize:26});
  text(s,'The model predicts shell stress, rupture probability and curing behaviour.',X,4.60,5.80,.99,{fontSize:26});
  fig(s,'cutaway',6.53,1.15,6.21,5.47);
  caption(s,'Shell (orange) and healing-agent core (blue)',6.81,6.58,5.65,.30,{align:'center'});
}

// 2. Execution record
{
  const s=slide(2,'MATLAB Engineering Report, §2.  Accepted desktop execution and verification records.');
  const steps=['Configuration','MATLAB\nfunctions','Numerical\nsolver','Result\nexport','Verification'];
  const starts=[.57,3.08,5.58,8.08,10.59];
  for(let i=0;i<steps.length;i++){
    text(s,steps[i],starts[i],2.03,2.13,.93,{fontSize:25,align:'center'});
    if(i<4) line(s,starts[i]+2.10,2.50,starts[i]+2.50,2.50,{endArrowType:'triangle'});
  }
  main(s,'The desktop run completed 18 software phases.',3.77,{fontSize:28,align:'center'});
  main(s,'All 92 required software checks passed.',4.39,{fontSize:28,bold:true,align:'center'});
  main(s,'Two optional tests were excluded. The Simulink comparison was not executed.',5.28,
    {fontSize:21,align:'center'});
}

// 3. Computational sequence
{
  const s=slide(3,'MATLAB Engineering Report, §3.  Archived capsule placement, ti.pdf, p. 35.');
  const chain=['Capsule geometry','Crack-tip stresses','Shell stresses','Conditional rupture',
    'Statistical analysis','Design optimization','Cure and verification'];
  chain.forEach((word,j)=>{
    text(s,word,.86,1.30+j*.74,5.40,.43,{fontSize:25});
    if(j<chain.length-1) line(s,.99,1.77+j*.74,.99,1.98+j*.74,{endArrowType:'triangle'});
  });
  fig(s,'population3d',6.28,1.11,6.1,5.66);
  caption(s,'64 simulated centres in a 400 µm cube. Crack plane at z = 200 µm.',5.65,6.77,7.11,.28,
    {align:'center',fontSize:17,wrap:false});
}

// 4. Capsule dimensions
{
  const s=slide(4,'MATLAB Engineering Report, §4, Eqs. (1–2).  Section based on ti.pdf, pp. 2, 203.');
  equation(s,T`b=\frac D2,\quad a=b-h`,'b = D/2, a = b − h',X,1.22,5.20,.54,24);
  equation(s,T`V_{\mathrm{core}}=\frac{4\pi a^3}{3}`,'Vcore = 4πa³/3',X,1.91,5.20,.62,24);
  equation(s,T`V_{\mathrm{shell}}=\frac{4\pi(b^3-a^3)}{3}`,'Vshell = 4π(b³−a³)/3',X,2.63,5.20,.62,24);
  equation(s,T`\phi=\frac{n\pi D^3}{6}`,'φ = nπD³/6',X,3.33,5.20,.61,24);
  caption(s,'n is the capsule number density.',X,4.07,5.15,.36,{fontSize:19});
  s.addTable([
    ['Region','Elastic input (GPa)','Poisson’s ratio'],
    ['Matrix','E = 3.40','0.35'],
    ['Shell','E = 3.12','0.37'],
    ['Core','K = 1.50','—'],
  ],{x:X,y:4.76,w:5.56,h:1.56,fontFace:FONT,fontSize:16.7,color:'000000',fill:'FFFFFF',
    colW:[1.28,2.16,2.12],rowH:.39,margin:[.03,.10,.03,.10],border:{type:'solid',pt:.65,color:'8A8A8A'}});
  const cx=9.41, cy=3.45, b=1.78, a=b*17.76/20.14;
  ellipse(s,cx-b,cy-b,2*b,'D8D8D8');
  ellipse(s,cx-a,cy-a,2*a,'FFFFFF');
  ellipse(s,cx-.031,cy-.031,.062);
  line(s,cx,cy,cx+a,cy,{endArrowType:'triangle'});
  line(s,cx,cy,cx-1.26,cy-1.257,{beginArrowType:'triangle'});
  line(s,cx-b,cy+1.01,cx-b,5.67,{color:'555555',width:.8});
  line(s,cx+b,cy+1.01,cx+b,5.67,{color:'555555',width:.8});
  line(s,cx-b,5.58,cx+b,5.58,{beginArrowType:'triangle',endArrowType:'triangle'});
  equation(s,T`D=40.28\,\mu\mathrm m`,'D = 40.28 µm',7.66,5.75,3.52,.39,23,{align:'center'});
  equation(s,T`a=17.76\,\mu\mathrm m`,'a = 17.76 µm',9.34,3.57,2.44,.34,20);
  equation(s,T`b=20.14\,\mu\mathrm m`,'b = 20.14 µm',8.62,2.32,2.45,.40,20);
  line(s,cx+a,cy,cx+b,cy,{width:1.5});
  line(s,cx+b,cy,11.45,3.12);
  equation(s,T`h=2.38\,\mu\mathrm m`,'h = 2.38 µm',11.50,2.94,1.29,.37,18);
  caption(s,'Core',8.73,4.30,1.50,.36,{align:'center',fontSize:21});
  caption(s,'Shell',11.48,4.45,1.04,.30,{fontSize:20});
  line(s,10.66,4.72,11.32,4.61);
  caption(s,'Matrix',11.65,1.58,1.05,.35,{fontSize:21});
}

// 5. Incident Williams field
{
  const s=slide(5,'MATLAB Engineering Report, §5, Eq. (6).  Williams plot reconstructed from ti.pdf, p. 3 sources.');
  const w=4.04;
  equation(s,T`p=\frac{K_I}{\sqrt{2\pi r}}`,'p = KI/√(2πr)',X,1.23,w,.66,27);
  equation(s,T`\sigma_{xx}=pc(1-sS)`,'σxx = pc(1−sS)',X,2.02,w,.42,23);
  equation(s,T`\sigma_{yy}=pc(1+sS)`,'σyy = pc(1+sS)',X,2.56,w,.42,23);
  equation(s,T`\sigma_{xy}=pcsC`,'σxy = pcsC',X,3.09,w,.42,23);
  caption(s,'c, s are cos and sin of θ/2.\nC, S use the angle 3θ/2.',X,3.64,w,.78,{fontSize:19.5});
  caption(s,'Plane strain (ν = 0.35)',X,4.60,w,.34,{fontSize:21});
  equation(s,T`\sigma_{zz}=\nu(\sigma_{xx}+\sigma_{yy})`,'σzz = ν(σxx+σyy)',X,5.00,w,.41,22);
  fig(s,'williams',4.38,1.09,8.39,4.73);
  equation(s,T`K_I=0.4213\,\mathrm{MPa}\sqrt{\mathrm m}\qquad r=201.4\,\mu\mathrm m\qquad p\approx11.84\,\mathrm{MPa}`,
    'KI = 0.4213 MPa√m     r = 201.4 µm     p ≈ 11.84 MPa',X,5.95,WIDTH,.51,25);
  main(s,'Within the asymptotic field, stress rises as the crack-tip distance decreases.',6.56,{fontSize:21});
}

// 6. Three-region solution
{
  const s=slide(6,'MATLAB Engineering Report, §6, Eq. (9).  Original radial profiles, ti.pdf, p. 7.');
  const w=4.02;
  caption(s,'Hydrostatic component',X,1.28,w,.35,{fontSize:21,bold:true});
  equation(s,T`u_r=Ar+\frac{B}{r^2}`,'ur = Ar + B/r²',X,1.72,w,.65,23);
  equation(s,T`\sigma_{rr}=3KA-\frac{4GB}{r^3}`,'σrr = 3KA − 4GB/r³',X,2.49,w,.66,23);
  equation(s,T`\sigma_{\theta\theta}=\sigma_{\phi\phi}=3KA+\frac{2GB}{r^3}`,'σθθ = σφφ = 3KA + 2GB/r³',X,3.26,w,.66,22.5);
  text(s,'Match radial displacement and normal traction at both interfaces.',X,4.19,w,.92,{fontSize:22.5});
  caption(s,'Core–shell at r = a\nShell–matrix at r = b',X,5.26,w,.83,{fontSize:21});
  fig(s,'radial',4.47,1.09,8.31,4.91);
  caption(s,'The plotted radial and hoop stresses include directional loading.',4.63,6.14,8.06,.56,
    {fontSize:20.5,align:'center'});
}

// 7. Modal solution and reconstruction
{
  const s=slide(7,'MATLAB Engineering Report, §§6–7, Eqs. (14–16).  Original traction curves, ti.pdf, p. 6.');
  const w=4.40;
  equation(s,T`P=P_2(\cos\theta)=\frac{3\cos^2\theta-1}{2}`,'P = P₂(cosθ) = (3cos²θ−1)/2',X,1.21,w,.59,22);
  equation(s,T`u_r=r^kP,\quad u_\theta=c_kr^kP'`,'ur = rᵏP, uθ = cₖrᵏP′',X,1.91,w,.40,22);
  caption(s,'Elastic equilibrium gives k = 1, 3, −2, −4.',X,2.38,w,.32,{fontSize:18.5});
  equation(s,T`c_1=\frac{1}{2},\quad c_3=\frac{7-4\nu}{12\nu}`,'c₁ = 1/2, c₃ = (7−4ν)/(12ν)',X,2.78,w,.62,22);
  equation(s,T`c_{-2}=\frac{2\nu-1}{4\nu-5},\quad c_{-4}=-\frac{1}{3}`,'c₋₂ = (2ν−1)/(4ν−5), c₋₄ = −1/3',X,3.45,w,.63,22);
  equation(s,T`H=\lambda(k+2-6c_k)P`,'H = λ(k+2−6cₖ)P',X,4.23,w,.43,23);
  caption(s,'Shear-free core',X,4.83,w,.32,{fontSize:21,bold:true});
  caption(s,'Two inner traction conditions\nFour outer matching conditions',X,5.22,4.03,.86,{fontSize:20});
  fig(s,'angular',4.77,1.10,8.00,4.81);
  caption(s,'The Legendre fit overlays radial traction. Integrate the reconstructed shell stress with volume weights for rupture.',4.91,6.02,7.75,.90,
    {fontSize:20,align:'left'});
}

// 8. Weakest-link rupture
{
  const s=slide(8,'MATLAB Engineering Report, §8, Eqs. (17–18).  Point-law curves reconstructed from ti.pdf, p. 9 sources.');
  const w=3.96;
  equation(s,T`H=\frac{1}{V_{\mathrm{ref}}}\int_{\mathrm{shell}}\left(\frac{\sigma_+}{\sigma_0}\right)^m\,dV`,
    'H = (1/Vref) ∫ (σ₊/σ₀)ᵐ dV',X,1.22,w,.85,23);
  equation(s,T`P_r=1-e^{-H}`,'Pr = 1−e⁻ᴴ',X,2.22,w,.48,24);
  equation(s,T`\sigma_+=\max(\sigma_1,0)`,'σ₊ = max(σ₁,0)',X,2.86,w,.49,23);
  caption(s,'Poisson encounter assumption',X,3.59,w,.38,{fontSize:21,bold:true});
  equation(s,T`P_{\mathrm{enc}}=1-e^{-2nR_aA}`,'Penc = 1−e^(−2nRaA)',X,4.09,w,.48,23);
  caption(s,'Mori–Tanaka gives effective composite moduli.',X,4.81,w,.78,{fontSize:20});
  fig(s,'weibull',4.40,1.11,8.38,4.81);
  main(s,'Encounter is geometric. Rupture depends on stress and strength.',6.09,{fontSize:23});
  main(s,'Healing requires agent release and curing.',6.57,{fontSize:22});
}

// 9. Population convergence
{
  const s=slide(9,'MATLAB Engineering Report, §9.  Archived population convergence, ti.pdf, p. 133.');
  fig(s,'monte_carlo',X,1.12,WIDTH,3.89);
  equation(s,T`z_2=\rho z+\sqrt{1-\rho^2}\,\xi\qquad X=\exp(\mu_X+s_Xz)\qquad SE=\frac{s}{\sqrt N}`,
    'z₂ = ρz + √(1−ρ²)ξ     X = exp(μX + sXz)     SE = s/√N',X,5.08,WIDTH,.65,24);
  main(s,'100,000 samples     Mean diameter 40.2036 µm     Nominal 95% half-width 0.06205 µm',5.86,
    {fontSize:22.5,bold:true});
  main(s,'More samples improve the estimated mean. Individual capsule sizes still vary.',6.52,{fontSize:21.5});
}

// 10. Sensitivity
{
  const s=slide(10,'MATLAB Engineering Report, §10, Eq. (22).  Archived Sobol and Morris results, ti.pdf, p. 135.');
  fig(s,'sensitivity',X,1.11,WIDTH,3.89);
  equation(s,T`ST_j=\frac{\operatorname{mean}[(y_A-y_{AB})^2]}{2V}`,
    'STj = mean[(yA−yAB)²]/(2V)',X,5.05,6.0,.67,23);
  equation(s,T`EE_j=\frac{f(z+\delta e_j)-f(z)}{\delta}`,
    'EEj = [f(z+δej)−f(z)]/δ',6.66,5.05,6.0,.67,23);
  caption(s,'Total order   Shape 0.862, scale 0.597',X,5.94,6.01,.43,{fontSize:22.3,bold:true});
  caption(s,'Morris μ*   Scale 0.04443, shape 0.03307',6.66,5.94,6.00,.43,{fontSize:22.3,bold:true});
  main(s,'The ranking applies to the archived rupture model and its assigned uncertainty distributions.',6.53,{fontSize:20.5});
}

// 11. Candidate trade-off
{
  const s=slide(11,'MATLAB Engineering Report, §§11–11.1, Eqs. (23–24).  Design screens, ti.pdf, p. 129.');
  fig(s,'design',X,1.09,WIDTH,3.77);
  equation(s,T`\mathbf x=[D,h,n],\quad \phi=\frac{n\pi D^3}{6}`,
    'x = [D,h,n], φ = nπD³/6',X,4.97,5.48,.64,23);
  equation(s,T`J=-(C+0.6P_r)+0.8\frac{\max(\phi-0.05,0)}{0.05}`,
    'J = −(C+0.6Pr)+0.8 max(φ−0.05,0)/0.05',5.68,4.97,7.07,.64,22.5);
  main(s,'The volume penalty starts above 5%. The current volume ceiling is 20%.',5.74,{fontSize:22});
  main(s,'The desktop grid returned six nondominated designs from 27 candidates.',6.22,{fontSize:23,bold:true});
  caption(s,'C is conditional coverage. The archive and desktop use separate scenarios and axis scales.',X,6.75,WIDTH,.25,{fontSize:17});
}

// 12. Strength estimation and censoring
{
  const s=slide(12,'MATLAB Engineering Report, §12, Eqs. (26–27).  Desktop synthetic fit, Phase 11.');
  const w=5.85;
  equation(s,T`\ell_{\mathrm{exact}}=\ln H'(F)-H(F)`,'ℓexact = ln H′(F) − H(F)',X,1.56,w,.55,24);
  equation(s,T`\ell_{\mathrm{right}}=-H(F_L)`,'ℓright = −H(FL)',X,2.47,w,.55,24);
  equation(s,T`\ell_{\mathrm{interval}}=\ln[S(F_L)-S(F_U)]`,'ℓinterval = ln[S(FL)−S(FU)]',X,3.39,w,.55,24);
  equation(s,T`S(F)=e^{-H(F)}`,'S(F) = e^(−H(F))',X,4.25,w,.49,22);
  const lx=6.29, ax=8.88, end=12.70, e=.12;
  [['Exact failure',1.83],['Right-censored',2.75],['Interval-censored',3.67]].forEach(([label,y])=>{
    caption(s,label,lx,y-.19,2.59,.38,{fontSize:20.5});
    line(s,ax,y,end,y,{color:'A0A0A0',width:.8});
  });
  ellipse(s,10.64-e/2,1.83-e/2,e);
  equation(s,'F','F',10.58,1.99,.35,.26,17);
  line(s,10.30,2.75,12.67,2.75,{width:1.7,endArrowType:'triangle'});
  ellipse(s,10.30-e/2,2.75-e/2,e,'FFFFFF');
  equation(s,'F_L','FL',10.23,2.91,.47,.26,17);
  line(s,9.78,3.67,11.65,3.67,{width:1.9});
  for(const xx of [9.78,11.65]) line(s,xx,3.54,xx,3.80);
  equation(s,'F_L','FL',9.70,3.85,.46,.27,17);
  equation(s,'F_U','FU',11.58,3.85,.46,.27,17);
  line(s,ax,4.31,end,4.31,{endArrowType:'triangle'});
  caption(s,'Applied load F (N)',9.56,4.41,3.10,.33,{align:'right'});
  caption(s,'Explanatory diagram of censoring',lx,4.85,6.37,.37,{fontSize:17.5,align:'right'});
  main(s,'Strength scale and shape fitted to 240 exact synthetic failures',5.70,{fontSize:24});
  equation(s,T`\sigma_0=119.996\,\mathrm{MPa}\qquad m=4.0123`,
    'σ₀ = 119.996 MPa     m = 4.0123',X,6.20,WIDTH,.56,27);
}

// 13. Synthetic kinetics
{
  const s=slide(13,'MATLAB Engineering Report, §13, Eqs. (28, 31).  Saved synthetic cure states, ti.pdf, p. 139.');
  const w=4.29;
  equation(s,T`\dot\alpha=k_pc_a(1-\alpha)^{n_R}`,'α̇ = kp ca (1−α)ⁿᴿ',X,1.44,w,.50,23);
  equation(s,T`\dot\beta=k_xc_a\max(\alpha-\beta,0)`,'β̇ = kx ca max(α−β,0)',X,2.11,w,.49,22.5);
  caption(s,'Constant-activity synthetic fit',X,2.92,w,.36,{fontSize:20.5,bold:true});
  equation(s,T`\alpha(t)=1-e^{-at}`,'α(t) = 1−e⁻ᵃᵗ',X,3.45,w,.49,23);
  equation(s,T`\beta(t)=1-\frac{be^{-at}-ae^{-bt}}{b-a}`,
    'β(t) = 1−(be⁻ᵃᵗ−ae⁻ᵇᵗ)/(b−a)',X,4.02,w,.73,23);
  caption(s,'The curves describe chemical state. Mechanical recovery requires separate evidence.',X,5.05,3.78,1.13,{fontSize:20});
  fig(s,'cure',4.47,1.14,8.30,4.78);
  main(s,'Conversion precedes network growth in the fitted synthetic model.',6.50,{fontSize:24});
}

// 14. Held-out residual
{
  const s=slide(14,'MATLAB Engineering Report, §14, Eq. (32).  Desktop held-out residual, ti.pdf, p. 139.');
  const w=4.77;
  equation(s,T`e_i=\hat y_i-y_i`,'ei = ŷi−yi',X,1.38,w,.47,25);
  equation(s,T`\mathrm{RMSE}=\sqrt{\operatorname{mean}(e_i^2)}`,'RMSE = √mean(ei²)',X,2.07,w,.57,23);
  equation(s,T`\mathrm{MAE}=\operatorname{mean}(|e_i|)`,'MAE = mean(|ei|)',X,2.83,w,.50,23);
  caption(s,'40 held-out synthetic times',X,3.57,w,.40,{fontSize:22,bold:true});
  for(const [j,name,value] of [[0,'RMSE','1.41607'],[1,'MAE','1.29594'],[2,'MARE','2.21358']]) {
    equation(s,T`\mathrm{${name}}=${value}\times10^{-11}`,
      name+' = '+value+' × 10⁻¹¹',X,4.17+j*.50,w,.43,22);
  }
  fig(s,'residual',4.57,1.15,8.18,4.79);
  main(s,'The errors check synthetic self-consistency. Independent experimental batches were unavailable.',6.49,
    {fontSize:21.5});
}

// 15. Paired loading cases
{
  const s=slide(15,'MATLAB Engineering Report, §§15–15.1.  Contours from saved Phase 4 arrays, ti.pdf, p. 137.');
  fig(s,'principal_stress',X,1.04,WIDTH,3.88);
  equation(s,T`\sigma_{1,\max}=16.8009\,\mathrm{MPa},\quad\theta=0^\circ`,
    'σ₁,max = 16.8009 MPa, θ = 0°',.81,4.97,5.82,.43,23,{align:'center'});
  equation(s,T`\sigma_{1,\max}=5.5829\,\mathrm{MPa},\quad\theta=90^\circ`,
    'σ₁,max = 5.5829 MPa, θ = 90°',6.80,4.97,5.74,.43,23,{align:'center'});
  caption(s,'Contour labels are in MPa. Both crosses mark sampled peaks at r/b ≈ 0.8818272.',X,5.51,WIDTH,.38,
    {align:'center',fontSize:20});
  caption(s,'Analytical limits satisfied. Four archived benchmarks passed. Interface residual ≈ 5.96 × 10⁻¹⁶.',X,5.98,WIDTH,.41,
    {fontSize:19.8});
  text(s,'The MATLAB calculations reproduce analytical benchmarks. Experimental validation of capsule rupture, curing and mechanical recovery remains necessary.',
    X,6.47,WIDTH,.56,{fontSize:20.5});
}

async function write() {
  fs.mkdirSync(qa,{recursive:true});
  fs.writeFileSync(path.join(qa,'equations.json'),JSON.stringify(equations,null,2)+'\n');
  await pptx.writeFile({fileName:path.join(qa,'editable_layout.pptx')});
}
write().catch(err=>{console.error(err);process.exitCode=1;});
