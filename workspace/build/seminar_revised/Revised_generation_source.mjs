import fs from 'node:fs/promises';
import path from 'node:path';
import { Presentation, PresentationFile } from '@oai/artifact-tool';

// Revision of the original generation source; original files are never overwritten.
const ROOT='C:/Users/Admin/Desktop/vasanth_25mem4r27';
const BUILD=path.join(ROOT,'build/seminar_revised');
const OUT=path.join(ROOT,'output/seminar_revised');
const RESEARCH=path.join(ROOT,'build/research');
const ASSETS=path.join(BUILD,'assets');
const p=Presentation.create({slideSize:{width:1280,height:720}});
p.theme.defaultFont='Times New Roman';
const slides=[];
const BLACK='#000000';
function text(slide,name,value,x,y,w,h,pt=22,bold=false){
 const s=slide.shapes.add({name,geometry:'textbox',position:{left:x,top:y,width:w,height:h},fill:'none',line:{fill:'none',width:0}});
 s.text=value;s.text.style={typeface:'Times New Roman',fontSize:`${pt}pt`,color:BLACK,bold,alignment:'left',verticalAlignment:'top',autoFit:'none',wrap:'square',insets:0};return s;
}
function label(slide,name,key,value,x,y,w,h,pt=22){return text(slide,name,[{runs:[{run:key+' ',style:{bold:true}},{run:value}]}],x,y,w,h,pt);}
function newSlide(title,pt=32,h=60){const s=p.slides.add();s.background.fill='#FFFFFF';slides.push(s);text(s,'Title',title,50,28,1180,h,pt,true);text(s,'SlideNumber',String(slides.length),1210,684,25,25,12);return s;}
async function image(slide,name,file,x,y,w,h){slide.images.add({blob:new Uint8Array(await fs.readFile(file)),contentType:'image/png',alt:name,fit:'contain',position:{left:x,top:y,width:w,height:h}});}
const cap=(s,name,t,x,y,w,h=44)=>text(s,name,t,x,y,w,h,14);

// 1. Preserve seminar identity and the original published mechanism figure.
{
 const s=newSlide('Analytical and Simulation Analysis of\nMicrocapsule-Based Self-Healing Polymer Composites',36,118);
 text(s,'Identity','Varakala Vasanth Roy (25MEM4R27) · M.Tech Machine Design\nSupervisor: Dr. Satish Ben · Department of Mechanical Engineering\nNational Institute of Technology Warangal',50,165,715,95,17);
 text(s,'Motivation','Internal microcracks reduce structural integrity.\n\nInaccessible damage is difficult to repair.\n\nEmbedded microcapsules enable local healing.\n\nActivation depends on geometry and shell mechanics.',50,280,685,257,22);
 text(s,'ResearchQuestion','How can microcapsule geometry and material properties be selected to promote crack-triggered healing?',50,552,700,115,24);
 await image(s,'Published autonomous healing concept',path.join(RESEARCH,'white_fig1.png'),790,165,430,480);
 cap(s,'Source','Source: White et al. [1], Fig. 1.\nCrack-triggered release and polymerisation.',790,650,420,44);
}
// 2. Published capsule SEM replaces the project-generated cutaway.
{
 const s=newSlide('Microcapsule-Based Self-Healing Mechanism',32);
 text(s,'Components','Polymer matrix\nProtective capsule shell\nEncapsulated healing agent\nSuitable catalyst or curing system',50,130,590,175,25);
 text(s,'Chemistry','Published example [1]: DCPD–Grubbs catalyst.\nReleased monomer undergoes ring-opening\nmetathesis polymerisation (ROMP).',50,345,610,115,22);
 await image(s,'Published epoxy-filled PMMA microcapsules',path.join(ASSETS,'ahangaran_fig1b.png'),660,125,555,365);
 cap(s,'Source','Source: Ahangaran et al. [3], Fig. 1(b).\nEpoxy-filled PMMA, not DCPD; scale bar 20 µm.',660,500,555,48);
 text(s,'Sequence','Crack initiation → capsule encounter → shell rupture → agent release\n→ crack filling → polymerisation → potential mechanical recovery',50,555,1175,78,22);
 text(s,'Conditionality','A capsule encounter does not guarantee rupture, complete filling or mechanical recovery.',50,634,1170,36,20);
 text(s,'Outline','Outline: Introduction | Problem Definition | Scope of Work | Methodology | Literature Review | References',50,681,1140,28,16);
}
// 3. Intentionally text-only: no image, numerical parameter, equation or results status.
{
 const s=newSlide('Problem Definition, Scope of Work and Proposed Methodology',32);
 text(s,'ProposedLabel','Proposed research methodology',50,100,1180,36,22,true);
 label(s,'Problem','Problem:','Shells must protect agent in manufacture and rupture under suitable crack loading. Geometry, shell properties and concentration affect activation, delivery and potential healing.',50,143,1180,80,22);
 label(s,'Objectives','Objectives:','Investigate shell stress; assess encounter and rupture; examine release and crack filling; study capsule design parameters.',50,229,1180,73,22);
 text(s,'ScopeHeading','Scope of Work',50,311,1180,35,22,true);
 label(s,'ScopeMATLAB','Analytical — MATLAB:','core–shell–matrix elasticity, crack stresses and conditional rupture.',50,351,1180,37,22);
 label(s,'ScopeMechanical','Structural — ANSYS Mechanical:','crack–capsule interaction, stress concentration and failure.',50,391,1180,37,22);
 label(s,'ScopeFluent','Flow — ANSYS Fluent:','agent release, capillary transport and liquid distribution within cracks.',50,431,1180,37,22);
 label(s,'ScopeCuring','Curing and design:','polymerisation kinetics, recovery, geometry and concentration.',50,471,1180,37,22);
 label(s,'ScopeValidation','Verification/validation:','compare with published benchmarks and available experiments.',50,511,1180,37,22);
 text(s,'WorkflowHeading','Proposed computational workflow',50,566,1180,34,20,true);
 text(s,'Workflow','Literature/material selection → geometry and analytical modelling (MATLAB)\n→ structural/fracture analysis (ANSYS Mechanical) → agent transport (ANSYS Fluent)\n→ curing and recovery assessment → parametric study/design optimization → verification/validation',50,609,1165,99,19.5);
}
// 4–8. Preserve the conventional Aim–Method–Findings academic arrangement.
{
 const s=newSlide('Paper 1: Autonomic Healing of Polymer Composites',32);
 text(s,'Bibliography','S. R. White et al., Nature, vol. 409, pp. 794–797, 2001. [1]',50,94,1180,32,17);
 label(s,'Aim','Aim:','Demonstrate autonomous crack repair in structural polymer composites.',50,130,1180,37,22);
 label(s,'Method','Method:','DCPD capsules and catalyst in epoxy; fracture tests before and after healing.',50,170,1180,37,22);
 label(s,'Findings','Findings:','Crack-triggered release; catalytic cure; up to 75% toughness recovery in reported tests.',50,210,1180,44,22);
 await image(s,'Published virgin and healed fracture response',path.join(RESEARCH,'white_fig4a.png'),70,265,515,365);
 await image(s,'Published healed fracture-surface micrograph',path.join(RESEARCH,'white_fig4b.png'),640,265,575,365);
 cap(s,'FigCaption1','Source: White et al. [1], Fig. 4(a).\nVirgin and healed load–displacement response.',70,638,535,45);
 cap(s,'FigCaption2','Source: White et al. [1], Fig. 4(b).\nHealed fracture surface; scale bar 500 µm.',640,638,575,45);
 text(s,'Relevance','Relevance: establishes capsule-based healing and the assessment of mechanical recovery.',50,684,1140,31,19);
}
{
 const s=newSlide('Paper 2: Microcapsule Size and Healing Performance',32);
 text(s,'Bibliography','J. D. Rule, N. R. Sottos and S. R. White, Polymer, vol. 48, no. 12, pp. 3520–3529, 2007. [2]',50,94,1180,32,17);
 label(s,'Aim','Aim:','Relate capsule diameter to liquid availability and healing performance.',50,130,1180,37,22);
 label(s,'Method','Method:','Compare capsule sizes and weight fractions in epoxy-based healing systems.',50,170,1180,37,22);
 label(s,'Findings','Findings:','Fixed weight fraction: liquid per crack area scales approximately linearly with diameter.',50,210,1180,43,22);
 text(s,'SupplyLimit','Insufficient liquid limits healing performance in the studied system.',50,251,1180,37,22);
 await image(s,'Published healed energy to failure versus loading',path.join(RESEARCH,'rule_fig3a.png'),50,291,555,341);
 await image(s,'Published healed peak load versus loading',path.join(RESEARCH,'rule_fig3b.png'),675,291,555,341);
 cap(s,'FigCaption','Source: Rule et al. [2], Fig. 3(a,b). Healed energy to failure and peak load versus capsule loading (wt%).',50,641,1180,29);
 text(s,'Relevance','Relevance: investigate diameter, shell thickness and concentration effects on healing-agent availability.',50,682,1140,32,19);
}
{
 const s=newSlide('Paper 3: Micromechanical Properties of PMMA Microcapsules',32);
 text(s,'Bibliography','F. Ahangaran, M. Hayaty, A. H. Navarchian and F. Picchioni, Polymer Testing, vol. 64, pp. 330–336, 2017. [3]',50,94,1180,32,17);
 label(s,'Aim','Aim:','Investigate the mechanical properties of PMMA capsule shells.',50,130,1180,37,22);
 label(s,'Method','Method:','Nanoindentation of capsules containing epoxy or mercaptan healing agents.',50,170,1180,37,22);
 label(s,'Findings','Findings:','PMMA molecular weight and core type influence shell response.',50,210,1180,37,22);
 const table=s.tables.add({rows:3,columns:2,left:50,top:294,width:480,height:139,columnWidths:[250,230],values:[['Property','Published range'],['Elastic modulus','2.386–3.495 GPa'],['Hardness','0.064–0.219 GPa']]});
 table.styleOptions={headerRow:false,bandedRows:false,bandedColumns:false};
 table.cells.block({row:0,column:0,rowCount:3,columnCount:2}).assign({fill:'#FFFFFF',textStyle:{typeface:'Times New Roman',fontSize:'20pt',color:BLACK},margins:{top:6,bottom:6,left:8,right:8}});
 table.cells.block({row:0,column:0,rowCount:1,columnCount:2}).textStyle.bold=true;
 table.borders.assign({fill:BLACK,width:0.8,style:'solid'});
 await image(s,'Published mercaptan-filled PMMA capsule SEM',path.join(ASSETS,'ahangaran_fig1c.png'),70,440,440,190);
 await image(s,'Published capsule nanoindentation curves',path.join(RESEARCH,'ahangaran_fig4.png'),585,280,645,350);
 cap(s,'SEMCaption','Source: Ahangaran et al. [3], Fig. 1(c).\nMercaptan-filled capsules; scale bar 20 µm.',50,638,495,44);
 cap(s,'PlotCaption','Source: Ahangaran et al. [3], Fig. 4.\nEpoxy/mercaptan capsule load–displacement curves.',585,638,645,44);
 text(s,'Relevance','Relevance: investigate shell deformation and rupture; elastic modulus is distinct from fracture strength.',50,684,1140,31,19);
}
{
 const s=newSlide('Paper 4: Crack–Capsule Interaction and Fracture Modelling',32);
 text(s,'Bibliography','F. A. Gilabert, D. Garoz and W. Van Paepegem, Materials & Design, vol. 130, pp. 459–478, 2017. [4]',50,94,1180,32,17);
 label(s,'Aim','Aim:','Investigate crack propagation and interaction with embedded capsules.',50,130,1180,37,22);
 label(s,'Method','Method:','Three-dimensional XFEM and cohesive-surface techniques.',50,170,1180,37,22);
 label(s,'Findings','Findings:','Geometry/interface strength affect cracking; shell rupture competes with debonding.',50,210,1180,44,22);
 await image(s,'Published polymer capsule model setup',path.join(ASSETS,'gilabert_fig15.png'),65,280,1150,352);
 cap(s,'FigCaption','Source: Gilabert et al. [4], Fig. 15. Published polymer microcapsule model geometry.\nCapsule radius, shell thickness and representative-volume dimensions are shown.',65,641,1150,44);
 text(s,'Relevance','Relevance: proposed finite-element investigation of crack–capsule interaction and shell-failure mechanisms.',50,684,1140,31,19);
}
{
 const s=newSlide('Paper 5: Experimental Tracking of Capsule Activation',32);
 text(s,'Bibliography','S. A. McDonald, S. B. Coban, N. R. Sottos and P. J. Withers, Scientific Reports, vol. 9, art. 17773, 2019. [5]',50,94,1180,32,17);
 label(s,'Aim','Aim:','Observe capsule activation, agent release and crack filling.',50,130,1180,37,22);
 label(s,'Method','Method:','Time-lapse synchrotron X-ray phase-contrast computed tomography.',50,170,1180,37,22);
 label(s,'Findings','Findings:','Capsule activation and liquid release are observable; filling is distinct from rupture.',50,210,1180,44,22);
 text(s,'Chemistry','Solvent-based system; distinct from DCPD–ROMP curing chemistry.',50,256,1180,35,20);
 await image(s,'Published 3D capsule activation and crack filling',path.join(ASSETS,'mcdonald_fig3a_step2.png'),50,298,565,330);
 await image(s,'Published reconstructed crack slice',path.join(ASSETS,'mcdonald_fig3c_step2.png'),675,298,555,330);
 const c=cap(s,'FigCaption','Source: McDonald et al. [5], Fig. 3(a,c), step 2 (cropped; CC BY 4.0).\nLeft: yellow filled capsules, grey empty regions, red filled crack. Right: blue arrows unfilled crack; yellow further discharge.',50,637,1180,45);
 c.text.get('CC BY 4.0').link={uri:'https://creativecommons.org/licenses/by/4.0/',isExternal:true};
 text(s,'Relevance','Relevance: proposed investigation of capsule activation, liquid delivery and crack filling.',50,684,1140,31,19);
}
// 9. Dedicated readable bibliography; no images or internal project documents.
{
 const s=newSlide('References',32);
 const refs=[
 '[1] S. R. White, N. R. Sottos, P. H. Geubelle, J. S. Moore, M. R. Kessler, S. R. Sriram, E. N. Brown, and S. Viswanathan, “Autonomic healing of polymer composites,” Nature, vol. 409, no. 6822, pp. 794–797, 2001. doi: 10.1038/35057232.',
 '[2] J. D. Rule, N. R. Sottos, and S. R. White, “Effect of microcapsule size on the performance of self-healing polymers,” Polymer, vol. 48, no. 12, pp. 3520–3529, 2007. doi: 10.1016/j.polymer.2007.04.008.',
 '[3] F. Ahangaran, M. Hayaty, A. H. Navarchian, and F. Picchioni, “Micromechanical assessment of PMMA microcapsules containing epoxy and mercaptan as self-healing agents,” Polymer Testing, vol. 64, pp. 330–336, 2017. doi: 10.1016/j.polymertesting.2017.10.014.',
 '[4] F. A. Gilabert, D. Garoz, and W. Van Paepegem, “Macro- and micro-modeling of crack propagation in encapsulation-based self-healing materials: Application of XFEM and cohesive surface techniques,” Materials & Design, vol. 130, pp. 459–478, 2017. doi: 10.1016/j.matdes.2017.05.050.',
 '[5] S. A. McDonald, S. B. Coban, N. R. Sottos, and P. J. Withers, “Tracking capsule activation and crack healing in a microcapsule-based self-healing polymer,” Scientific Reports, vol. 9, no. 1, art. 17773, 2019. doi: 10.1038/s41598-019-54242-7.'
 ];
 for(let i=0;i<refs.length;i++){
  const sh=text(s,`Reference_${i+1}`,refs[i],50,130+i*110,1180,100,18);
  const doi=refs[i].match(/doi: (.+)\.$/)[1];sh.text.get(doi).link={uri:'https://doi.org/'+doi,isExternal:true};
 }
}
await fs.mkdir(OUT,{recursive:true});
await (await PresentationFile.exportPptx(p)).save(path.join(BUILD,'candidate.pptx'));
await fs.writeFile(path.join(BUILD,'equations.json'),'[]');
await fs.writeFile(path.join(BUILD,'source_content.json'),JSON.stringify(p.toProto(),null,2));
console.log('Revised exactly '+slides.length+' slides; project results and internal citations removed.');
