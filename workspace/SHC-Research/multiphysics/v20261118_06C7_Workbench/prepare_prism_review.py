# Workbench Mechanical editor, no solve.
import os
from traceback import format_exc

model = ExtAPI.DataModel.Project.Model
path = os.path.join(stage_path, "mechanical_prism_contact_setup.txt")
if os.path.exists(path):
    raise RuntimeError("Refusing to replace diagnostic output")
with open(path, "w") as log:
    for material in model.Materials.Children:
        log.write("Available material: %s\n" % material.Name)
    mats = [m.Name for m in model.Materials.Children if str(m.Name).startswith("MAT1 ")]
    if len(mats) == 1:
        for body in model.Geometry.GetChildren(DataModelObjectCategory.Body, True):
            body.Material = mats[0]
            log.write("Assigned %s to %s\n" % (body.Material, body.Name))
    try:
        tool = model.Connections.AddContactTool()
        tool.Name = "Initial crack-face contact"
        tool.Activate()
        log.write("Created Connection Contact Tool: %s\n" % tool.ObjectState)
    except Exception:
        log.write(format_exc())
    analysis = model.Analyses[0]
    log.write("Deck writing methods: %s\n" % [x for x in dir(analysis) if "InputFile" in x])
    for choice in ("AddTotalDeformation", "AddEquivalentStress", "AddContactTool"):
        add_result = getattr(analysis.Solution, choice, None)
        if add_result:
            result = add_result()
            log.write("Prepared result: %s\n" % result.Name)
Graphics.Camera.SetFit()
