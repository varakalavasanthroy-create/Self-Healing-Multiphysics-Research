"""Native transcript residual extraction; no fabricated convergence history."""
import re,csv,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];BASE=ROOT/'simulation_capsule_healing/v20261109_01'
def extract(name):
    if not re.fullmatch('[a-z0-9_]{1,50}',name):raise ValueError('Invalid run ID')
    folder=BASE/'fluent'/name;rows={};steps=[];last=None;converged=False
    number=r'([0-9.+eE-]+)'
    pattern=re.compile(r'^\s*(\d+)\s+'+number+r'\s+'+number+r'\s+'+number+r'\s+\d+:\d+:\d+')
    for line in (folder/'native.trn').read_text(errors='replace').splitlines():
        match=pattern.match(line)
        if match:
            last=[int(match[1]),*[float(match[i]) for i in (2,3,4)]];rows[last[0]]=last
        if 'solution is converged' in line:converged=True
        match=re.match(r'Flow time = ([0-9.eE+-]+)s, time step = (\d+)',line)
        if match:
            if last is None:raise ValueError('Step has no extracted native residual')
            steps.append([int(match[2]),float(match[1]),*last,converged]);converged=False
    def write(file,header,data):
        with (folder/file).open('x',newline='') as f:w=csv.writer(f);w.writerow(header);w.writerows(data)
    write('native_scaled_residual_history.csv',['iteration','continuity','x_velocity','y_velocity'],rows.values())
    write('native_step_end_residuals.csv',['step','physical_time_s','iteration','continuity','x_velocity','y_velocity','native_converged'],steps)
    result={'execution_id':name,'date':'2026-11-09','source':'native.trn','residual_units':'Native Fluent scaled residuals (dimensionless), not physical error bounds','unique_iteration_records':len(rows),'physical_steps':len(steps),'unconverged_steps':[int(x[0]) for x in steps if not x[-1]],'max_step_end_residuals':[max(x[j] for x in steps) for j in (3,4,5)] if steps else None}
    result['passed']=bool(steps) and not result['unconverged_steps'] and all(x<=1.0001e-5 for x in result['max_step_end_residuals'])
    with (folder/'native_residual_check.json').open('x') as f:json.dump(result,f,indent=2)
    print(json.dumps(result,indent=2));return result
if __name__=='__main__':extract(sys.argv[1])
