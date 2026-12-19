"""Prepare only new Workbench model copies. This file performs no solves."""
import os
from traceback import format_exc

model = ExtAPI.DataModel.Project.Model
owner = os.path.normcase(stage_path)

def read(name):
    with open(os.path.join(stage_path,name)) as f:
        return f.read()

def check_directory(analysis):
    directory = os.path.normcase(os.path.abspath(str(analysis.WorkingDir)))
    if not directory.startswith(os.path.normcase(os.path.abspath(stage_path))+os.sep):
        raise RuntimeError("Mechanical working directory is outside the new project: "+directory)

deck = os.path.join(stage_path, case_label+"_MECHANICAL_PREPARED.dat")
if os.path.exists(deck):
    raise RuntimeError("Refusing to replace previously prepared input")

with open(os.path.join(stage_path,case_label+"_MECHANICAL_PREP.log"),"w") as log:
    try:
        source=model.Analyses[0]
        check_directory(source)
        if case_label=="PRISM":
            if str(source.Solution.ObjectState)!="Solved":
                raise RuntimeError("The H3 archived solution is not present in the open copy")
            prior=next(x for x in source.Children if x.Name=="Restore Stage 6C6 H3 pure Lagrange contact")
            analysis=model.AddStaticStructuralAnalysis()
            analysis.Name="H3 positive-opening load variant"
            check_directory(analysis)
            command=analysis.AddCommandSnippet()
            command.Name="Verified contact formulation and manufactured load variant"
            command.Input=prior.Input.replace("ETCON,OFF","ETCON,OFF\nSHPP,WARN") + "\n" + read("PRISM_POSITIVE_OPEN_LOADS.apdl")
            analysis.AnalysisSettings.StepEndTime=Quantity("3 [s]")
        elif case_label=="HERTZ":
            analysis=source
            for connection in model.Connections.Children:
                if str(connection.GetType().Name)=="ImportedRigidRemoteConnectors":
                    connection.Suppressed=True
            command=analysis.AddCommandSnippet()
            command.Name="Exact axisymmetric rigid CARC and unilateral contact"
            command.Input=read("HERTZ_N08_RIGID_ARC.apdl")
            analysis.AnalysisSettings.StepEndTime=Quantity("1 [s]")
            log.write("Geometry properties available: %s\n" %
                [p for p in dir(model.Geometry) if "2D" in p or "Behavior" in p])
        else:
            raise ValueError("Unknown benchmark")
        analysis.Solution.AddTotalDeformation()
        deform=analysis.Solution.AddDirectionalDeformation()
        deform.NormalOrientation=NormalOrientationType.YAxis
        analysis.Solution.AddMaximumPrincipalStress()
        analysis.Solution.AddEquivalentStress()
        analysis.WriteInputFile(deck)
        log.write("PREPARED %s | %s\n" % (analysis.Name,analysis.WorkingDir))
        model.Mesh.Activate()
        Graphics.Camera.SetFit()
    except Exception:
        log.write(format_exc())
