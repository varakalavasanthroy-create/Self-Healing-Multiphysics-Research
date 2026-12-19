"""Shape-controlled axisymmetric Hertz benchmarks in native N, mm, MPa."""

import argparse
import math

import numpy as np

from common import HERE, new_deck, node_cmd


E_MPA = 3400.
NU = .35
R_MM = 1.
DELTA_MM = .0004
A_MM = math.sqrt(R_MM * DELTA_MM)
FORCE_N = 4 / 3 * E_MPA / (1 - NU**2) * A_MM**3 / R_MM
PEAK_MPA = 3 * FORCE_N / (2 * math.pi * A_MM**2)


def quarter_square(n, extent=1.0, core_mm=None):
    """A uniform contact core, smoothly graded into shape-regular nested quadrilaterals."""
    k = 2 * n
    core = 2 * A_MM if core_mm is None else core_mm
    pts = [(core * i / k, core * (j / k - 1)) for j in range(k+1) for i in range(k+1)]
    nd = lambda i, j: 1 + i + (k+1) * j
    cells = [(nd(i, j), nd(i+1, j), nd(i+1, j+1), nd(i, j+1))
             for j in range(k) for i in range(k)]
    surface = [nd(i, k) for i in range(k+1)]
    perimeter = [nd(i, 0) for i in range(k+1)] + [nd(k, j) for j in range(1, k+1)]
    shells = math.ceil(math.log(extent / core) / math.log1p(1.4 / k))
    for m in range(1, shells+1):
        size = extent if m == shells else core * (extent / core)**(m / shells)
        ring = [(size * i/k, -size) for i in range(k+1)] + [(size, size*(j/k-1)) for j in range(1, k+1)]
        old = perimeter
        offset = len(pts)
        perimeter = [offset+i+1 for i in range(len(ring))]
        pts.extend(ring)
        cells.extend((old[i], perimeter[i], perimeter[i+1], old[i+1]) for i in range(2*k))
        surface.append(perimeter[-1])
    axis = [j+1 for j, (r, _) in enumerate(pts) if r == 0]
    wall = perimeter[k:]
    bottom = perimeter[:k+1]
    return np.array(pts), np.array(cells, dtype=int), surface, axis, wall, bottom


def quality(x, cells):
    pts = x[cells - 1]
    edges = pts - np.roll(pts, 1, axis=1)
    lens = np.linalg.norm(edges, axis=2)
    aspect = np.max(lens, axis=1) / np.min(lens, axis=1)
    delta = np.roll(edges, -1, axis=1)
    det = edges[:, :, 0] * delta[:, :, 1] - edges[:, :, 1] * delta[:, :, 0]
    scaled = det / lens / np.roll(lens, -1, axis=1)
    return float(aspect.max()), float(scaled.min())


def node_list(name, ids):
    return [f"*DIM,{name},ARRAY,{len(ids)}"] + [f"{name}({i})={node}" for i, node in enumerate(ids, 1)]


def probe(lines, pilot, bottom, surface, contact_ids):
    lines.extend(["FINISH", "/POST1", "SET,FIRST", "*GET,nsets,ACTIVE,0,SET,NSET"])
    lines.extend(node_list("baseids", bottom))
    lines.extend(node_list("faceids", surface))
    lines.extend([
        "*DO,iset,1,nsets", "SET,,,,,,,iset", "*GET,tme,ACTIVE,0,SET,TIME",
        f"*GET,py,NODE,{pilot},U,Y", f"*GET,pl,NODE,{pilot},RF,FY",
        f"*GET,pm,NODE,{pilot},RF,MZ", f"*GET,px,NODE,{pilot},U,X",
        "sr=0", f"*DO,j,1,{len(bottom)}", "nid=baseids(j)", "*GET,val,NODE,nid,RF,FY",
        "sr=sr+val", "*ENDDO", "ESEL,S,TYPE,,1", "ETABLE,ERAS", "ETABLE,eg,SENE", "SSUM",
        "*GET,ue,SSUM,0,ITEM,eg", "ALLSEL,ALL", "*CFOPEN,work_history,csv,,APPEND",
        "*VWRITE,tme,py,pl,sr,ue,pm,px", "(7(E21.13,','))", "*CFCLOS", "*ENDDO",
        "SET,LAST", "ALLSEL,ALL", "*CFOPEN,surface_nodes,csv", f"*DO,j,1,{len(surface)}",
        "nid=faceids(j)", "*GET,vr,NODE,nid,U,X", "*GET,vy,NODE,nid,U,Y",
        "*VWRITE,nid,vr,vy", "(F10.0,2(',',E21.13))", "*ENDDO", "*CFCLOS",
        "ESEL,S,TYPE,,3", "ETABLE,ERAS", "ETABLE,pr1,SMISC,1", "ETABLE,pr2,SMISC,2",
        "ETABLE,st1,NMISC,1", "ETABLE,st2,NMISC,2", "ETABLE,gn1,NMISC,5", "ETABLE,gn2,NMISC,6",
        "*CFOPEN,surface_contact,csv", f"*DO,el,{contact_ids[0]},{contact_ids[-1]}",
        "*GET,p1,ELEM,el,ETAB,pr1", "*GET,p2,ELEM,el,ETAB,pr2", "*GET,s1,ELEM,el,ETAB,st1",
        "*GET,s2,ELEM,el,ETAB,st2", "*GET,g1,ELEM,el,ETAB,gn1", "*GET,g2,ELEM,el,ETAB,gn2",
        "*VWRITE,el,p1,p2,s1,s2,g1,g2", "(F10.0,6(',',E21.13))", "*ENDDO", "*CFCLOS",
        "ALLSEL,ALL", "FINISH", "/EXIT,NOSAVE",
    ])


def build(n, method="AL"):
    xyz, cells, surface, axis, wall, bottom = quarter_square(n)
    ar, jac = quality(xyz, cells)
    if jac < .70 or ar > 3.5:
        raise ValueError(f"Unacceptable mesh, aspect {ar}, scaled Jacobian {jac}")
    lines = [
        "/BATCH", "/TITLE,Stage 6C6 axisymmetric Hertz pressure and reaction check",
        "/PREP7", "ET,1,PLANE182", "KEYOPT,1,3,1", "MP,EX,1,3400", "MP,PRXY,1,.35", "MP,MU,1,0",
        "ET,2,TARGE169", "ET,3,CONTA172", "KEYOPT,3,12,0", "KEYOPT,3,15,1",
        "R,1,,,1,-5e-7", "MAT,1", "TYPE,1",
    ]
    if method == "AL":
        lines.extend(["KEYOPT,3,2,0", "KEYOPT,3,4,0"])
    else:
        lines.extend(["KEYOPT,3,2,4", "KEYOPT,3,4,2", "RMODIF,1,24,-1e-6"])
    lines.extend(node_cmd(i, pt) for i, pt in enumerate(xyz, 1))
    lines.extend("EN," + str(i) + "," + ",".join(map(str, cell)) for i, cell in enumerate(cells, 1))
    p = len(xyz)
    e = len(cells)
    angle = math.pi/3
    rigid = [(0., 0.), (R_MM*math.sin(angle), R_MM*(1-math.cos(angle))), (0., R_MM), (0., R_MM)]
    lines.extend(node_cmd(p+i, pt) for i, pt in enumerate(rigid, 1))
    lines.extend(["REAL,1", "TYPE,2", "TSHAP,CARC", f"EN,{e+1},{p+1},{p+2},{p+3}", "TSHAP,PILO",
                  f"EN,{e+2},{p+4}", "TYPE,3"])
    faces = []
    for j, (lo, hi) in enumerate(zip(surface[:-1], surface[1:])):
        contact = e + 3 + j
        lines.append(f"EN,{contact},{hi},{lo}")
        faces.append([contact, hi, lo])
    lines.extend(f"D,{i},UX,0" for i in sorted(set(axis + wall)))
    lines.extend(f"D,{i},UY,0" for i in bottom)
    lines.extend([f"D,{p+4},UX,0", f"D,{p+4},ROTZ,0", f"D,{p+4},UY,{-DELTA_MM:.15e}",
                  "FINISH", "/SOLU", "ANTYPE,STATIC", "NLGEOM,OFF", "NROPT,FULL", "EQSLV,SPARSE",
                  f"CNVTOL,F,{FORCE_N:.15e},1e-4,2,1e-10",
                  f"CNVTOL,M,{FORCE_N * R_MM:.15e},1e-4,2,1e-10",
                  f"CNVTOL,U,{DELTA_MM:.15e},1e-4,0,1e-10",
                  "LNSRCH,ON", "AUTOTS,ON", "NSUBST,16,512,8", "NEQIT,40", "TIME,1", "OUTRES,ALL,ALL",
                  "SOLVE", "SAVE"])
    probe(lines, p+4, bottom, surface, [f[0] for f in faces])
    # Refine only an admitted member of the same formulation family.
    prior = f"HERTZ_{method}_N{n//2:02d}" if n > 8 else None
    name = f"HERTZ_{method}_N{n:02d}"
    return new_deck(name, lines, {
        "family": "HERTZ", "n": n, "method": method, "units": "mm,N,MPa", "native_load_step_solve_commands": 1,
        "depends_on": prior, "E_MPa": E_MPA, "nu": NU, "R_mm": R_MM, "delta_mm": DELTA_MM,
        "Hertz_a_mm": A_MM, "Hertz_F_N": FORCE_N, "Hertz_p0_MPa": PEAK_MPA,
        "coords_mm": xyz.tolist(), "solid_connectivity": cells.tolist(), "mesh_edge_aspect_max": ar,
        "mesh_scaled_corner_Jacobian_min": jac, "faces": faces, "bottom": bottom, "pilot": p+4,
        "target_arc_nodes": [p+1, p+2, p+3], "target_arc_geometry_mm": rigid[:3],
        "predeclared_pressure_sampling": "Raw nearest-Gauss slots. Full physical wetted radius and all outer samples included. Area-weighted native sample error and independent radial common-grid comparison.",
    })


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("n", type=int, choices=(8, 16, 32))
    cli.add_argument("--method", choices=("AL", "LM"), default="AL")
    args = cli.parse_args()
    print(build(args.n, args.method))
