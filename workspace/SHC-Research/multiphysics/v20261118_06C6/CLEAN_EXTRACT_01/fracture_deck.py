"""Native plane-strain center-crack energies under fixed dead tractions."""

import argparse
from collections import defaultdict

import numpy as np

from common import new_deck, node_cmd
from hertz_deck import quality, quarter_square


HALF_MM = 20.
H_MM = .05
E_MPA = 3400.
NU = .35
THICK_MM = 1.
NORMAL_MPA = 2.
SHEAR_MPA = 2.


def build(mode, position):
    a = {"L": 1-H_MM, "C": 1., "R": 1+H_MM}[position]
    xy, quarter, _, _, _, _ = quarter_square(14, HALF_MM, 1.4)
    ids, nodes, cells = {}, [], []

    def register(x, y, sy):
        # Coincident DOFs remain separate on the released faces. The crack front
        # and both intact ligaments keep shared connectivity.
        x, y = round(float(x), 12), round(float(y), 12)
        lower_duplicate = y == 0 and abs(x) < a - 1e-12 and sy == 1
        key = (x, y, lower_duplicate)
        if key not in ids:
            ids[key] = len(nodes) + 1
            nodes.append((x, y))
        return ids[key]

    for sx in (-1, 1):
        for sy in (1, -1):
            local = [register(sx*x, sy*y, sy) for x, y in xy]
            for element in quarter-1:
                row = [local[k] for k in (element if sx*sy == 1 else element[::-1])]
                cells.append(row)
    X, C = np.asarray(nodes), np.asarray(cells)
    ar, jac = quality(X, C)
    if ar > 4 or jac < .7:
        raise ValueError("Invalid fracture mesh")
    edges = []
    for axis in (0, 1):
        for side in (-1, 1):
            boundary = [j+1 for j,p in enumerate(X) if p[axis] == side*HALF_MM]
            boundary.sort(key=lambda j:X[j-1,1-axis])
            edges.extend((start,stop,axis,side) for start,stop in zip(boundary[:-1],boundary[1:]))

    registry = defaultdict(lambda:np.zeros(2))
    def force(sigma):
        f = defaultdict(lambda:np.zeros(2))
        for start,end,axis,side in edges:
            half_edge = .5*np.linalg.norm(X[end-1]-X[start-1])*THICK_MM
            vector = side*sigma[:,axis]*half_edge
            f[start] += vector
            f[end] += vector
        physical = sum(f.values())
        moment = sum(X[j-1,0]*ij[1] - X[j-1,1]*ij[0] for j,ij in f.items())
        if max(abs(physical)) > 1e-10 or abs(moment) > 1e-9:
            raise ValueError("Far-traction reaction reference is not self equilibrated")
        return [[j,float(v[0]),float(v[1])] for j,v in sorted(f.items()) if np.linalg.norm(v)>1e-14]

    states = [dict(time=1., name="OPEN_TENSION", sigma_yy_MPa=NORMAL_MPA, tau_MPa=0.)] if mode == "I" else [
        dict(time=1., name="CLOSED_PRESSURE_CONTROL", sigma_yy_MPa=-NORMAL_MPA, tau_MPa=0.),
        dict(time=2., name="CLOSED_SHEAR", sigma_yy_MPa=-NORMAL_MPA, tau_MPa=SHEAR_MPA)]
    for status in states:
        status["forces_N"] = force(np.array([[0.,status["tau_MPa"]],[status["tau_MPa"],status["sigma_yy_MPa"]]]))

    lines = ["/BATCH","/NOPR","/TITLE,Center crack stationary energy difference with explicit unilateral contact",
             "/PREP7","ET,1,PLANE182","KEYOPT,1,3,2","MP,EX,1,3400","MP,PRXY,1,.35","MP,MU,1,0",
             "ET,2,TARGE169","ET,3,CONTA175","KEYOPT,3,2,4","KEYOPT,3,3,0","KEYOPT,3,4,0",
             "KEYOPT,3,12,0","KEYOPT,3,15,1","R,1,,1,1,-5e-7","RMODIF,1,24,-1e-7","MAT,1","TYPE,1"]
    lines.extend(node_cmd(i,p) for i,p in enumerate(X,1))
    lines.extend("EN,"+str(i)+","+",".join(map(str,pts)) for i,pts in enumerate(C,1))
    front_x = sorted({k[0] for k in ids if k[1] == 0 and abs(k[0]) <= a+1e-12})
    if front_x[0] != -a or front_x[-1] != a:
        raise ValueError("Exact advance interval missing from the mesh")
    lines.extend(["REAL,1","TYPE,2","TSHAP,LINE"])
    e = len(cells)
    target = [ids[(x,0.,False)] for x in front_x]
    for j,k in zip(target[:-1],target[1:]):
        e += 1
        lines.append(f"EN,{e},{j},{k}")
    lines.append("TYPE,3")
    pairs = []
    for x in front_x[1:-1]:
        lo, hi = ids[(x,0.,True)], ids[(x,0.,False)]
        e += 1
        lines.append(f"EN,{e},{lo}")
        pairs.append([x,lo,hi,e])
    anchored = [ids[(-HALF_MM,-HALF_MM,False)],ids[(HALF_MM,-HALF_MM,False)]]
    lines.extend([f"D,{anchored[0]},UX,0",f"D,{anchored[0]},UY,0",f"D,{anchored[1]},UY,0",
                  "FINISH","/GOPR","/SOLU","ANTYPE,STATIC","NLGEOM,OFF","EQSLV,SPARSE","NROPT,FULL",
                  "CNVTOL,F,80,2e-8,2,1e-10","CNVTOL,U,.01,1e-7,0,1e-10",
                  "AUTOTS,ON","NEQIT,30","KBC,0","OUTRES,ALL,LAST"])
    for status in states:
        lines.extend(["FDELE,ALL,ALL","/NOPR"])
        for n,fx,fy in status["forces_N"]:
            if abs(fx)>1e-14:
                lines.append(f"F,{n},FX,{fx:.16e}")
            if abs(fy)>1e-14:
                lines.append(f"F,{n},FY,{fy:.16e}")
        lines.extend(["/GOPR",f"TIME,{status['time']}","NSUBST,4,128,2","SOLVE"])
    lines.extend(["SAVE","FINISH","/EXIT,NOSAVE"])
    return new_deck(f"FRACTURE_{mode}_{position}", lines, {
        "family": "FRACTURE", "mode": mode, "advance": position, "units": "mm,N,MPa", "native_load_step_solve_commands":len(states),
        "half_crack_mm": a, "plate_half_extent_mm": HALF_MM, "out_of_plane_thickness_mm": THICK_MM, "crack_side_interval_mm":H_MM,
        "E_MPa":E_MPA,"nu":NU,"reference_normal_MPa":NORMAL_MPA,"reference_shear_MPa":SHEAR_MPA,
        "paired_nodes": pairs, "tip_shared_nodes": [target[0],target[-1]], "states": states, "nodes_mm": X.tolist(),
        "solids":len(cells),"mesh_max_aspect_edge":ar,"mesh_min_scaled_corner_Jacobian":jac,"zero_work_support_nodes":anchored,
        "force_semantics":"2D plane strain per millimetre of thickness, fixed uniform dead tractions on all four remote sides",
        "reference":"Infinite isotropic central crack under remote traction. Compare total plane-strain energy release only. Pressure-only closed control has zero release.",
    })


if __name__ == "__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("mode",choices=("I","II"))
    parser.add_argument("advance",choices=("L","C","R"))
    args=parser.parse_args()
    print(build(args.mode,args.advance))
