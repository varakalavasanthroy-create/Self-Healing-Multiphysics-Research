import os

analysis = ExtAPI.DataModel.Project.Model.Analyses[0]
snippet = next(obj for obj in analysis.Children if obj.Name == "Restore Stage 6C6 H3 pure Lagrange contact")
path = os.path.join(stage_path, "prism_mechanical_comparable.dat")
if os.path.exists(path):
    raise RuntimeError("Use a fresh transfer artifact")
snippet.AppendText("\nNSUBST,8,128,4\nOUTRES,NLOAD,ALL\n")
analysis.WriteInputFile(path)
