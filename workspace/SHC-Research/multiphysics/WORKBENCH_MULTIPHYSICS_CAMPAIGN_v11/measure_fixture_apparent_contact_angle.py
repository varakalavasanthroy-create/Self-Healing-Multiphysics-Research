"""Infer geometric wetting angle from native VOF fields on the stationary vent."""

import argparse
import hashlib
import json
from pathlib import Path
import sys

import numpy as np
from scipy.optimize import least_squares
from scipy.spatial import cKDTree

HERE = Path(__file__).resolve().parent
V07 = HERE.with_name("WORKBENCH_MULTIPHYSICS_CAMPAIGN_v07")
sys.path.insert(0, str(V07))
from meniscus_geometry_v07 import CHORD, FOLDER, HEIGHT, LOWER, MESH, RADIUS, THETA, UPPER

NEW = HERE / "WALL_ALIGNED_FIXTURE"
UM = 1e-6
WALL_UM = HEIGHT / (2 * UM)
LEFT_UM, RIGHT_UM = (v * HEIGHT / UM for v in (LOWER, UPPER))
RADIUS_UM = RADIUS * HEIGHT / UM


def cross(first, second):
    return first[0] * second[1] - first[1] * second[0]


def disk_area(polygon, center, radius):
    """Geometric overlap by oriented disk–triangle integration, in µm²."""
    q = polygon - center
    radius_sq = radius**2
    area = 0.
    for a,b in zip(q, np.roll(q, -1, axis=0)):
        e = b-a
        delta = float(e@e)
        ab = float(a@e)
        discr = ab**2 - delta * (float(a@a) - radius_sq)
        t = [0., 1.]
        if discr > 0.:
            length = np.sqrt(discr)
            t[1:1] = [k for k in ((-ab-length)/delta,(-ab+length)/delta) if 0. < k < 1.]
        for lo,hi in zip(t[:-1],t[1:]):
            u,v = a+lo*e, a+hi*e
            mid = (u+v)*.5
            wedge = cross(u,v)
            if mid@mid <= radius_sq:
                area += .5*wedge
            else:
                area += .5*radius_sq*np.arctan2(wedge,float(u@v))
    return max(area, 0.)


def registered(geometry, state, mixed):
    with np.load(geometry) as init:
        points = init["points"] / UM
        area = init["areas"] / UM**2
        centres = init["centres"]
        if mixed:
            ids = init["cell_nodes"]
            bounds = init["offsets"]
            polygons = np.split(ids, bounds[1:-1])
        else:
            polygons = init["triangles"]
    with np.load(state) as native:
        native_xy = native["xy_m"] if "xy_m" in native else native["centres"]
        native_area = native["volume_per_depth_m2"] if "volume_per_depth_m2" in native else native["areas"]
        error, order = cKDTree(native_xy).query(centres)
        assert error.max() < 1e-13 and len(centres) == len(native_area) == len(np.unique(order))
        assert np.allclose(native_area[order] / UM**2, area, rtol=1e-6, atol=1e-8)
        alpha = native["alpha"][order]
        assert np.all(np.isfinite(alpha)) and np.all(alpha >= -1e-6) and np.all(alpha <= 1.+1e-6)
        time = float(native["time_s"]) if "time_s" in native else 0.
    return points, polygons, area, centres/UM, alpha, time


def fit_circle(points, polygons, area, centers, alpha, x_arc, wall, depth):
    # Select the same fixed physical bands on each mesh, including pure buffer cells.
    in_region = (centers[:,0] > x_arc-4.) & (centers[:,0] < x_arc+6.)
    if x_arc == RIGHT_UM:
        in_region = (centers[:,0] > x_arc-6.) & (centers[:,0] < x_arc+4.)
    if wall is not None:
        in_region &= abs(centers[:,1] - wall) <= depth
    assert in_region.sum() > 4
    indices = np.flatnonzero(in_region)
    assert np.sum((alpha[indices] > 1e-4) & (alpha[indices] < 1.-1e-4)) >= 3
    poly, area, liquid = [points[polygons[i]] for i in indices], area[indices], alpha[indices]
    weight = np.sqrt(area / area.sum())

    side = -1 if x_arc == LEFT_UM else 1
    x_center = x_arc + side * CHORD * HEIGHT / UM
    initial = np.array([x_center, 0., RADIUS_UM])
    # Constraints retain the correct local half of the circle within the vent.
    bounds = ([x_center-8., -4., 14.5], [x_center+8., 4., 30.])
    assert all((np.min(cell[:,0]) > bounds[1][0] if side < 0 else
                np.max(cell[:,0]) < bounds[0][0]) for cell in poly)

    def fraction(parameters):
        x,y,r = parameters
        return 1. - np.clip([disk_area(cell, (x,y), r)/a for cell,a in zip(poly,area)], 0.,1.)

    opt = least_squares(lambda z: weight * (fraction(z)-liquid), initial, bounds=bounds,
                        x_scale=np.array([5.,2.,5.]), ftol=1e-11, xtol=1e-11, gtol=1e-11,
                        max_nfev=150)
    singular = np.linalg.svd(opt.jac, compute_uv=False)
    x,y,r = opt.x
    walls = (-WALL_UM,WALL_UM) if wall is None else (wall,)
    angle = {str(w): float(np.degrees(np.arccos(abs(w-y) / r))) for w in walls}
    contacts = {str(w): float(x-side*np.sqrt(r*r-(w-y)**2)) for w in walls}
    return {
        "success": bool(opt.success),
        "bounded_solution": bool(np.any(opt.active_mask)),
        "sample_cells": len(poly),
        "mixed_sample_cells": int(np.sum((liquid>1e-4)&(liquid<1.-1e-4))),
        "circle_parameters_um": {"x":float(x),"y":float(y),"radius":float(r)},
        "circle_curvature_m_inv": float(1./(r*UM)),
        "wall_apparent_angles_deg": angle,
        "wall_contact_positions_um": contacts,
        "area_weighted_vof_rms_error": float(np.linalg.norm(opt.fun)),
        "jacobian_singular_values_um_inv": singular.tolist(),
        "jacobian_condition": float(singular[0]/singular[-1]) if singular[-1] else None,
    }


def analyse(geometry, state, mixed):
    points, polygons, area, centres, alpha, endpoint = registered(geometry,state,mixed)
    arcs = {}
    for arc_name,x in (("left",LEFT_UM),("right",RIGHT_UM)):
        result = {"whole_arc":fit_circle(points,polygons,area,centres,alpha,x,None,None)}
        for label,sign in (("lower",-1.),("upper",1.)):
            result[label+"_wall_band"] = {
                str(depth):fit_circle(points,polygons,area,centres,alpha,x,sign*WALL_UM,depth)
                for depth in (3.,4.,6.)}
        arcs[arc_name] = result
    return {
        "state": str(state.relative_to(HERE.parent)),
        "geometry": str(geometry.relative_to(HERE.parent.parent)),
        "state_sha256":hashlib.sha256(state.read_bytes()).hexdigest(),
        "time_s": endpoint,
        "arcs": arcs,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--new-native", type=Path)
    parser.add_argument("--output", default=HERE/"WALL_ANGLE_GEOMETRY_DIAGNOSTIC.json", type=Path)
    args = parser.parse_args()
    samples = {
        "old_analytic": analyse(MESH, FOLDER/"MENISCUS_INITIAL_GEOMETRY.npz", False),
        "old_native": analyse(MESH, FOLDER/"CASE/endpoint.npz", False),
        "new_analytic": analyse(NEW/"MIXED_TOPOLOGY.npz", NEW/"MENISCUS_INITIAL_GEOMETRY.npz", True),
    }
    for k in ("old_analytic", "new_analytic"):
        for arc in samples[k]["arcs"].values():
            assert arc["whole_arc"]["area_weighted_vof_rms_error"] < 1e-10
            angle_checks = [arc["whole_arc"], *arc["lower_wall_band"].values(), *arc["upper_wall_band"].values()]
            assert all(abs(a-np.degrees(THETA)) < 1e-6
                       for record in angle_checks for a in record["wall_apparent_angles_deg"].values())
    if args.new_native:
        samples["new_native"] = analyse(NEW/"MIXED_TOPOLOGY.npz", args.new_native.resolve(), True)
    report = {
        "classification": "Geometric apparent contact-angle fit to cell-average phase volumes",
        "imposed_angle_deg":float(np.degrees(THETA)),
        "method": "Constrained circle fit to exact liquid fraction of each triangle or quad. Area-weighted residual. Fixed physical arc region and fixed 3, 4 and 6 µm wall bands.",
        "limits": "Diagnostic only; fitted apparent angle is not the imposed Fluent angle, PLIC normal or native cell curvature. Narrow-band fits can be poorly resolved or approach parameter bounds. Compare band scatter and Jacobian condition.",
        "samples": samples,
    }
    with args.output.open("x",encoding="utf-8") as stream:
        json.dump(report,stream,indent=2)
        stream.write("\n")
    print(args.output)


if __name__ == "__main__":
    main()
