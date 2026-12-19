import os

model=ExtAPI.DataModel.Project.Model
with open(os.path.join(v03,"G01_MECHANICAL_MATERIAL_VERIFICATION.txt"),"w") as log:
    for item in model.Materials.Children:
        log.write("Material definition: "+str(item.Name)+"\n")
    for body in model.Geometry.GetChildren(DataModelObjectCategory.Body,True):
        log.write("Geometry body: %s, material %s\n" % (body.Name,body.Material))
    for ns in model.NamedSelections.Children:
        log.write("Named scope: "+str(ns.Name)+"\n")
