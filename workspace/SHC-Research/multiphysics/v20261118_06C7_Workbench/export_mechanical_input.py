# Diagnostic solver input export. This does not solve the model.
import os
from traceback import format_exc

model = ExtAPI.DataModel.Project.Model
analysis = model.Analyses[0]
destination = os.path.join(stage_path, "prism_mechanical_generated.dat")
if os.path.exists(destination):
    raise RuntimeError("Refusing to replace a generated solver input file")
with open(os.path.join(stage_path, "mechanical_input_export.log"), "w") as log:
    try:
        analysis.WriteInputFile(destination)
        log.write("Input written = %s\n" % os.path.isfile(destination))
    except Exception:
        log.write(format_exc())
    for tool in model.Connections.GetChildren(DataModelObjectCategory.PreContactTool, True):
        log.write("%s: %s\n" % (tool.Name, tool.ObjectState))
