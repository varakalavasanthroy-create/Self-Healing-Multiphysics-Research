"""Measure the reference area where the normal TRI6 opening exceeds the virgin onset."""

import json
from pathlib import Path

from ansys.dpf import core as dpf
import numpy as np
from scipy.integrate import quad

from read_refined_native import HERE, NATIVE_DIR, PLAN_NAME, SOURCE, face_extrema, read_json, sha, source_geometry


def roots(a, b, c):
    scale = max(abs(a), abs(b), abs(c))
    if not scale:
        return []
    a, b, c = a/scale, b/scale, c/scale
    tol = 16*np.finfo(float).eps
    if abs(a) <= tol:
        return [-c/b] if abs(b) > tol else []
    disc = b*b-4*a*c
    if disc < 0:
        return []
    branch = -.5*(b+np.copysign(np.sqrt(disc), b))
    return [branch/a, c/branch] if branch else [-b/(2*a)]


def exceedance_area_fraction(values):
    """Integrate exact positive slice lengths, splitting at branch changes."""
    low, high, _ = face_extrema(values)
    if high <= 0:
        return 0., 0.
    if low >= 0:
        return 1., 0.
    a, b, c, ab, bc, ca = values
    xx, yy = 2*(a+b-2*ab), 2*(a+c-2*ca)
    x1, y1 = b-a-xx, c-a-yy
    xy = 4*(bc-a)-xx-yy-2*(x1+y1)
    breaks = roots(xx, x1, a)
    breaks += roots(xx-xy+yy, x1-y1+xy-2*yy, a+y1+yy)
    breaks += roots(xy*xy-4*yy*xx, 2*xy*y1-4*yy*x1, y1*y1-4*yy*a)
    bounds = sorted({0., 1., *(x for x in breaks if 0 < x < 1)})

    def length(x):
        coefficients = yy, y1+xy*x, a+x1*x+xx*x*x
        endpoints = sorted({0., 1-x, *(r for r in roots(*coefficients) if 0 < r < 1-x)})
        area = 0.
        for lo, hi in zip(endpoints, endpoints[1:]):
            mid = (lo+hi)/2
            if (coefficients[0]*mid + coefficients[1])*mid + coefficients[2] > 0:
                area += hi-lo
        return area

    integrals = [quad(length, lo, hi, epsabs=1e-11, epsrel=1e-9) for lo, hi in zip(bounds, bounds[1:])]
    fraction = 2*sum(value for value, _ in integrals)
    error = 2*sum(error for _, error in integrals)
    assert -1e-12 <= fraction <= 1 + 1e-12
    return fraction, error


def self_test():
    x = np.array([0., 1., 0., .5, .5, 0.])
    for field, expected in ((x-.5, .25), (x*x-.25, .25),
                            ((x-.25)*(x-.75), .5),
                            (np.full(6, -1.), 0.)):
        np.testing.assert_allclose(exceedance_area_fraction(field)[0], expected, atol=1e-11)


def main():
    self_test()
    plan = read_json(HERE / PLAN_NAME)
    pinned = read_json(HERE / "REFINED_NATIVE_READBACK.json")
    rst = NATIVE_DIR / "G01_Mode_I_Matched_Refinement_files/dp0/SYS-1/MECH/file.rst"
    expected = next(row["sha256"] for row in pinned["sources"] if Path(row["path"]) == rst)
    assert sha(rst) == expected
    ids, lower, upper, ties, _, areas = source_geometry(plan)
    with np.load(SOURCE, allow_pickle=False) as mesh:
        xyz, tip = mesh["xyz"], float(mesh["tip_m"])
    touches_front = (np.abs(xyz[lower[:, :3]-1, 0]-tip) <= 2e-15).any(axis=1)
    onset = plan["law_C1_to_C5"][1] * plan["law_C1_to_C5"][4]
    server = dpf.start_local_server(
        ansys_path="C:/Program Files/ANSYS Inc/v261",
        config=dpf.AvailableServerConfigs.InProcessServer, as_global=False,
    )
    model = dpf.Model(str(rst), server=server)
    results = []
    for state in pinned["states"]:
        field = model.results.displacement.on_time_scoping([state["set"]]).eval()[0]
        u = np.full(max(upper.max(), np.max(field.scoping.ids))+1, np.nan)
        u[field.scoping.ids] = field.data[:, 1]
        for first, second in ties:
            if np.isnan(u[second]):
                u[second] = u[first]
        values = (u[upper]-u[lower])/onset
        maxima = np.array([face_extrema(face)[1] for face in values])
        np.testing.assert_allclose(maxima.max()*onset, state["max_exact_face_opening_m"], atol=1e-21)
        above = maxima > 1
        integrals = np.asarray([exceedance_area_fraction(face-1) for face in values[above]]).reshape(-1, 2)
        area, error = areas[above] @ integrals
        results.append({
            "saved_set": state["set"], "support_separation_m": state["support_separation_m"],
            "cohesive_faces_with_an_above_onset_region": int(above.sum()),
            "of_those_faces_touching_original_front": int((above & touches_front).sum()),
            "reference_excursion_area_m2": float(area),
            "fraction_of_full_cohesive_plane_area": float(area/areas.sum()),
            "estimated_absolute_integral_error_m2": float(error),
            "exact_peak_element_id": int(ids[np.argmax(maxima)]),
        })
    output = {
        "status": "NUMERICAL_SUBFACE_EXCURSION_MEASURED",
        "scope": "The area is measured on the planar reference facets using the quadratic normal displacement jump. It measures exposure above a provisional initiation opening. It supplies no native damage, propagation, or physical fracture area.",
        "frozen_virgin_onset_m": onset,
        "native_RST_sha256": expected,
        "states": results,
    }
    with (HERE / "REFINED_SUBFACE_EXCURSION_AREA.json").open("x", encoding="utf8") as stream:
        json.dump(output, stream, indent=2, allow_nan=False)
        stream.write("\n")
    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
