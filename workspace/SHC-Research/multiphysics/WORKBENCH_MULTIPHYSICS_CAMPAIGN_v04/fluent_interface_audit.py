"""Offline pressure, VOF and mesh readback at the retained A03 interface."""
import argparse
import csv
import hashlib
import json
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
V03 = HERE.with_name("WORKBENCH_MULTIPHYSICS_CAMPAIGN_v03")
STUDY = ROOT / "MICROCAPSULE_REAL_ANSYS_SIMULATION/remaining_stages_validation/v20261116_04/07_numerical_verification/three_grid_native_study"
MESH = STUDY / "07_fluent_meshes/CFD01_L1" / "topology.npz"
SETUP = STUDY / "08_fluent_cases/CFD01_L1_A03" / "setup.json"


def digest(path):
    with path.open("rb") as stream:
        hash_value = hashlib.sha256()
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            hash_value.update(block)
        return hash_value.hexdigest()


def mesh_edges(connectivity):
    ordered_edges = np.sort(np.stack((connectivity, np.roll(connectivity, -1, axis=1)), axis=-1), axis=2)
    edges, inverse, counts = np.unique(ordered_edges.reshape(-1, 2), axis=0,
                                       return_inverse=True, return_counts=True)
    assert counts.max() == 2
    ordering = np.argsort(inverse, kind="stable")
    start = np.cumsum(counts) - counts
    owners = ordering[start[counts == 2]] // 3
    neighbors = ordering[start[counts == 2] + 1] // 3
    return edges[counts == 2], np.stack((owners, neighbors), axis=1)


def extract_crossings(xy, alpha, pair, threshold):
    liq = alpha >= threshold
    chosen = pair[liq[pair[:, 0]] != liq[pair[:, 1]]]
    liquid_first = liq[chosen[:, 0]]
    liq_ids = np.where(liquid_first, chosen[:, 0], chosen[:, 1])
    gas_ids = np.where(liquid_first, chosen[:, 1], chosen[:, 0])
    frac = (alpha[liq_ids] - threshold) / (alpha[liq_ids] - alpha[gas_ids])
    crossings = xy[liq_ids] + frac[:, None] * (xy[gas_ids] - xy[liq_ids])
    return crossings, liq_ids, gas_ids


def sided_pressure(p, tree, source_ids, xyz, xy, scale):
    """Affine trace estimate from distinct, pure-phase cell centers."""
    dist, local_ids = tree.query(xy, k=min(14, len(source_ids)))
    selected = (dist > 0) & (dist <= 5 * scale)
    ids = source_ids[local_ids[selected]]
    if len(ids) < 4:
        return None
    offset = (xyz[ids] - xy) / scale
    weight = 1 / np.maximum(.25, np.linalg.norm(offset, axis=1))
    a = weight[:, None] * np.column_stack((np.ones(len(ids)), offset))
    if np.linalg.cond(a) > 40:
        return None
    fit, _, _, _ = np.linalg.lstsq(a, p[ids] * weight, rcond=None)
    return float(fit[0]), float(np.linalg.norm(fit[1:]) / scale), int(len(ids))


def local_curvature(xy, strip_sign, retain_fraction):
    """Plot-level curvature proxy from a local graph fit, separate from Fluent curvature."""
    y = xy[:, 1]
    span = float(np.ptp(y))
    if span <= 0:
        return None
    center = float((y.max() + y.min()) / 2)
    t = (y - center) / span
    window = np.abs(t) <= retain_fraction / 2
    if np.count_nonzero(window) < 5:
        return None
    x_center = float(np.mean(xy[window, 0]))
    p = np.polynomial.polynomial.polyfit(t[window], (xy[window, 0] - x_center) / span, deg=2)
    residual = xy[window, 0] - (x_center + span * np.polynomial.polynomial.polyval(t[window], p))
    return dict(fit_points=int(np.count_nonzero(window)), transverse_span_um=1e6*float(np.ptp(y[window])),
                signed_center_curvature_per_m=float(-strip_sign * 2*p[2] / span / (1+p[1]**2)**1.5),
                fit_rms_um=1e6*float(np.sqrt(np.mean(residual**2))))


def load_inputs():
    setup = json.loads(SETUP.read_text())
    forces = setup["models"]["multiphase"]["phase_interaction"]["forces"]
    sigma = float(forces["surface_tension"][0]["ppt_constant"])
    theta_setting = setup["boundary_conditions"]["wall"]["solid_wall"]["phase"]["mixture"]["multiphase"]
    theta = float(theta_setting["contact_angles"]["phase-2-phase-1"]["value"])
    assert forces["surface_tension_model"] and forces["wall_adhesion"]
    return sigma, theta


def run(package=None):
    sigma, theta = load_inputs()
    source = V03 / "A03_LOCAL_CONTINUITY_03"
    paths = [("BASELINE_QUALIFIED_15_NS", source / "accepted.npz"),
             ("FAILED_ORIGINAL_16P5_NS", source / "failed_full.npz")]
    if package:
        paths.extend((f"CSS_{path.stem.upper()}", path) for path in sorted(package.glob("step_*.npz")))

    mesh = np.load(MESH)
    nodes, tri, xy, a = (mesh[k] for k in ("points", "triangles", "centres", "areas"))
    assert len(xy) == len(tri) == 14981 and len(nodes) == 7917
    assert np.allclose(nodes[tri].mean(axis=1), xy, rtol=0, atol=1e-12)
    _, pair = mesh_edges(tri)
    assert len(pair) == 22046
    lens = np.linalg.norm(nodes[tri] - nodes[np.roll(tri, -1, axis=1)], axis=2)
    shape = (4*np.sqrt(3)*a) / (lens*lens).sum(axis=1)
    hh = np.sqrt(a)

    rows = []
    sources = {str(path.relative_to(ROOT)): digest(path) for _, path in paths}
    details = {"surface_tension_N_m": sigma, "recorded_wall_contact_angle_degree": float(np.rad2deg(theta)),
               "planar_parallel_wall_capillary_scale_Pa": {
                    "10um": 2*sigma*float(np.cos(theta))/1e-5,
                    "20um": 2*sigma*float(np.cos(theta))/2e-5},
               "planar_free_88p2um_circle_scale_Pa": sigma/(88.2e-6),
               "mesh_sha256": digest(MESH), "historical_setup_json_sha256": digest(SETUP),
               "state_sha256": sources, "states": {}}
    for name, path in paths:
        field = np.load(path)
        alpha, p = field["alpha"], field["pressure_Pa"]
        u = np.linalg.norm(field["velocity_m_s"], axis=1)
        assert np.allclose(xy, field["xy_m"], rtol=0, atol=1e-12)
        assert np.allclose(a, field["volume_per_depth_m2"], rtol=1e-6, atol=1e-21)
        assert np.isfinite(p).all()
        details["states"][name] = state = dict(time_s=float(field["time_s"]),
            pressure_min_Pa=float(p.min()), pressure_max_Pa=float(p.max()), max_speed_m_s=float(u.max()),
            alpha_0p001_to_0p999=int(np.count_nonzero((alpha > .001) & (alpha < .999))),
            alpha_0p05_to_0p95=int(np.count_nonzero((alpha > .05) & (alpha < .95))),
            necks={})

        pure = {label: np.flatnonzero(mask) for label, mask in (("liquid", alpha > .999), ("gas", alpha < .001))}
        trees = {label: cKDTree(xy[ids]) for label, ids in pure.items()}
        for side, sign in (("crack_entrance", +1), ("gas_vent_entrance", -1)):
            cross, lid, gid = extract_crossings(xy, alpha, pair, .5)
            select = sign * cross[:, 0] > 80e-6
            cross, lid, gid = cross[select], lid[select], gid[select]
            if len(cross) < 5:
                raise ValueError(f"Insufficient retained interface segments for {name}/{side}: {len(cross)}")
            native_delta = p[lid] - p[gid]
            spacing = np.linalg.norm(xy[lid] - xy[gid], axis=1)
            ids = np.unique(np.r_[lid, gid])
            fits = []
            for alpha_cut in (.45, .50, .55):
                sxy, _, _ = extract_crossings(xy, alpha, pair, alpha_cut)
                for keep in (.75, 1.0):
                    fit = local_curvature(sxy[sign * sxy[:, 0] > 80e-6], sign, keep)
                    if fit is not None:
                        fits.append(dict(alpha_cut=alpha_cut, retained_fraction=keep,
                                         sigma_curvature_Pa=sigma*fit["signed_center_curvature_per_m"], **fit))
            extrapolated = []
            for q, lc, gc, dl, dx in zip(cross, lid, gid, native_delta, spacing):
                scale = float(max(hh[lc], hh[gc]))
                el, eg = (sided_pressure(p, trees[key], pure[key], xy, q, scale) for key in ("liquid", "gas"))
                trace = None if el is None or eg is None else el[0] - eg[0]
                if trace is not None:
                    extrapolated.append(trace)
                rows.append(dict(state=name, time_s=float(field["time_s"]), opening=side,
                                 x_um=1e6*float(q[0]), y_um=1e6*float(q[1]),
                                 liquid_cell=int(lc), gas_cell=int(gc),
                                 liquid_pressure_Pa=float(p[lc]), gas_pressure_Pa=float(p[gc]),
                                 pressure_jump_neighbor_Pa=float(dl), pressure_slope_center_line_Pa_m=float(dl/dx),
                                 phase_affine_trace_jump_Pa=trace, cell_center_spacing_um=float(1e6*dx),
                                 liquid_alpha=float(alpha[lc]), gas_alpha=float(alpha[gc]),
                                 liquid_speed_m_s=float(u[lc]), gas_speed_m_s=float(u[gc]),
                                 liquid_triangle_shape=float(shape[lc]), gas_triangle_shape=float(shape[gc])))
            state["necks"][side] = dict(
                transitions=int(len(native_delta)), phase_neighbor_jump_median_Pa=float(np.median(native_delta)),
                phase_neighbor_jump_min_Pa=float(native_delta.min()),
                phase_neighbor_jump_max_Pa=float(native_delta.max()),
                phase_affine_trace_jump_median_Pa=float(np.median(extrapolated)) if extrapolated else None,
                phase_affine_trace_count=len(extrapolated),
                center_slope_abs_max_Pa_m=float(np.max(abs(native_delta/spacing))),
                min_equilateral_normalized_triangle_shape=float(shape[ids].min()),
                cell_center_spacing_min_um=1e6*float(spacing.min()),
                cell_center_spacing_max_um=1e6*float(spacing.max()),
                adjacent_speed_max_m_s=float(u[ids].max()), geometric_fit_ensemble=fits)
        print(name, [(key, val["phase_neighbor_jump_median_Pa"], val["phase_neighbor_jump_min_Pa"],
                       val["phase_neighbor_jump_max_Pa"]) for key, val in state["necks"].items()])

    where = package if package else HERE
    with (where / "A03_INTERFACE_CROSSECTIONS.csv").open("x", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)
    (where / "A03_INTERFACE_AUDIT.json").write_text(json.dumps(details, indent=2, allow_nan=False)+"\n", encoding="utf-8")
    render(rows, where)
    return details


def render(rows, where):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, axes = plt.subplots(2, 2, figsize=(10, 7), sharex="col", constrained_layout=True)
    for column, side in enumerate(("crack_entrance", "gas_vent_entrance")):
        for state in dict.fromkeys(row["state"] for row in rows):
            picked = sorted((row for row in rows if row["opening"] == side and row["state"] == state),
                            key=lambda row: row["y_um"])
            xx, yy = [row["y_um"] for row in picked], [row["pressure_jump_neighbor_Pa"]/1e3 for row in picked]
            axes[0, column].plot(xx, yy, "o-", markersize=3, label=state.replace("_", " ").title())
            axes[1, column].plot(xx, [max(row["gas_speed_m_s"], row["liquid_speed_m_s"]) for row in picked],
                                 "o-", markersize=3)
        axes[0, column].set_title(side.replace("_", " ").capitalize())
        axes[1, column].set_xlabel("Transverse coordinate (µm)")
        for ax in axes[:, column]:
            ax.grid(alpha=.2)
    axes[0, 0].set_ylabel("Adjacent-cell liquid–gas pressure (kPa)")
    axes[1, 0].set_ylabel("Larger adjacent-cell speed (m/s)")
    axes[0, 1].legend(fontsize=8)
    fig.savefig(where / "A03_INTERFACE_PRESSURE_SPEED.png", dpi=165)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--css-path", type=Path)
    run(parser.parse_args().css_path)
