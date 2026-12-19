import os
from traceback import format_exc

model = ExtAPI.DataModel.Project.Model
analysis = model.Analyses[0]
solution = analysis.Solution
if str(solution.ObjectState) != "Solved":
    raise RuntimeError("A solved Mechanical result is required")
settings = Ansys.Mechanical.Graphics.GraphicsImageExportSettings()
with open(os.path.join(stage_path, "mechanical_contours.log"), "w") as log:
    for object_name, image_name in (("Total Deformation","08_prism_total_deformation.png"),
                                    ("Equivalent Stress","09_prism_equivalent_stress.png")):
        try:
            obj = next(obj for obj in solution.Children if obj.Name==object_name)
            obj.Activate()
            Graphics.Camera.SetFit()
            path = os.path.join(stage_path,image_name)
            if os.path.exists(path):
                raise RuntimeError("Refusing to replace the contour export")
            Graphics.ExportImage(path,GraphicsImageExportFormat.PNG,settings)
            log.write("%s min=%s max=%s\n" % (obj.Name,obj.Minimum,obj.Maximum))
        except Exception:
            log.write(format_exc())
