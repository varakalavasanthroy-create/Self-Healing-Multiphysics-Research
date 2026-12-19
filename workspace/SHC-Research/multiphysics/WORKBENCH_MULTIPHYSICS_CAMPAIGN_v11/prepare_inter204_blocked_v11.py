"""Create a second cohesive coupon import in the archived V10 blocked CDB layout."""
from pathlib import Path
import hashlib
import json

import numpy as np

from prepare_inter204_verification import build_model


HERE = Path(__file__).resolve().parent
SOURCE = HERE / "INTER204_VERIFICATION"
OUTPUT = HERE / "INTER204_VERIFICATION_02"
PREDECESSOR = HERE.parent / "WORKBENCH_MULTIPHYSICS_CAMPAIGN_v10/FULL_NEWTON_RETRY/G01_L0_native_solids.cdb"


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def step1():
    generated = build_model().splitlines()
    points = generated[7:27]
    records = generated[30:34]
    xyz = np.array([[float(row[pos:pos + 21]) for pos in (27, 48, 69)] for row in points])
    for i in (0, 2):
        joined = records[i] + records[i + 1]
        integers = [int(joined[pos:pos + 10]) for pos in range(0, len(joined), 10)]
        # Recheck the signed SOLID187 Jacobian from archived CDB fields.
        tetra = xyz[np.asarray(integers[11:15]) - 1]
        assert len(integers) == 21 and np.linalg.det((tetra[1:] - tetra[0]).T) > 0
    with PREDECESSOR.open(encoding="ascii") as stream:
        prefix = [next(stream).rstrip() for _ in range(15)]
    assert prefix[0].startswith("/COM,ANSYS RELEASE 2026 R1") and prefix[-1] == "DOF,DELETE"
    # Match the proven block-card formatting. Attribute 1 is active throughout.
    prefix[0] = "/COM,ANSYS RELEASE 2026 R1           BUILD 26.1      UP20260202"
    prefix[7:11] = ["NUMOFF,NODE,       20", "NUMOFF,ELEM,        2", "NUMOFF,MAT ,        1", "NUMOFF,TYPE,        1"]
    lines = prefix + [
        "ETBLOCK,        1,        1", generated[2], generated[3], generated[4],
        "MAT ,        1", "TYPE,        1", "NBLOCK,6,SOLID,       20,       20", generated[6],
        *points, generated[27], "EBLOCK,19,SOLID,         2,         2", generated[29], *records, generated[34],
        "MPTEMP,UNBL, 1, 1,  0.00000000    ,",
        "MPDATA,UNBL, 1,EX  ,       1, 1, 3.400000000E+09,",
        "MPTEMP,UNBL, 1, 1,  0.00000000    ,",
        "MPDATA,UNBL, 1,PRXY,       1, 1, 0.350000000    ,",
        "/GO", "FINISH",
    ]
    blocked = "\r\n".join(lines + [""]).encode("ascii")
    plan = json.loads((SOURCE / "INTER204_VERIFICATION_PLAN.json").read_text(encoding="utf8"))
    old = (SOURCE / "inter204_support.cdb").read_bytes()
    snip = (SOURCE / "inter204_mode_I.inp").read_bytes()
    assert sha(old) == plan["hashes"]["inter204_support.cdb"]
    assert sha(snip) == plan["hashes"]["inter204_mode_I.inp"]
    plan["first_attempt_cdb_sha256"] = sha(old)
    plan["first_attempt_blocked_file_rejection"] = "../INTER204_VERIFICATION/WORKBENCH_CONFIGURATION.log"
    plan["hashes"]["inter204_support.cdb"] = sha(blocked)
    OUTPUT.mkdir(exist_ok=False)
    for name, raw in (("inter204_support.cdb", blocked), ("inter204_mode_I.inp", snip),
                      ("INTER204_VERIFICATION_PLAN.json", json.dumps(plan, indent=2).encode("utf8"))):
        with (OUTPUT / name).open("xb") as stream:
            stream.write(raw)
    print(json.dumps(plan["hashes"], indent=2))


if __name__ == "__main__":
    step1()
