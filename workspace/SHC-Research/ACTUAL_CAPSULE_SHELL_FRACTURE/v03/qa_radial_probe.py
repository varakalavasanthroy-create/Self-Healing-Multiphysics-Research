from ansys.mapdl import reader
from pathlib import Path
import sys
r=reader.read_binary(Path(sys.argv[1]))
print([list(n) for n in r.mesh.elem if n[1] == 242][:4])
print(r.mesh.nnum[:25])
print(r.mesh.nodes.dtype)
