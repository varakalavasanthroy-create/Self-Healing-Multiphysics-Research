# Restore the Stage 6C6 H3 contact settings after the CDB import translation.
# Only this new Mechanical project is changed. The IDs were independently
# read from the first Mechanical-generated deck before authoring this snippet.
import os
from traceback import format_exc

model = ExtAPI.DataModel.Project.Model
analysis = model.Analyses[0]
path = os.path.join(stage_path, "prism_mechanical_restored.dat")
if os.path.exists(path):
    raise RuntimeError("Refusing to replace the restored input file")
with open(os.path.join(stage_path, "prism_restore.log"), "w") as log:
    try:
        snippet = analysis.AddCommandSnippet()
        snippet.Name = "Restore Stage 6C6 H3 pure Lagrange contact"
        snippet.Input = """! H3 terminal comparison, N and mm. Contact type/real = 2.
FINISH
/PREP7
ETCON,OFF
KEYOPT,1,2,0
KEYOPT,2,2,4
KEYOPT,2,3,0
KEYOPT,2,4,0
KEYOPT,2,12,0
KEYOPT,2,15,1
RMODIF,2,4,-5e-7
RMODIF,2,24,-1e-6
FINISH
/SOLU
EQSLV,SPARSE
NROPT,FULL
CNVTOL,F,2,1e-5,2,1e-6
NEQIT,40
"""
        cfg = analysis.AnalysisSettings
        cfg.StepEndTime = Quantity("3 [s]")
        log.write("Time control properties: %s\n" %
            [x for x in dir(cfg) if "TimeStep" in x or "Substep" in x or "SolverType" in x])
        analysis.WriteInputFile(path)
        log.write("input written = %s\n" % os.path.isfile(path))
        snippet.Activate()
    except Exception:
        log.write(format_exc())
