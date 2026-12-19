"""Pin the archived geometry and pressure-volume law for a PMMA modulus sensitivity."""
import hashlib
import json
from pathlib import Path
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
V09 = HERE.with_name("WORKBENCH_MULTIPHYSICS_CAMPAIGN_v09")
ROOT = HERE.parents[1]


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def write(path, body):
    with path.open("x", newline="\n", encoding="utf-8") as stream:
        stream.write(body)


previous = json.loads((V09 / "MECHANICAL_V09_PLAN.json").read_text())
archive = V09 / "G01_Mode_I_V09.wbpz"
pins = {row["path"]: row["sha256"] for row in
        json.loads((V09 / "NATIVE_MANIFEST.json").read_text())["files"]}
archive_hash = digest(archive)
assert archive_hash == pins[archive.relative_to(ROOT).as_posix()]
mesh = HERE / "G01_L0_native_solids.cdb"
with ZipFile(archive) as package:
    member, = [path for path in package.namelist() if path.endswith("/" + mesh.name)]
    data = package.read(member)
assert hashlib.sha256(data).hexdigest() == previous["required_original_cdb_sha256"]
with mesh.open("xb") as stream:
    stream.write(data)
snippets = {}
for name in ("pv_reference", "pv_load", "hydro_post"):
    prior = V09 / f"g01_v09_{name}.inp"
    assert digest(prior) == previous["snippet_sha256"][prior.name]
    content = prior.read_text()
    if name == "pv_reference":
        assert content.count("NROPT,FULL") == 1
        content = content.replace("NROPT,FULL", "NROPT,MODI")
    target = HERE / f"g01_v10_{name}.inp"
    write(target, content)
    snippets[target.name] = digest(target)
criteria = previous["predeclared_acceptance"].copy()
criteria.pop("native_minus_matlab_delta_pressure_abs_max_Pa")
criteria.pop("relative_cavity_volume_increment_error_max")
criteria.update(eos_pressure_from_native_geometry_max_difference_Pa=250.0)
plan = {**previous, "model_id": "G01_PMMA_MODULUS_SENSITIVITY_50NM",
        "scope": "Original epoxy-PMMA model and geometry, intact ligament, stationary fracture. The lower measured literature modulus is a sensitivity value.",
        "pmma_baseline_Young_Pa": 3.12e9, "pmma_Young_Pa": 2.386e9, "pmma_poisson_retained": 0.37,
        "proposed_core": "DCPD, formulation and grade open", "retained_liquid_bulk_modulus_Pa": 1.5e9,
        "modulus_source": "https://pure.rug.nl/ws/files/52733603/1_s2.0_S0142941817311935_main.pdf",
        "modulus_source_context": "Table 4 run 4, different PMMA capsules with epoxy or mercaptan; elasticity sensitivity only.",
        "newton": "Modified Newton with retained V09 force, volume and HDSP limits. Native convergence and independent EOS reconstruction required.",
        "original_archived_source_sha256": archive_hash, "snippet_sha256": snippets,
        "predeclared_acceptance": criteria}
write(HERE / "MECHANICAL_V10_PLAN.json", json.dumps(plan, indent=2) + "\n")
