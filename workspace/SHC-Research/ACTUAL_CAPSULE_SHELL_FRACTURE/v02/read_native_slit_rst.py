"""Extract independent raw result records if the APDL CSV line limit is hit."""

from pathlib import Path
import sys

import numpy as np
from ansys.mapdl import reader


RST = Path(sys.argv[1]).resolve(strict=True)
result = reader.read_binary(RST)
mesh = result.mesh
print("native sets:", result.n_results)
print("native fluid IDs:", mesh.enum[mesh.etype == 242])
print("first state nodal DOFs:",result.result_dof(0))
for i in (0, result.n_results//3, result.n_results-1):
    print("set:",i, "time:", result.time_values[i])
    nodes, data = result.nodal_solution(i)
    print("pressure row:", data[nodes == 121])
    values, node_ids, ids = result.nodal_reaction_forces(i)
    print("tip reactions:",values[np.isin(node_ids,[105,115]) & (ids == 2)])
    try:
        elements, data, _ = result.element_solution_data(i,"ENL")
        print("non-summable misc initial fluid:", data[np.argmax(elements == 3)])
    except (ValueError, RuntimeError, IndexError) as exc:
        print("ENL access:", exc)
