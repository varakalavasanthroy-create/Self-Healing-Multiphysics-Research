"""Render actual MATLAB results; no synthetic values are generated here."""
import csv
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
data = json.loads((ROOT / 'results/connected_results.json').read_text(encoding='utf-8'))
assert len(data['scenarios']) == 4 and all(x['passed'] for x in data['checks'])
m = data['mechanics']
rows = []
for s in data['scenarios']:
    rows.append({k: s[k] for k in ['name', 'deliveredVolume_m3', 'filledFraction',
        'wettedAreaFraction', 'flowStop_s', 'peakFlow_m3_s', 'alpha', 'beta', 'gel_s',
        'stopReason', 'fluxRelativeError']})
with (ROOT / 'results/scenario_summary.csv').open('w', newline='', encoding='utf-8') as f:
    writer = csv.DictWriter(f, fieldnames=list(rows[0]))
    writer.writeheader()
    writer.writerows(rows)

template = r'''<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>Self-healing • Connected assessment</title>
<style>
:root{--ink:#162d44;--muted:#53667b;--line:#ccd9df;--blue:#176b94;--orange:#a84b12;--green:#08705e;--purple:#7050a4}*{box-sizing:border-box}body{margin:0;background:#f0f5f6;color:var(--ink);font:15px/1.55 system-ui,sans-serif}main{max-width:1280px;margin:auto;padding:28px}header{border-top:7px solid var(--green);padding:22px;background:white}h1{font-size:30px;line-height:1.2;margin:8px 0}h2{font-size:19px;margin:0 0 12px}h3{font-size:16px;margin:0}p{margin:8px 0}.eyebrow{letter-spacing:2px;text-transform:uppercase;color:var(--green);font-size:12px}.status{display:inline-block;background:#fff0df;color:#8c3d09;padding:4px 10px;font-size:12px;border-radius:4px}.flow{display:flex;gap:8px;flex-wrap:wrap;margin:18px 0}.flow span{background:#dcece8;padding:8px 12px}.toolbar{display:flex;gap:15px;align-items:center;flex-wrap:wrap;margin:18px 0}select,button{padding:10px;border:1px solid #819aa6;background:white;color:var(--ink);font:inherit}.grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:16px}.card,section{background:white;padding:20px;border:1px solid var(--line)}.card{border-top:4px solid var(--blue)}.card:nth-child(2){border-top-color:var(--purple)}.card:nth-child(3){border-top-color:var(--green)}.number{font-size:30px;line-height:1.3;font-weight:650;margin:12px 0}.small{font-size:13px;color:var(--muted)}section{margin:18px 0}.tablewrap{overflow-x:auto}table{width:100%;border-collapse:collapse;font-size:13px}th,td{text-align:left;padding:12px;border-bottom:1px solid var(--line);vertical-align:top}th{background:#eaf0f3}details{margin:12px 0}summary{cursor:pointer;color:var(--blue);font-weight:600}.charts{display:grid;grid-template-columns:1fr 1fr;gap:20px}.plot{height:260px;position:relative}a{color:#145c86}code{white-space:normal}.note{padding:13px;background:#fff1df;border-left:4px solid var(--orange)}@media(max-width:800px){main{padding:12px}.grid,.charts{grid-template-columns:1fr}h1{font-size:24px}}@media print{body{background:white}.toolbar button{display:none}section,.card{break-inside:avoid}main{padding:0}}
.toolbar select{max-width:100%;min-width:0}.charts>div,.plot{min-width:0}.plot canvas{max-width:100%}
</style></head><body><main>
<header><div class="eyebrow">Epoxy / PMMA shell / proposed DCPD core</div><h1>One model. Visible assumptions.</h1><p>Matrix loading → capsule initiation → assumed hydraulic access → finite release → cure → candidate fracture recovery</p><span class="status">Target formulation OPEN · experimental validation pending</span><p class="small" id="stamp"></p></header>
<div class="flow"><span>1 · Loading</span><span>2 · Rupture probability</span><span>3 · Release & filling</span><span>4 · Cure</span><span>5 · Recovery</span></div>
<div class="toolbar"><label for="scenario">Calculated scenario</label><select id="scenario"></select><button onclick="window.print()">Print / save PDF</button><a href="results/connected_results.json">Raw MATLAB output</a></div>
<div class="note" id="scope"></div>
<div class="grid"><article class="card"><h2>Rupture mechanics</h2><div class="number" id="stress"></div><p>Sampled maximum shell tensile stress</p><p id="prob"></p><p class="small">Calculated under local uniform tensor loading. Weibull σ₀ = 120 MPa, m = 4 and fixed V₀ are assumed. σ₀ is not deterministic strength.</p></article>
<article class="card"><h2>Release & transport</h2><div class="number" id="volume"></div><p>Delivered liquid</p><p id="fill"></p><p id="stop" class="small"></p></article>
<article class="card"><h2>Candidate recovery</h2><div class="number" id="recovery"></div><p>Mode-I fracture-energy ratio</p><p id="cure"></p><p class="small">Synthetic bond/energy law. Target I/II/III recovery remains unidentified. Volume filling and mechanical recovery are different outputs.</p></article></div>
<section><h2>Applied load and rupture threshold</h2><div id="loading"></div><p class="note" id="threshold"></p><p class="small">The fixed-crack idealization cannot establish a stable tensile rupture load beyond matrix crack initiation. No deterministic PMMA rupture strength is available.</p></section>
<section><h2>Calculated histories</h2><p class="small">Flow uses an early-time axis; cure/recovery continue after release stops. Hover for exact values. These are computed scenario outputs.</p><div class="charts"><div><h3>Liquid volume • pL</h3><div class="plot"><canvas id="flowChart"></canvas></div></div><div><h3>Cure and Mode-I recovery • fraction</h3><div class="plot"><canvas id="cureChart"></canvas></div></div></div><p id="chartNote" class="small"></p></section>
<section><h2>Stage results, provenance and outstanding inputs</h2><div class="tablewrap"><table><thead><tr><th>Stage / status</th><th>Calculated result</th><th>Input basis</th><th>Target requirement</th></tr></thead><tbody id="stages"></tbody></table></div></section>
<section><h2>What the literature supplies</h2><p>PMMA E = 3.12 GPa is a provisional transfer from n-octadecane capsules. D = 40.28 μm and t = 2.38 μm are source working points, not a calibrated joint target specimen.</p><p>Shell's 94% DCPD sheet supplies μ = 0.004 Pa·s at 20°C for the separate nonreacting comparison. The 0.008 Pa·s baseline, γ = 0.032 N/m, θ = 25° and 2 μm neck remain scenario assumptions.</p><p>The external rheology example reports a 19.7 min crossover at 55°C and 0.04 wt% catalyst. It is a separate formulation reference; no target catalyst is selected.</p><details><summary>Equations used</summary><p>K = Yσ∞√(πa); G = K²/E′; h(ℓ) = 8K/E′ √(ℓ/2π).</p><p>H = ∫[max(σ₁,0)/σ₀]ᵐ dV/V₀; Pᶠ = 1 − exp(−H).</p><p>Q = max(Δp,0)/[μ(Rneck + ∫12/(bh³)dℓ)]; Δpγ = 2γ cosθ/h; dV/dt = Q.</p><p>α̇ = kₚcₐ(1−α)ⁿ; β̇ = kₓcₐ max(α−β,0). μ = μref (1−β/βgel)⁻ˢ before gel.</p><p>Gc,h,i = Gc,res,i + fA ηadh ΔGc,max,i [max(β−βbond,0)/(1−βbond)]ᵖⁱ; ηG,i = Gc,h,i/Gc,v,i.</p></details><a href="SCIENTIFIC_AUDIT.md">Scientific audit and source links</a></section>
<section><h2>Verification and limits</h2><p id="verification"></p><p class="small">New checks cover direct tensor load scaling, Weibull hazard scaling and inversion, finite-supply conservation, intact/closed negative controls, analytic first-order conversion and area-limited recovery. Earlier framework audit: 16 independent / 53 regression tests. ANSYS is deferred. This dashboard does not turn synthetic coefficients into measured material properties.</p></section>
<footer class="small">MATLAB calculation → embedded JSON → offline dashboard. Change physical inputs in runConnectedAssessment.m and rerun; the selector switches recorded calculations.</footer>
</main><script>__CHART_LIBRARY__</script><script>
const DATA=__DATA__;
const m=DATA.mechanics, el=id=>document.getElementById(id), fmt=(v,n=3)=>v===null?'unidentified':Number(v).toPrecision(n), pct=v=>fmt(100*v)+'%';
let charts=[]; const colors=['#176b94','#7050a4','#08705e'];
function line(id,series,xlabel){const c=new Chart(el(id),{type:'line',data:{datasets:series.map((s,i)=>({label:s.name,data:s.x.map((x,j)=>({x,y:s.y[j]})),borderColor:colors[i],pointRadius:0,borderWidth:2}))},options:{animation:false,responsive:true,maintainAspectRatio:false,parsing:false,scales:{x:{type:'linear',title:{display:true,text:xlabel}},y:{beginAtZero:true}},plugins:{legend:{display:true}}}});charts.push(c);}
function render(){const i=Number(el('scenario').value),s=DATA.scenarios[i]; charts.forEach(c=>c.destroy());charts=[];
el('scope').textContent=i===1?'Conditional on rupture AND a connected 2 μm neck. Synthetic cure and recovery coefficients are explicit hypotheses; the low rupture probability is reported separately.':i===3?'External grade-viscosity comparison: nonreacting liquid at 20°C; target grade is still OPEN. Wetting, neck, geometry and density remain assumed.':'Negative control: zero release/flow/recovery under the stated intact or closed-path condition. Crack-site conversion is not applicable without delivered agent.';
el('stress').textContent=fmt(m.sampledShellPeak_Pa/1e6)+' MPa';el('prob').textContent='Assumed rupture probability: '+pct(m.assumedWeibullPf);
el('volume').textContent=fmt(s.deliveredVolume_m3*1e15)+' pL';el('fill').textContent='Volume filling '+pct(s.filledFraction)+' · wetted area '+pct(s.wettedAreaFraction);el('stop').textContent=s.stopReason+' · '+fmt(s.flowStop_s)+' s · max Q '+fmt(s.peakFlow_m3_s)+' m³/s';
el('recovery').textContent=pct(s.etaG[0]);el('cure').textContent=s.alpha===null?'No released-agent cure on the interface.':'Conversion α = '+fmt(s.alpha)+' · network β = '+fmt(s.beta)+' · gel '+(s.gel_s===null?'not reached':fmt(s.gel_s)+' s');
el('loading').textContent='KI '+fmt(m.KI_Pa_sqrt_m/1e6)+' MPa√m · applied G '+fmt(m.G_PlaneStrain_J_m2)+' J/m² · remote matrix stress '+fmt(m.remoteStress_Pa/1e6)+' MPa · force '+fmt(m.illustrativeForce_N)+' N for assumed 10 mm² area, a = 1 mm, Y = 1. Shell amplification '+fmt(m.stressAmplification)+'.';
el('threshold').textContent='Formal 50% Weibull rupture quantile: '+fmt(m.formalRemoteStressAtPfTarget_Pa/1e6)+' MPa remote stress. Matrix crack initiation: '+fmt(m.matrixCriticalRemoteStress_Pa/1e6)+' MPa. '+(m.formalThresholdExceedsMatrixKIc?'The quantile exceeds matrix KIc: it is an inadmissible fixed-crack extrapolation, not an achieved stable rupture load.':'Within the assumed matrix initiation limit.');
const recovery=s.etaG.map(pct).join(' / '), gc=s.healedGc_J_m2.map(v=>fmt(v)).join(' / ');
const rows=[['Fracture · calculated',fmt(m.G_PlaneStrain_J_m2)+' J/m² applied; GIc '+fmt(m.GIc_PlaneStrain_J_m2)+' J/m²','Baseline E, ν, KIc; illustrative specimen','Actual dimensions, load/rate and matrix properties'],['Rupture · conditional',pct(m.assumedWeibullPf)+'; shell '+fmt(m.sampledShellPeak_Pa/1e6)+' MPa','Three-region elasticity; assumed σ₀, m, fixed V₀','Target shell failure and competing debond; rupture neck is separate'],['Flow · calculated / conditional',fmt(s.deliveredVolume_m3)+' m³; '+pct(s.filledFraction)+' filled','LEFM gap, available finite core, vented gas, assumed neck/wetting; μ '+fmt(s.viscosity_Pa_s)+' Pa·s','Actual connectivity, neck, contact, grade/temperature/wetting'],['Cure · '+(s.alpha===null?'not applicable':'calculated / illustrative'),s.alpha===null?'No liquid on interface':'α '+fmt(s.alpha)+'; β '+fmt(s.beta),'Synthetic effective kₚcₐ = 0.001/s; kₓcₐ = 0.0005/s (zero for nonreacting case)','Select formulation; fit activity, DSC/FTIR and rheology'],['Recovery · conditional',gc+' J/m²; ηG I/II/III: '+recovery,'Area derived from front; synthetic ΔGc, p, adhesion; II/III virgin energies synthetic','Target mode-specific cohesive/fracture properties and bonding']];
el('stages').innerHTML=rows.map(r=>'<tr>'+r.map(x=>'<td>'+x+'</td>').join('')+'</tr>').join('');
let ix=s.time_s.map((t,j)=>({t,j})).filter(x=>x.t<=s.flowStop_s*1.001);if(!ix.length)ix=[{t:0,j:0}];
line('flowChart',[{name:'Delivered volume (pL)',x:ix.map(x=>x.t),y:ix.map(x=>s.volume_m3[x.j]*1e15)}],'Time after access (s)');
const recI=s.etaGHistory.map(r=>r[0]);line('cureChart',[{name:'α',x:s.cureTime_s,y:s.conversion},{name:'β',x:s.cureTime_s,y:s.network},{name:'ηG,I',x:s.cureTime_s,y:recI}],'Time (s)');el('chartNote').textContent=s.assumptions;
}
DATA.scenarios.forEach((s,i)=>{let o=document.createElement('option');o.value=i;o.textContent=s.name;el('scenario').append(o)});el('scenario').value=1;el('scenario').onchange=render;el('stamp').textContent='Computed '+DATA.generatedUTC+' · MATLAB '+DATA.matlabVersion;el('verification').textContent=DATA.checks.filter(c=>c.passed).length+' / '+DATA.checks.length+' integration scenario groups passed all assertions in this execution. Target calibration: NOT ESTABLISHED.';render();
</script></body></html>'''
library = (ROOT / 'chart.umd.min.js').read_text(encoding='utf-8')
assert 'Chart.js v4.5.1' in library
html = template.replace('__CHART_LIBRARY__', library.replace('</script', '<\\/script'))
html = html.replace('__DATA__', json.dumps(data, ensure_ascii=False, allow_nan=False).replace('</', '<\\/'))
(ROOT / 'dashboard.html').write_text(html, encoding='utf-8')

text = ['# Executed connected assessment', '', 'All outputs are conditional; target formulation/calibration remain OPEN.', '',
    f"Applied KI: {m['KI_Pa_sqrt_m']/1e6:.4f} MPa sqrt(m); G: {m['G_PlaneStrain_J_m2']:.5f} J/m2.",
    f"Assumed a=1 mm, Y=1, area=10 mm2: remote stress {m['remoteStress_Pa']/1e6:.5f} MPa; force {m['illustrativeForce_N']:.4f} N.",
    f"Shell peak {m['sampledShellPeak_Pa']/1e6:.5f} MPa; assumed Pf={m['assumedWeibullPf']:.9f}.",
    f"Formal Pf=50% remote stress {m['formalRemoteStressAtPfTarget_Pa']/1e6:.5f} MPa exceeds matrix critical {m['matrixCriticalRemoteStress_Pa']/1e6:.5f} MPa: fixed-crack extrapolation invalid.", '',
    '| Scenario | Delivered pL | Volume fill % | Wetted area % | Flow stop s | etaG,I % |',
    '|---|---:|---:|---:|---:|---:|']
for s in data['scenarios']:
    text.append(f"| {s['name']} | {s['deliveredVolume_m3']*1e15:.6g} | {s['filledFraction']*100:.6g} | {s['wettedAreaFraction']*100:.6g} | {s['flowStop_s']:.6g} | {s['etaG'][0]*100:.6g} |")
text += ['', 'Recovery results use synthetic parameters and are conditional on the selected access branch. They are not target-material predictions.', '',
    'See SCIENTIFIC_AUDIT.md for derivations, assumptions, source conditions and parameter gaps.']
(ROOT / 'RESULTS.md').write_text('\n'.join(text)+'\n', encoding='utf-8')
manifest = []
for p in sorted(ROOT.rglob('*')):
    if p.is_file() and p.name != 'MANIFEST.json':
        manifest.append({'path':str(p.relative_to(ROOT)), 'sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
(ROOT / 'MANIFEST.json').write_text(json.dumps(manifest, indent=2), encoding='utf-8')
print('Built offline dashboard, scenario CSV, results report and manifest from MATLAB execution.')
