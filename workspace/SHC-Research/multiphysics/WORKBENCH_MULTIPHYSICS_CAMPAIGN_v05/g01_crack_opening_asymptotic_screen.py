"""Screen the historical G01 displacement jump for a resolved Mode I asymptote."""
import csv

import numpy as np

from g01_local_diagnostics import BASE, CASE, E, HERE, NU, Trace


def sample(level, case):
    trace = Trace(BASE/case,level)
    along = np.arange(-120,121,5)
    radii = np.array([.5,1,2,3,4,5])
    points = np.array([(trace.front_x-r*1e-6,z*1e-6) for r in radii for z in along])
    triangle = trace.find(*points.T)
    assert np.min(triangle)>=0
    lower, upper = [trace.local(trace.coefficients(trace.base_u,s),points,triangle)[1]
                    for s in ("lower","upper")]
    delta = (upper-lower).reshape(len(radii),len(along),3)
    assert np.min(delta[:,:,1])>0
    factor = np.pi*E/(32*(1-NU*NU))
    out = []
    for i,r in enumerate(radii):
        for j,z in enumerate(along):
            ux, uy, uz = delta[i,j]
            out.append({"mesh_level":level, "r_um":r, "z_um":int(z),
                        "opening_y_m":float(uy), "slip_x_m":float(ux), "slip_z_m":float(uz),
                        "tangential_jump_to_opening_ratio":float(np.hypot(ux,uz) / uy),
                        "apparent_plane_strain_OPENING_G_J_m2":float(factor*uy**2/(r*1e-6))})
    return out


def main():
    rows = [row for l,name in CASE.items() for row in sample(l,name)]
    with (HERE/"G01_OPENING_ASYMPTOTE_SCREEN.csv").open("x",newline="",encoding="utf8") as stream:
        writer = csv.DictWriter(stream,fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    for l in CASE:
        items = [r for r in rows if r["mesh_level"]==l]
        print(l,max(r["tangential_jump_to_opening_ratio"] for r in items),
              [r["apparent_plane_strain_OPENING_G_J_m2"] for r in items if r["z_um"]==0])


if __name__ == "__main__":
    main()
