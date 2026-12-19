# Runs inside the open Mechanical editor via the Workbench SendCommand API.
import os

model = ExtAPI.DataModel.Project.Model
root = ExtAPI.DataModel.Project
output = os.path.join(stage_path, "mechanical_" + benchmark + "_inspection_v2.txt")

def describe(obj, depth, writer):
    label = "  " * depth + str(obj.Name)
    writer.write(label + " [" + str(obj.GetType().Name) + "]\n")
    for field in ("Suppressed", "ObjectState", "Material", "ContactType",
                  "ContactFormulation", "DetectionMethod", "PinballRegion",
                  "SourceLocation", "TargetLocation", "AnalysisType",
                  "NumberOfSteps", "LargeDeflection", "NumberOfNodes",
                  "NumberOfElements"):
        try:
            value = getattr(obj, field)
            writer.write("  " * (depth + 1) + field + " = " + str(value) + "\n")
        except AttributeError:
            pass
        except Exception as e:
            writer.write("  " * (depth + 1) + field + " unavailable: " + str(e) + "\n")
    if depth < 9:
        for child in getattr(obj, "Children", ()):
            describe(child, depth + 1, writer)

if os.path.exists(output):
    raise RuntimeError("Refusing to replace inspection output")
with open(output, "w") as writer:
    describe(model, 0, writer)
    mesh = ExtAPI.DataModel.MeshDataByName("Global")
    for axis in ("X", "Y", "Z"):
        if len(mesh.NodeIds):
            a = [getattr(mesh.NodeById(i), axis) for i in mesh.NodeIds]
            writer.write("%s coordinate range (mesh API coordinates) %g %g\n" %
                         (axis, min(a), max(a)))
    writer.write("Global mesh nodes %d elements %d\n" % (len(mesh.NodeIds), len(mesh.ElementIds)))
model.Mesh.Activate()
Graphics.Camera.SetFit()
