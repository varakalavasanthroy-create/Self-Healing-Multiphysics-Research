"""Compare one-sided traction across matching physical bands of the G01 crack."""
import csv

from g01_local_diagnostics import (
    BASE, CASE, E, HERE, NU, STAGE, Trace, field, gradients_and_volume, local_faces,
)
import numpy as np


def clip_half_plane(polygon, axis, bound, sign):
    """Clip a convex polygon against sign * (p[axis] - bound) >= 0."""
    if len(polygon) == 0:
        return polygon
    result = []
    for a, b in zip(polygon, np.roll(polygon,-1,axis=0),strict=True):
        u, v = sign*(a[axis]-bound), sign*(b[axis]-bound)
        if u >= 0:
            result.append(a)
        if u*v < 0:
            result.append(a + u/(u-v)*(b-a))
    return np.array(result)


def patch_quadrature(triangle, limits):
    polygon = triangle
    for axis, bound, direction in limits:
        polygon = clip_half_plane(polygon, axis, bound, direction)
    if len(polygon) < 3:
        return
    face_jac = np.column_stack((triangle[1]-triangle[0],triangle[2]-triangle[0]))
    face_inverse = np.linalg.inv(face_jac)
    # Three points integrate the quadratic product of affine stress and
    # displacement gradient exactly on each clipped subtriangle.
    points = np.full((3,3),1/6)
    np.fill_diagonal(points,2/3)
    for i in range(1,len(polygon)-1):
        sub = polygon[[0,i,i+1]]
        a = abs(np.linalg.det(np.column_stack((sub[1]-sub[0],sub[2]-sub[0]))))/2
        if a == 0:
            continue
        parent_bary = (points @ sub - triangle[0]) @ face_inverse.T
        yield np.column_stack((1-parent_bary.sum(axis=1),parent_bary)), a/3


def evaluate(level, case):
    trace = Trace(BASE/case,level)
    with np.load(STAGE/"meshes"/f"L{level}"/"mesh.npz") as data:
        c = data["tet"]-1
        epoxy = data["material"]==1
    faces, parents, normals = local_faces(trace,c,epoxy)
    triangles = trace.xyz[faces[:,:3]][:,:,[0,2]]
    gap_distances = trace.front_x-triangles[:,:,0]
    local_grad, _ = gradients_and_volume(trace.xyz[c[parents,:4]])
    local_u = trace.base_u[c[parents]]
    tetra_corner_id = np.argmax(c[parents,:4,None] == faces[:,None,:3],axis=1)
    limits = [(0,1),(1,2),(2,3),(3,4),(4,5.25)]
    half = 25e-6
    z = triangles[:,:,1]
    output = []
    for inner,outer in limits:
        inner_m, outer_m = inner*1e-6,outer*1e-6
        screen = ((gap_distances.min(axis=1) < outer_m) & (gap_distances.max(axis=1) > inner_m)
                  & (z.min(axis=1) < half) & (z.max(axis=1) > -half))
        area, square_normal, square_shear, raw_work = 0.,0.,0.,0.
        for i in np.flatnonzero(screen):
            shifts = [(0,trace.front_x-outer_m,1),(0,trace.front_x-inner_m,-1),
                      (1,-half,1),(1,half,-1)]
            for face_points, a in patch_quadrature(triangles[i],shifts):
                for point in face_points:
                    bary = np.zeros(4)
                    bary[tetra_corner_id[i]] = point
                    du, stress, _ = field(local_u[i:i+1],local_grad[i:i+1],bary,np.array([E]),np.array([NU]))
                    traction = normals[i,0]*stress[0,:,1]
                    area += a
                    square_normal += a*traction[1]**2
                    square_shear += a*(traction[0]**2+traction[2]**2)
                    raw_work += a*float(traction@du[0,:,0])
        assert abs(area/(8*half*(outer_m-inner_m)/2)-1)<5e-12
        output.append({"mesh_level":level,"inner_distance_behind_front_um":inner,
                       "outer_distance_behind_front_um":outer,"axial_half_width_um":half*1e6,
                       "measured_two_face_area_m2":area,"raw_normal_RMS_Pa":float(np.sqrt(square_normal/area)),
                       "raw_shear_RMS_Pa":float(np.sqrt(square_shear/area)),
                       "raw_traction_RMS_Pa":float(np.sqrt((square_normal+square_shear)/area)),
                       "signed_FE_face_work_per_50um_front_J_m2":raw_work/(2*half)})
    return output


def main():
    rows = [r for level,case in CASE.items() for r in evaluate(level,case)]
    with (HERE/"G01_MATCHED_CRACK_FACE_BANDS.csv").open("x",newline="",encoding="utf8") as f:
        writer = csv.DictWriter(f,fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    print([{"mesh":r["mesh_level"],"band":r["inner_distance_behind_front_um"],
            "raw_RMS_Pa":r["raw_traction_RMS_Pa"]} for r in rows])


if __name__ == "__main__":
    main()
