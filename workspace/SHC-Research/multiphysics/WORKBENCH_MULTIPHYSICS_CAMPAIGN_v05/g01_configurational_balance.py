"""Resolve elementwise configurational balance directly on the native G01 meshes."""
import csv
import json

from g01_local_diagnostics import (
    BASE, CASE, E, HERE, NU, PROFILES, STAGE, TET_FACES, Trace, VOLUME_RULE,
    field, front_segments, gradients_and_volume, sha, tri_quadrature, weight,
)
import numpy as np


def mesh_quality(vertices, volume):
    corner_edges = vertices[:, :, None] - vertices[:, None, :]
    lengths = np.linalg.norm(corner_edges, axis=-1)
    scaled = 6 * volume[:, None] / np.prod(np.where(lengths > 0, lengths, 1.), axis=2)
    mean_ratio = 24 * (3 * volume)**(2/3) / np.sum(lengths**2, axis=(1,2))
    return scaled.min(axis=1), mean_ratio, lengths.max(axis=(1,2))


def min_median_max(values):
    return [float(a) for a in np.quantile(values, [0,.5,1])]


def evaluate(trace, c, epoxy):
    # The same nodal advance field as the discrete derivative audit. Linear
    # interpolation applies to material coordinates and to the moving mesh.
    q = np.stack([weight(trace.xyz, trace.front_x, p) for p in PROFILES])
    qa = q[:, c[:, :4]]
    active = np.any(qa > 0, axis=(0,2))
    assert np.all(epoxy[active])
    c, qa = c[active], qa[:, active]
    vertices = trace.xyz[c[:, :4]]
    n = len(c)
    grad, volume = gradients_and_volume(vertices)
    props = (np.full(n,E),np.full(n,NU))
    displacement = trace.base_u[c]
    gradient_q = np.einsum("fea,eaj->fej",qa,grad)

    # Linear stress on TET10 with an affine reference map and homogeneous
    # elasticity. Divergence is obtained analytically via barycentric gradients.
    vertex_stress = np.stack([field(displacement,grad,bary,*props)[1] for bary in np.eye(4)],axis=1)
    div_sigma = np.einsum("eaij,eaj->ei",vertex_stress,grad)
    volume_flux = np.zeros(len(PROFILES))
    volume_bulk = np.zeros_like(volume_flux)
    for point in VOLUME_RULE:
        du, stress, energy_density = field(displacement,grad,point,*props)
        ux = du[:,:,0]
        flux = np.einsum("eij,ei->ej", stress, ux)
        flux[:,0] -= energy_density
        volume_flux += np.einsum("fej,ej,e->f", gradient_q, flux, volume/4)
        q_at = np.einsum("a,fea->fe",point,qa)
        volume_bulk -= np.einsum("fe,ei,ei,e->f", q_at, ux, div_sigma, volume/4)

    # Each supported internal face appears twice with opposing outward
    # normals. A face with nonzero q and only one incident tetrahedron must
    # be an actual crack lip, established independently from native aperture.
    connectivity = np.concatenate([np.sort(c[:,face],axis=1) for face in TET_FACES])
    _, inverse, counts = np.unique(connectivity,axis=0,return_inverse=True,return_counts=True)
    face_flux = np.zeros((len(PROFILES),len(connectivity)))
    known_crack = {tuple(sorted(v)) for v in np.vstack((trace.lo_ids[:,:3],trace.hi_ids[:,:3]))}
    boundary = np.zeros(len(connectivity),dtype=bool)
    for k, face in enumerate(TET_FACES):
        local_q = qa[:,:,face]
        active_face = np.any(local_q != 0, axis=(0,2))
        index = np.flatnonzero(active_face)
        is_boundary = counts[inverse[k*n:k*n+n]][index] == 1
        boundary[k*n+index] = is_boundary
        assert all(tuple(row) in known_crack for row in connectivity[k*n+index[is_boundary]])
        assert np.all(counts[inverse[k*n+index]] <= 2)
        face_vertices = vertices[index][:,face]
        face_normal = np.cross(face_vertices[:,1]-face_vertices[:,0],face_vertices[:,2]-face_vertices[:,0])
        opposite, = set(range(4)).difference(face)
        inward = np.einsum("ei,ei->e",face_normal,vertices[index,opposite]-face_vertices[:,0]) > 0
        face_normal[inward] *= -1
        face_normal /= 2
        face_u, face_grad = displacement[index], grad[index]
        face_props = tuple(x[index] for x in props)
        for point, quadrature_weight in tri_quadrature(3):
            bary = np.zeros(4)
            bary[list(face)] = point
            du, stress, energy_density = field(face_u,face_grad,bary,*face_props)
            flux = np.einsum("eij,ei->ej",stress,du[:,:,0])
            flux[:,0] -= energy_density
            f_n = np.einsum("ei,ei->e",flux,face_normal) * quadrature_weight
            q_at = np.einsum("a,fea->fe",point,local_q[:,index])
            face_flux[:,k*n+index] += q_at * f_n
    crack = face_flux[:,boundary].sum(axis=1)
    jump = face_flux[:,~boundary].sum(axis=1)
    segments, lengths = front_segments(trace)
    norm = np.einsum("fna,n->f",q[:,segments],lengths/2)
    identity_residual = (crack + jump + volume_bulk - volume_flux) / norm
    assert np.max(abs(identity_residual/(volume_flux/norm))) < 2e-11
    rows = []
    for idx,(r,z,h) in enumerate(PROFILES):
        w = norm[idx]
        rows.append({
            "mesh_level":trace.level, "radius_um":r*1e6, "z_center_um":z*1e6, "axial_half_width_um":h*1e6,
            "discrete_J_J_m2":float(volume_flux[idx]/w),
            "crack_face_configurational_term_J_m2":float(crack[idx]/w),
            "interelement_flux_jump_term_J_m2":float(jump[idx]/w),
            "element_bulk_divergence_term_J_m2":float(volume_bulk[idx]/w),
            "closure_residual_J_m2":float(identity_residual[idx]),
        })

    scaled, ratio, lengths = mesh_quality(vertices,volume)
    front = (np.abs(vertices[:,:,0]-trace.front_x)<1e-15) & (abs(vertices[:,:,1])<1e-15)
    edge_hit = front.sum(axis=1) == 2
    shell_nodes = np.unique(c_original_shell(trace.level))
    moved_nodes = np.flatnonzero(np.any(q > 0,axis=0))
    assert np.intersect1d(shell_nodes,moved_nodes).size == 0
    shell_min_x = trace.xyz[shell_nodes,0].min()
    clearance = float(shell_min_x - trace.xyz[moved_nodes,0].max())
    assert clearance > 0
    sections = {"full_discrete_support": np.ones(n,dtype=bool), "front_edge_incident":edge_hit}
    quality = {
        "epoxy_only_support_tet_count":n,
        "supported_single_incident_crack_faces":int(boundary.sum()),
        "movable_nodes_x_separation_from_shell_nodes_m":clearance,
        "quality":{name:{"elements":int(mask.sum()),
                          "absolute_scaled_Jacobian_min_median_max":min_median_max(scaled[mask]),
                          "tet_mean_ratio_min_median_max":min_median_max(ratio[mask]),
                          "longest_edge_m_min_median_max":min_median_max(lengths[mask])}
                    for name,mask in sections.items()},
    }
    return rows,quality


def c_original_shell(level):
    with np.load(STAGE / "meshes" / f"L{level}" / "mesh.npz") as data:
        return data["tet"][data["material"] == 2] - 1


def main():
    rows, meshes = [], {}
    for level,name in CASE.items():
        trace = Trace(BASE/name,level)
        with np.load(STAGE / "meshes" / f"L{level}" / "mesh.npz") as data:
            c = data["tet"] - 1
            epoxy = data["material"] == 1
        local, meshes[str(level)] = evaluate(trace,c,epoxy)
        rows += local
    previous = HERE/"G01_LOCAL_FRACTURE_DISTRIBUTION.csv"
    with previous.open(newline="",encoding="utf8") as stream:
        parsed = list(csv.DictReader(stream))
    assert len(parsed)==len(rows)==120
    assert all(abs(r["discrete_J_J_m2"]/float(p["discrete_geometry_derivative_J_m2"])-1) < 2e-11
               for r,p in zip(rows,parsed))
    center = [r for r in rows if np.isclose(r["radius_um"],5.25) and
              np.isclose(r["z_center_um"],0) and np.isclose(r["axial_half_width_um"],25)]
    out = {"samples":len(rows),"center_window_R5p25_H25":center,"native_mesh_quality":meshes,
           "max_identity_residual_J_m2":max(abs(r["closure_residual_J_m2"]) for r in rows),
           "dependent_distribution_SHA256":sha(previous),
           "scope":"Stationary FE configurational balance over epoxy-only TET10 elements. The elementwise decomposition reconciles the numerical stress traces, without applying any physical crack-face load."}
    with (HERE/"G01_CONFIG_BALANCE.csv").open("x",newline="",encoding="utf8") as f:
        writer = csv.DictWriter(f,fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    with (HERE/"G01_CONFIG_BALANCE.json").open("x",encoding="utf8") as f:
        f.write(json.dumps(out,indent=2)+"\n")
    print(json.dumps(out,indent=2))


if __name__ == "__main__":
    main()
