import os

model = ExtAPI.DataModel.Project.Model
analysis = model.Analyses[0]
# Both diagnostic probes had no selectable Imported Contacts row in the standard
# Contact Tool. Remove only these empty objects created in this working copy.
# The Imported Contacts object and its solver pair remain active.
for obj in list(analysis.Solution.Children):
    if obj.Name == "Contact Tool" and str(obj.ObjectState) == "UnderDefined":
        obj.Delete()
for obj in list(model.Connections.Children):
    if obj.Name == "Initial crack-face contact" and str(obj.ObjectState) == "UnderDefined":
        obj.Delete()
attempt = "matched"
execfile(os.path.join(stage_path, "solve_prism_in_mechanical.py"))
