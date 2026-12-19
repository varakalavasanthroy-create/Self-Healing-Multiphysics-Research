"""Native APDL decks for the sphere and flat pair. All units m, MN, MPa."""
import math

import numpy as np

from common import HERE, load, note, save, sha


def dimensions(dx, uniform_extent, total):
    pts = list(np.linspace(0.0, uniform_extent, int(round(uniform_extent/dx))+1))
    growth = 1.18
    step = dx
    while pts[-1] + step * growth < total:
        step *= growth
        pts.append(pts[-1] + step)
    remaining = total - pts[-1]
    if remaining < 0.55 * step:
        pts[-1] = total
    else:
        pts.append(total)
    return pts


def command_node(node, xyz):
    return "N," + str(node) + "," + ",".join(f"{v:.17e}" for v in xyz)


def finish(lines, time, steps, time_keys=()):
    lines += [
        "FINISH", "/SOLU", "ANTYPE,STATIC", "NLGEOM,OFF", "NROPT,FULL", "EQSLV,SPARSE",
        "AUTOTS,ON", f"TIME,{time}", f"NSUBST,{steps},4000,{steps}", "NEQIT,40", "OUTRES,ALL,ALL",
    ]
    if time_keys:
        lines += [f"*DIM,keytimes,ARRAY,{len(time_keys)}"]
        lines += [f"keytimes({i})={t}" for i, t in enumerate(time_keys, 1)]
        lines += ["TSRES,%keytimes%"]
    lines += ["SOLVE", "FINISH", "/EXIT,NOSAVE"]


def write_case(name, lines, metadata):
    folder = HERE / "BENCHMARKS" / name
    folder.mkdir(parents=True, exist_ok=False)
    note(folder / "case.inp", "\n".join(lines) + "\n")
    save(folder / "INPUT.json", {
        **metadata, "case": name, "execution_kind": "DIAGNOSTIC_FE",
        "deck_sha256": sha(folder / "case.inp"),
        "criteria_sha256": sha(HERE / "FROZEN_REVISED_ACCEPTANCE_CRITERIA.json"),
        "total_solve_directives": 1,
    })
    return folder


def hertz(k):
    conf = load(HERE / "REVISED_CONTACT_BENCHMARK_DEFINITIONS.json")["B2_Hertz"]
    radius = conf["sphere_radius_m"]
    delta = conf["indentation_m"]
    reference_radius = math.sqrt(radius * delta)
    dx = reference_radius / k
    x = dimensions(dx, 3 * reference_radius, conf["domain_radius_m"])
    y = [-v for v in reversed(dimensions(dx, 2 * reference_radius, conf["domain_depth_m"]))]
    nr, ny = len(x), len(y)
    lines = ["! Hertz sphere on elastic axisymmetric half-space approximation", "/CLEAR", "/PREP7",
             "ET,1,PLANE182", "KEYOPT,1,3,1", "MP,EX,1,3400", "MP,PRXY,1,0.35", "MP,MU,1,0",
             "ET,2,TARGE169", "ET,3,CONTA172", "KEYOPT,3,2,0", "KEYOPT,3,4,0",
             "KEYOPT,3,12,0", "KEYOPT,3,15,1", "R,1,,,1,-5e-10", "MAT,1", "TYPE,1"]
    node = lambda i, j: 1 + i + nr*j
    lines += [command_node(node(i,j), (r,z)) for j,z in enumerate(y) for i,r in enumerate(x)]
    solids = []
    for j in range(ny-1):
        for i in range(nr-1):
            nodes = [node(i,j), node(i+1,j), node(i+1,j+1), node(i,j+1)]
            solids.append(nodes)
            lines.append(f"EN,{len(solids)}," + ",".join(map(str,nodes)))
    p = nr*ny
    angle = math.pi/3
    target_nodes = [[0.,0.],[radius*math.sin(angle),radius*(1-math.cos(angle))],[0.,radius],[0.,radius]]
    lines += [command_node(p+i, xyz) for i,xyz in enumerate(target_nodes, 1)]
    pilot = p+4
    lines += ["REAL,1", "TYPE,2", "TSHAP,CARC", f"EN,{len(solids)+1},{p+1},{p+2},{p+3}",
              "TSHAP,PILO", f"EN,{len(solids)+2},{pilot}", "TYPE,3"]
    faces = []
    for i in range(nr-1):
        # Contact element's target is to its right. Reversed top-edge ordering
        # makes the normal point toward the indenter at +Y.
        e = len(solids)+3+i
        nodes = [node(i+1,ny-1),node(i,ny-1)]
        faces.append({"element": e, "nodes": nodes, "r_min": x[i], "r_max": x[i+1]})
        lines.append(f"EN,{e},{nodes[0]},{nodes[1]}")
    lines += [f"D,{node(0,j)},UX,0" for j in range(ny)]
    lines += [f"D,{node(nr-1,j)},UX,0" for j in range(ny)]
    lines += [f"D,{node(i,0)},UY,0" for i in range(nr)]
    lines += [f"D,{pilot},UX,0", f"D,{pilot},ROTZ,0", f"D,{pilot},UY,{-delta:.17e}"]
    finish(lines, 1, 12)
    return write_case(f"HERTZ_N{k:02d}",lines,{
        **conf, "benchmark":"B2_Hertz", "n":k, "nr":nr, "ny":ny, "solid_elements":len(solids),
        "bulk_nodes":p, "faces":faces, "pilot":pilot, "bottom_nodes":[node(i,0) for i in range(nr)],
        "maximum_reference_cell_aspect_ratio": max(max(np.diff(x))/min(np.diff(y)),max(np.diff(y))/min(np.diff(x))),
        "minimum_gap_reference_geometry": "Exact analytic circular arc; radial and depth mesh grading kept within each sequence.",
        "expected_finish_time":1.0,
    })


def table(name, times, values):
    lines = [f"*DIM,{name},TABLE,{len(times)},1,1,TIME"]
    lines.extend(f"{name}({i},0)={t}" for i,t in enumerate(times, 1))
    lines.extend(f"{name}({i},1)={v:.17e}" for i,v in enumerate(values, 1))
    return lines


def cube_nodes(i,j,k,node):
    return [node(i,j,k),node(i+1,j,k),node(i+1,j+1,k),node(i,j+1,k),
            node(i,j,k+1),node(i+1,j,k+1),node(i+1,j+1,k+1),node(i,j+1,k+1)]


def cycle():
    co = load(HERE / "REVISED_CONTACT_BENCHMARK_DEFINITIONS.json")["B3_B4_slide_and_close_open"]
    L, gap, n, p = co["side_m"], co["initial_gap_m"], co["cells_per_side"], co["pressure_Pa"]
    delta = p/3.4e9*L
    n1 = n+1
    node = lambda i,j,k: 1+i+n1*j+n1*n1*k
    xyz = {node(i,j,k):[i*L/n,gap+j*L/n,k*L/n] for k in range(n1) for j in range(n1) for i in range(n1)}
    lines = ["! Separate flat sliding and open-close-open load history", "/CLEAR", "/PREP7",
             "ET,1,SOLID185", "KEYOPT,1,2,0","MP,EX,1,3400","MP,PRXY,1,0.35","MP,MU,1,0",
             "ET,2,TARGE170","ET,3,CONTA174","KEYOPT,3,2,4","KEYOPT,3,4,1",
             "KEYOPT,3,12,0","KEYOPT,3,15,1","R,1,,,1,-5e-10","MAT,1","TYPE,1"]
    lines += [command_node(k,v) for k,v in xyz.items()]
    solids=[]
    for k in range(n):
        for j in range(n):
            for i in range(n):
                solid=cube_nodes(i,j,k,node)
                solids.append(solid)
                lines.append(f"EN,{len(solids)},"+",".join(map(str,solid)))
    pnode = len(xyz)
    for j,point in enumerate([(-L,0.,-L),(-L,0.,2*L),(2*L,0.,2*L),(2*L,0.,-L),(0.,0.,0.)],1):
        lines.append(command_node(pnode+j,point))
    e = len(solids)
    lines += ["REAL,1","TYPE,2","TSHAP,QUAD",f"EN,{e+1},{pnode+1},{pnode+2},{pnode+3},{pnode+4}",
              "TSHAP,PILO",f"EN,{e+2},{pnode+5}","TYPE,3"]
    faces=[]
    for k in range(n):
        for i in range(n):
            eid = e+3+len(faces)
            face=[node(i,0,k),node(i+1,0,k),node(i+1,0,k+1),node(i,0,k+1)]
            faces.append({"element":eid,"nodes":face})
            lines.append(f"EN,{eid},"+",".join(map(str,face)))
    times = list(range(6))
    y=[0.,0.,-gap-delta,-gap-delta,-gap/2,0.]
    x=[0.,0.,0.,co["tangent_travel_m"],co["tangent_travel_m"],co["tangent_travel_m"]]
    lines += table("yc",times,y)+table("xc",times,x)
    top=[node(i,n,k) for k in range(n1) for i in range(n1)]
    lines += [f"D,{a},UY,%yc%" for a in top]
    lines += [f"D,{node(0,n,0)},UX,%xc%",f"D,{node(0,n,0)},UZ,0",f"D,{node(n,n,0)},UZ,0"]
    lines += [f"D,{pnode+5},{axis},0" for axis in ("UX","UY","UZ","ROTX","ROTY","ROTZ")]
    finish(lines,5,100,(1,2,3,4))
    return write_case("FLAT_CYCLE",lines,{
        **co,"benchmark":"B3_B4","phase_time":times,"top_shift_y_m":y,"top_shift_x_m":x,
        "top_nodes":top, "pilot":pnode+5, "faces":faces, "xyz_m":xyz,"solids":solids,
        "expected_finish_time":5.0,
    })


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("model", choices=("cycle","hertz"))
    parser.add_argument("--cells",type=int,choices=(8,16,32))
    args=parser.parse_args()
    print(cycle() if args.model=="cycle" else hertz(args.cells))

