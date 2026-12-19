import fs from 'node:fs/promises';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import { Presentation, PresentationFile } from '@oai/artifact-tool';

// Reproducible source. All dimensions are CSS pixels (96 dpi); fonts use points.
const ROOT=path.dirname(fileURLToPath(import.meta.url));
const BUILD=path.join(ROOT,'build');
await fs.mkdir(BUILD,{recursive:true});
const OUT=path.join(ROOT,'output');
const research=path.join(ROOT,'assets/research');
const project=path.join(ROOT,'assets/project');
const p=Presentation.create({slideSize:{width:1280,height:720}});
p.theme.defaultFont='Times New Roman';
const slides=[];
const equations=[];
const BLACK='#000000';

function text(slide,name,value,x,y,w,h,pt=22,bold=false){
  const s=slide.shapes.add({name,geometry:'textbox',position:{left:x,top:y,width:w,height:h},fill:'none',line:{fill:'none',width:0}});
  s.text=value;
  s.text.style={typeface:'Times New Roman',fontSize:`${pt}pt`,color:BLACK,bold,alignment:'left',verticalAlignment:'top',autoFit:'none',wrap:'square',insets:0};
  return s;
}
function label(slide,name,key,value,x,y,w,h,pt=22){
  return text(slide,name,[{runs:[{run:key+' ',style:{bold:true}},{run:value}]}],x,y,w,h,pt);
}
function equation(slide,name,runs,x,y,w,h,pt=24){
  text(slide,name,runs.map(r=>r.text).join(''),x,y,w,h,pt);
  equations.push({slide:slides.length,name,runs,pt});
}
function newSlide(title,pt=32,h=60){
  const s=p.slides.add(); s.background.fill='#FFFFFF';slides.push(s);
  text(s,'Title',title,50,28,1180,h,pt,true);
  text(s,'SlideNumber',String(slides.length),1210,684,25,25,12);
  return s;
}
async function image(slide,name,file,x,y,w,h){
  slide.images.add({blob:new Uint8Array(await fs.readFile(file)),contentType:'image/png',alt:name,fit:'contain',position:{left:x,top:y,width:w,height:h}});
}
const cap=(s,name,t,x,y,w,h=40)=>text(s,name,t,x,y,w,h,14);

// Slide 1: the opening combines seminar identity and motivation, as requested.
{
 const s=newSlide('Analytical and Simulation Analysis of\nMicrocapsule-Based Self-Healing Polymer Composites',36,118);
 text(s,'Identity','Varakala Vasanth Roy (25MEM4R27) · M.Tech Machine Design\nSupervisor: Dr. Satish Ben · Department of Mechanical Engineering\nNational Institute of Technology Warangal',50,165,715,95,17);
 text(s,'Motivation','Internal microcracks weaken polymer composites.\n\nInaccessible damage is difficult to repair.\n\nEmbedded microcapsules enable local repair.',50,280,680,215,24);
 text(s,'ResearchQuestion','Can microcapsule geometry and mechanical properties be selected to promote crack-triggered healing?',50,530,700,115,24);
 await image(s,'Published crack-triggered autonomic healing concept',path.join(research,'white_fig1.png'),790,165,430,480);
 cap(s,'Source','Source: White et al. [1], Fig. 1.\nCrack-triggered release and polymerisation.',790,650,420,44);
 text(s,'Takeaway','Local repair can reach inaccessible internal damage.',50,668,705,30,18);
}
// Slide 2: physical regions, conditional mechanism, and integrated outline.
{
 const s=newSlide('Microcapsule-Based Autonomous Healing Mechanism',32);
 text(s,'Regions','1. Polymer matrix\n\n2. Protective capsule shell\n\n3. Encapsulated healing agent',50,120,500,203,25);
 equation(s,'Eq_recovery',[{text:'η',italic:true},{text:'K',sub:true},{text:' = '},{text:'K',italic:true},{text:'I,healed',sub:true},{text:' / '},{text:'K',italic:true},{text:'I,virgin',sub:true}],50,325,530,48,26);
 text(s,'RecoveryDefinition','Matched Mode I fracture recovery;\nnotation follows the seminar report [P].',50,380,520,65,20);
 text(s,'Chemistry','Published example [1]: DCPD + Grubbs catalyst\nRing-opening metathesis polymerisation (ROMP)',50,450,610,70,22);
 await image(s,'Original MATLAB capsule cutaway',path.join(project,'image-1-1.png'),665,107,555,375);
 cap(s,'Source','Source: MATLAB Engineering Report [P], §1; ti.pdf, p. 203.\nShell (orange), liquid core (blue); surrounding matrix.',665,490,555,44);
 text(s,'Sequence','Crack initiation → capsule encounter → shell rupture → agent release\n→ polymerisation → potential mechanical recovery',50,555,1165,75,22);
 text(s,'Conditionality','Each step is conditional: an encounter alone does not establish rupture or healing.',50,630,1170,35,20);
 text(s,'Outline','Outline: Introduction • Problem and methodology • Five-paper literature review • Implications and references',50,678,1140,28,15);
}
// Slide 3: project mechanics and the boundary between calculations and validation.
{
 const s=newSlide('Predicting Microcapsule Activation and Healing Performance',32);
 text(s,'Problem','Protect the agent in processing; enable crack-triggered rupture.',50,112,540,83,23);
 text(s,'Objectives','Objectives: shell stresses; encounter and rupture; geometry and concentration; delivery and curing; constrained design screening.',50,207,540,112,22);
 equation(s,'Eq_geometry',[{text:'a',italic:true},{text:' = '},{text:'D',italic:true},{text:'/2 − '},{text:'h',italic:true}],50,332,480,44,25);
 equation(s,'Eq_stress',[{text:'p',italic:true},{text:' = '},{text:'K',italic:true},{text:'I',sub:true},{text:' / √(2π'},{text:'r',italic:true},{text:')'}],50,379,480,44,25);
 equation(s,'Eq_weibull',[{text:'P',italic:true},{text:'r',sub:true},{text:' = 1 − exp(−'},{text:'H',italic:true},{text:')'}],50,426,480,44,25);
 text(s,'VariableDefinitions','a: core radius; D: diameter; h: shell thickness\np: Mode I stress scale; H: Weibull hazard',50,474,555,55,17);
 await image(s,'Original MATLAB analytical near-tip shell stress',path.join(project,'matlab_near_tip_shell_stress.png'),630,112,600,393);
 text(s,'Peak','MATLAB analytical peak: 16.8009 MPa\nInner shell surface; specified near-tip loading case',650,505,570,70,20);
 cap(s,'Source','Source: MATLAB Engineering Report [P], §15.1, Fig. 6 (near-tip panel).\nNominal D = 40.28 µm; h = 2.38 µm. Calculation, not a measurement.',630,585,600,50);
 text(s,'Workflow','Geometry → MATLAB elasticity → rupture\n→ population/design → transport/curing\n→ validation',50,542,560,90,18);
 text(s,'Status','Completed: MATLAB mechanics, rupture/population/design screening; synthetic cure/inference.\nNext: matched ANSYS/Fluent verification and physical validation; benchmark trials exist.',50,643,1165,65,19);
}
// Conventional literature review layout: heading, citation, Aim/Method/Findings, figures, relevance.
{
 const s=newSlide('Paper 1: Autonomic Healing of Polymer Composites',32);
 text(s,'Bibliography','S. R. White et al., Nature, vol. 409, pp. 794–797, 2001. [1]',50,94,1180,32,17);
 label(s,'Aim','Aim:','Demonstrate autonomous crack repair in a structural polymer.',50,140,1180,35,22);
 label(s,'Method','Method:','DCPD microcapsules and catalyst in epoxy; fracture experiments.',50,183,1180,35,22);
 label(s,'Findings','Findings:','Catalytic polymerisation; up to 75% toughness recovery under the reported conditions.',50,226,1180,42,22);
 await image(s,'Virgin and self-healed fracture response',path.join(research,'white_fig4a.png'),80,284,490,335);
 await image(s,'Healed fracture surface micrograph',path.join(research,'white_fig4b.png'),650,295,530,319);
 cap(s,'FigCaption1','Source: White et al. [1], Fig. 4(a).\nVirgin and self-healed load–displacement response.',80,626,500,45);
 cap(s,'FigCaption2','Source: White et al. [1], Fig. 4(b).\nPolymer film on the healed fracture surface; scale bar 500 µm.',650,626,540,45);
 text(s,'Relevance','Relevance: physical basis for capsule activation, ROMP curing and fracture recovery.',50,678,1140,30,19);
}
{
 const s=newSlide('Paper 2: Microcapsule Size and Healing Performance',32);
 text(s,'Bibliography','J. D. Rule, N. R. Sottos and S. R. White, Polymer, vol. 48, no. 12, pp. 3520–3529, 2007. [2]',50,94,1180,32,17);
 label(s,'Aim','Aim:','Relate capsule diameter and crack size to agent supply and recovery.',50,139,1180,35,22);
 label(s,'Method','Method:','Compare DCPD capsule sizes and weight fractions in epoxy.',50,181,1180,35,22);
 label(s,'Findings','Findings:','Fixed weight fraction: liquid per crack area scales approximately linearly with diameter.',50,223,1180,35,22);
 text(s,'SupplyCaveat','Insufficient liquid limits recovery; select size and concentration together.',50,263,1180,34,22);
 await image(s,'Healed energy to failure versus capsule weight loading',path.join(research,'rule_fig3a.png'),55,310,515,307);
 await image(s,'Healed peak load versus capsule weight loading',path.join(research,'rule_fig3b.png'),675,310,515,307);
 cap(s,'FigCaption','Source: Rule et al. [2], Fig. 3(a,b). Healed energy to failure and peak load versus capsule loading (wt%).',50,620,1180,29);
 equation(s,'Eq_core',[{text:'Project geometry:  '},{text:'V',italic:true},{text:'core',sub:true},{text:' = 4π'},{text:'a',italic:true},{text:'3',sup:true},{text:'/3;    φ = '},{text:'n',italic:true},{text:'π'},{text:'D',italic:true},{text:'3',sup:true},{text:'/6'}],50,653,670,43,21);
 text(s,'Relevance','Relevance: screen D, h and number density n.\nWeight and volume fractions are distinct.',735,653,470,56,17);
}
{
 const s=newSlide('Paper 3: Micromechanical Properties of PMMA Microcapsules',32);
 text(s,'Bibliography','F. Ahangaran, M. Hayaty, A. H. Navarchian and F. Picchioni, Polymer Testing, vol. 64, pp. 330–336, 2017. [3]',50,94,1180,32,17);
 label(s,'Aim','Aim:','Measure the mechanical response of PMMA capsule shells.',50,140,1180,35,22);
 label(s,'Method','Method:','Nanoindentation and experimental design; epoxy or mercaptan cores.',50,182,1180,35,22);
 label(s,'Findings','Findings:','Shell response depends on PMMA molecular weight and core type.',50,224,1180,35,22);
 const vals=[['Property','Published [3]','MATLAB [P]'],['Modulus (GPa)','2.386–3.495','3.12'],['Hardness (GPa)','0.064–0.219','Not assigned']];
 const table=s.tables.add({rows:3,columns:3,left:50,top:333,width:530,height:160,columnWidths:[180,184,166],values:vals});
 table.styleOptions={headerRow:false,bandedRows:false,bandedColumns:false};
 table.cells.block({row:0,column:0,rowCount:3,columnCount:3}).assign({fill:'#FFFFFF',textStyle:{typeface:'Times New Roman',fontSize:'18pt',color:BLACK},margins:{top:8,bottom:8,left:8,right:8}});
 table.cells.block({row:0,column:0,rowCount:1,columnCount:3}).textStyle.bold=true;
 table.borders.assign({fill:BLACK,width:0.8,style:'solid'});
 text(s,'CalibrationCaveat','The nominal 3.12 GPa lies within the literature range.\nThis is not formulation-specific calibration.',50,520,530,108,21);
 await image(s,'Nanoindentation load-displacement response',path.join(research,'ahangaran_fig4.png'),625,289,600,340);
 cap(s,'FigCaption','Source: Ahangaran et al. [3], Fig. 4.\nEpoxy-filled and mercaptan-filled PMMA capsule indentation.',625,634,600,44);
 text(s,'Relevance','Relevance: literature reference for elastic shell inputs; modulus does not determine fracture strength.',50,678,1140,30,19);
}
{
 const s=newSlide('Paper 4: Crack–Capsule Interaction and Fracture Modelling',32);
 text(s,'Bibliography','F. A. Gilabert, D. Garoz and W. Van Paepegem, Materials & Design, vol. 130, pp. 459–478, 2017. [4]',50,94,1180,32,17);
 label(s,'Aim','Aim:','Predict polymer crack–capsule interaction.',50,140,1180,35,22);
 label(s,'Method','Method:','Three-dimensional XFEM and cohesive surfaces.',50,182,1180,35,22);
 label(s,'Findings','Findings:','Geometry and interface strength govern competing rupture and debonding.',50,224,1180,35,22);
 await image(s,'Competing shell breakage and interface debonding',path.join(research,'gilabert_fig19.png'),65,280,760,348);
 equation(s,'Eq_equilibrium',[{text:'div σ = 0'}],875,320,350,45,25);
 equation(s,'Eq_elasticity',[{text:'σ = λ tr(ε)'},{text:'I',italic:true},{text:' + 2'},{text:'G',italic:true},{text:'ε'}],875,375,350,45,24);
 text(s,'AnalyticalScope','MATLAB: core–shell–matrix\nelasticity, prescribed load.\nCrack paths and debonding\nneed separate modelling.',875,445,350,150,20);
 cap(s,'FigCaption','Source: Gilabert et al. [4], Fig. 19. Polymer microcapsule model.\nShell breakage (left) and interface debonding (right).',65,632,780,45);
 text(s,'Relevance','Relevance: matched finite-element verification; quantitative agreement is not yet established.',50,678,1140,30,19);
}
{
 const s=newSlide('Paper 5: Capsule Activation and Crack Healing',32);
 text(s,'Bibliography','S. A. McDonald, S. B. Coban, N. R. Sottos and P. J. Withers, Scientific Reports, vol. 9, art. 17773, 2019. [5]',50,94,1180,32,17);
 label(s,'Aim','Aim:','Observe activation and liquid release.',50,140,675,35,22);
 label(s,'Method','Method:','Time-lapse synchrotron phase-contrast CT.',50,181,675,35,22);
 label(s,'Findings','Findings:','Rupture and crack filling can be tracked separately.',50,222,675,75,22);
 text(s,'ChemistryCaveat','Solvent-based system; not DCPD-ROMP verification.',50,302,680,35,20);
 await image(s,'Observed capsule activation and crack path',path.join(research,'mcdonald_fig3c_step2.png'),795,131,425,227);
 cap(s,'FigCaption','Source: McDonald et al. [5], Fig. 3(c), step 2 (cropped).\nBlue arrows: unfilled crack; yellow: further discharge.\nScale bar 500 µm; CC BY 4.0.',770,360,460,75);
 text(s,'ResearchRelevance','Relevance: separate encounter, rupture, delivery and recovery.\nValidate mechanics and supply before predicting recovery.',50,345,700,65,18);
 text(s,'ReferencesHeading','References',50,415,1180,31,19,true);
 const refs=[
 '[1] S. R. White, N. R. Sottos, P. H. Geubelle, J. S. Moore, M. R. Kessler, S. R. Sriram, E. N. Brown, and S. Viswanathan, “Autonomic healing of polymer composites,” Nature, vol. 409, pp. 794–797, 2001. doi: 10.1038/35057232.',
 '[2] J. D. Rule, N. R. Sottos, and S. R. White, “Effect of microcapsule size on the performance of self-healing polymers,” Polymer, vol. 48, no. 12, pp. 3520–3529, 2007. doi: 10.1016/j.polymer.2007.04.008.',
 '[3] F. Ahangaran, M. Hayaty, A. H. Navarchian, and F. Picchioni, “Micromechanical assessment of PMMA microcapsules containing epoxy and mercaptan as self-healing agents,” Polymer Testing, vol. 64, pp. 330–336, 2017. doi: 10.1016/j.polymertesting.2017.10.014.',
 '[4] F. A. Gilabert, D. Garoz, and W. Van Paepegem, “Macro- and micro-modeling of crack propagation in encapsulation-based self-healing materials: Application of XFEM and cohesive surface techniques,” Materials & Design, vol. 130, pp. 459–478, 2017. doi: 10.1016/j.matdes.2017.05.050.',
 '[5] S. A. McDonald, S. B. Coban, N. R. Sottos, and P. J. Withers, “Tracking capsule activation and crack healing in a microcapsule-based self-healing polymer,” Scientific Reports, vol. 9, art. 17773, 2019. doi: 10.1038/s41598-019-54242-7.',
 '[P] V. V. Roy, MATLAB Engineering Report, §§1, 4, 15.1; MATLAB Self-Healing 15-Stage Original Figures, slides 1, 4, 15; seminar report, §§3.1, 3.6–3.7, 2026.'
 ];
 let y=448;
 refs.forEach((r,i)=>{
  const shape=text(s,`Reference_${i+1}`,r,50,y,1180,43,14);
  if(i<5){const doi=r.match(/doi: ([^.]+(?:\.[^ ]+)+)\.$/)?.[1]; if(doi)shape.text.get(doi).link={uri:'https://doi.org/'+doi,isExternal:true};}
  y+=43;
 });
}
await fs.mkdir(OUT,{recursive:true});
await (await PresentationFile.exportPptx(p)).save(path.join(BUILD,'candidate.pptx'));
await fs.writeFile(path.join(BUILD,'equations.json'),JSON.stringify(equations,null,2));
await fs.writeFile(path.join(BUILD,'source_content.json'),JSON.stringify(p.toProto(),null,2));
for(let i=0;i<slides.length;i++){
 const blob=await p.export({slide:slides[i],format:'png',scale:1});
 await fs.writeFile(path.join(BUILD,`draft-${String(i+1).padStart(2,'0')}.png`),new Uint8Array(await blob.arrayBuffer()));
}
console.log('Authored exactly '+slides.length+' editable slides.');
