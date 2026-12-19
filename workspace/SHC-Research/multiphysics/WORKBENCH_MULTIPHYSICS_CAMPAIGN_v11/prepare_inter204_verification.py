"""Write a kinematic pure-mode-I INTER204 constitutive verification specimen."""

import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
SPECIMEN = HERE / "INTER204_VERIFICATION"
E = 3.4e9
NU = 0.35
KI = 0.55e6
STRENGTH = 39e6
ALPHA = 2.5e-5
GC = KI**2 * (1 - NU**2) / E
FINAL_OPENING = 2 * GC / STRENGTH
PEAK_OPENING = ALPHA * FINAL_OPENING
SIZE = 40e-6
AREA = 0.5 * SIZE**2
APICES = (-SIZE, SIZE)
LABEL = "Mode I INTER204 law verification"
PLACEMENT = ((0.0, 0.0, 0.0), (0.0, 0.0, SIZE), (SIZE, 0.0, 0.0))
EDGES = ((0, 1), (1, 2), (2, 0), (0, 3), (1, 3), (2, 3))


def write(name, value):
    path = SPECIMEN / name
    with path.open("x", encoding="utf-8", newline="\n") as stream:
        stream.write(value if value.endswith("\n") else value + "\n")
    return hashlib.sha256(path.read_bytes()).hexdigest()


def build_model():
    nodes = []
    connect = []
    for index, apex in enumerate(APICES):
        a, b, c = PLACEMENT
        if index:
            b, c = c, b
        vertices = [a, b, c, (0.0, apex, 0.0)]
        coordinates = vertices + [
            tuple((v + w) / 2 for v, w in zip(vertices[left], vertices[right], strict=True))
            for left, right in EDGES
        ]
        nodes.extend(coordinates)
        # Both base-to-apex orderings above are negative signed. Reverse once.
        connect.append([10 * index + i for i in (1, 3, 2, 4, 7, 6, 5, 8, 10, 9)])

    def exponential(value):
        mantissa, exponent = f"{value:.13E}".split("E")
        return f"{mantissa}E{int(exponent):+04d}".rjust(21)

    lines = [
        "/PREP7", "ETBLOCK,1,1", "(2i9,19a9)",
        f"{1:9d}{187:9d}" + f"{0:9d}" * 19, f"{-1:9d}",
        "NBLOCK,6,SOLID,20,20", "(3i9,6e21.13e3)",
    ]
    for i, xyz in enumerate(nodes, 1):
        lines.append(f"{i:9d}{0:9d}{0:9d}" + "".join(exponential(x) for x in xyz))
    lines += ["N,UNBL,LOC,       -1,", "EBLOCK,19,SOLID,2,2", "(19i10)"]
    for i, conn in enumerate(connect, 1):
        record = [1, 1, 1, 1, 0, 0, 0, 0, 10, 0, i] + conn
        lines += ["".join(f"{v:10d}" for v in record[:19]), "".join(f"{v:10d}" for v in record[19:])]
    lines += [f"{-1:10d}", f"MP,EX,1,{E}", f"MP,PRXY,1,{NU}", "FINISH"]
    return "\n".join(lines)


def native_commands(knots):
    # Bottom and top paths share physical locations with alternate node IDs.
    # K=L=S, O=P=W follow the documented INTER204 triangular degeneration.
    bottom = [1, 2, 3, 3, 5, 6, 3, 7]
    top = [11, 13, 12, 12, 17, 16, 12, 15]
    lines = [
        "FINISH", "/PREP7", "ALLSEL,ALL",
        "ET,90,INTER204", "TB,CZM,90,,,BILI",
        f"TBDATA,1,{STRENGTH:.17e},{FINAL_OPENING:.17e},{-STRENGTH:.17e},{FINAL_OPENING:.17e},{ALPHA:.17e}",
        "TYPE,90", "MAT,90", "REAL,0", "ESYS,0",
        "EN,3," + ",".join(map(str, bottom[:4] + top[:4])),
        "EMORE," + ",".join(map(str, bottom[4:] + top[4:])),
        "FINISH", "/SOLU", "ANTYPE,STATIC", "NLGEOM,OFF", "NROPT,FULL", "EQSLV,SPARSE",
        "KBC,0", "AUTOTS,OFF", "NSUBST,40,40,40", "NEQIT,12", "OUTRES,ALL,ALL",
        f"*DIM,V11OPEN,TABLE,{len(knots)},1,1,TIME",
    ]
    for i, (time, opening) in enumerate(knots, 1):
        lines += [f"V11OPEN({i},0)={time:.17e}", f"V11OPEN({i},1)={opening:.17e}"]
    for node in range(1, 21):
        if node != 14:
            lines.append(f"D,{node},UX,0")
        lines += [f"D,{node},UZ,0", f"D,{node},UY," + ("0" if node <= 10 else "%V11OPEN%")]
    lines += ["ALLSEL,ALL", "TIME,1.0"]
    return "\n".join(lines)


def main():
    SPECIMEN.mkdir(exist_ok=False)
    knots = [
        (0.0, 0.0), (0.20, PEAK_OPENING / 2), (0.30, PEAK_OPENING),
        (0.40, FINAL_OPENING * 0.25), (0.55, FINAL_OPENING * 0.50),
        (0.65, FINAL_OPENING * 0.25), (0.75, FINAL_OPENING * 0.50),
        (0.90, FINAL_OPENING), (1.00, FINAL_OPENING * 1.10),
    ]
    pins = {
        "inter204_support.cdb": write("inter204_support.cdb", build_model()),
        "inter204_mode_I.inp": write("inter204_mode_I.inp", native_commands(knots)),
    }
    plan = {
        "scope": "Native pure Mode I zero-thickness element verification using two kinematically translated quadratic tetrahedra. No target material calibration and no G01 growth inference.",
        "label": LABEL,
        "matrix_E_Pa": E, "matrix_nu": NU, "conditional_KIc_Pa_sqrt_m": KI,
        "conditional_normal_traction_Pa": STRENGTH, "normal_energy_J_per_m2": GC,
        "initial_to_final_opening_ratio": ALPHA, "peak_opening_m": PEAK_OPENING,
        "final_opening_m": FINAL_OPENING, "interface_area_m2": AREA,
        "tangential_placeholders": "Same stiffness scale, no calibrated tangential law. Zero tangential jumps imposed.",
        "native_load_knots_time_s_and_opening_m": knots,
        "native_substeps": 40,
        "frozen_verification": {
            "max_normal_reaction_error_over_peak": 5e-3,
            "max_force_balance_error_over_peak": 5e-5,
            "max_relative_total_energy_error": 5e-3,
            "max_tangential_reaction_over_peak": 5e-5,
            "max_opening_error_m": 1e-11,
            "expected_complete_substeps": 40,
        },
        "hashes": pins,
    }
    write("INTER204_VERIFICATION_PLAN.json", json.dumps(plan, indent=2))
    print(json.dumps(plan, indent=2))


if __name__ == "__main__":
    main()
