"""Fixed-operation adapters. No scripts accepted from messages or case parameters."""
import subprocess
from pathlib import Path

def matlab_probe(executable,output):
    # Generated path is a local output location, escaped for MATLAB string syntax.
    p=str(Path(output).resolve()).replace("'","''").replace('\\','/')
    expression="v=ver; r=struct('version',version,'toolboxes',{v},'arithmetic',sum((1:10).^2)); f=fopen('"+p+"','w'); fprintf(f,'%s',jsonencode(r)); fclose(f); assert(r.arithmetic==385);"
    return subprocess.run([str(executable),'-batch',expression],capture_output=True,text=True,timeout=180)

def mapdl_bar(case,output):
    from ansys.mapdl.core import launch_mapdl
    solver=launch_mapdl(exec_file=r'C:\Program Files\ANSYS Inc\v261\ansys\bin\winx64\ANSYS261.exe',
        run_location=str(output),jobname='elastic',nproc=2,mode='grpc',start_timeout=90,
        additional_switches='-m 1024',override=False)
    try:
        solver.clear(); solver.prep7(); solver.et(1,'LINK180'); solver.mp('EX',1,case.modulus_mpa)
        solver.sectype(1,'LINK'); solver.secdata(case.area_mm2)
        for i in range(case.elements+1): solver.n(i+1,i*case.length_mm/case.elements,0,0)
        for i in range(case.elements): solver.e(i+1,i+2)
        solver.d('ALL','UY',0); solver.d('ALL','UZ',0); solver.d(1,'UX',0)
        solver.f(case.elements+1,'FX',case.force_n); solver.finish()
        solver.slashsolu(); solver.antype('STATIC'); solver.solve(); solver.finish()
        solver.post1(); solver.set('LAST')
        return float(solver.get_value('NODE',case.elements+1,'U','X'))
    finally: solver.exit()

def dpf_probe(result):
    from ansys.dpf import core as dpf
    model=dpf.Model(str(result)); field=model.results.displacement().eval()[0]
    return {'nodes':len(field.scoping.ids),'max_displacement_mm':float(abs(field.data).max())}
