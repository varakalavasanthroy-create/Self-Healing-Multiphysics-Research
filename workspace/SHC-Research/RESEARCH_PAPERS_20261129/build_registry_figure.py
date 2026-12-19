"""Read the pinned case registry and plot execution without promoting case status."""

import csv
import hashlib
import json
import re
from collections import Counter
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
from matplotlib import pyplot as plt
from matplotlib.colors import ListedColormap
import numpy as np


HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent / "ACTUAL_CAPSULE_SHELL_FRACTURE/v01/20_validation/UPDATED_240_CASE_REGISTRY.csv"
STATUS = SOURCE.with_name("SCIENTIFIC_ADMISSION_STATUS.json")
FIGURES = HERE / "figures"
SUPPLEMENT = HERE / "supplement"
MODES = {1: "I", 2: "II", 3: "III", 4: "Mixed"}


def build():
    expected = json.loads(STATUS.read_text(encoding="utf-8-sig"))
    content = SOURCE.read_bytes()
    assert hashlib.sha256(content).hexdigest() == expected["registry_sha256"]
    with SOURCE.open(encoding="utf-8-sig", newline="") as handle:
        rows = list(csv.DictReader(handle))
    cases = {row["case_id"]: row for row in rows}
    assert len(cases) == len(rows) == 240
    assert set(cases) == {f"G{g:02d}_C{c:02d}_M{m}" for g in range(1, 13) for c in range(1, 6) for m in MODES}
    summary = Counter(row["capsule_structural_execution"] for row in rows)
    status_counts = Counter(row["status"] for row in rows)
    geometry_hashes = {row["capsule_hash"] for row in rows}
    stages = ("capsule_fracture_qualification", "capsule_breach_rupture", "hydraulic_connection", "Fluent_admission",
              "CFD_completion", "cure_model_qualification", "mechanical_recovery", "experimental_validation")
    retained = [row["case_id"] for row in rows if row["capsule_structural_execution"] == "CONDITIONAL_SOLVED"]
    assert len(retained) == 4 and len(geometry_hashes) == 7
    assert all(row["fracture_admitted"].lower() == "false" and row["hydraulic_connection"] == "NOT_DEMONSTRATED"
               and row["CFD_admitted"].lower() == "false" for row in rows)

    panel = np.zeros((12, 20), dtype=int)
    for case in retained:
        g, c, m = map(int, re.fullmatch(r"G(\d+)_C(\d+)_M(\d)", case).groups())
        panel[g - 1, (m - 1) * 5 + c - 1] = 1
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "pdf.fonttype": 42})
    fig, ax = plt.subplots(figsize=(9.4, 4.6), layout="constrained")
    ax.imshow(panel, cmap=ListedColormap(["#e8ebed", "#2c6e87"]), vmin=0, vmax=1, interpolation="none", aspect="auto")
    for edge in np.arange(-0.5, 20.5, 1):
        ax.axvline(edge, lw=1 if (edge + 0.5) % 5 == 0 else 0.38, color="white")
    for edge in np.arange(-0.5, 12.5, 1):
        ax.axhline(edge, lw=0.38, color="white")
    ax.set_xticks([2, 7, 12, 17], [f"Mode {label}" if label != "Mixed" else "Mixed mode" for label in MODES.values()])
    ax.set_yticks(range(12), [f"G{value:02d}" for value in range(1, 13)])
    ax.set_ylabel("Legacy geometry identifier")
    ax.set_xlabel("Five crack definitions per loading block, C01 to C05")
    ax.tick_params(axis="both", length=0)
    for spine in ax.spines.values():
        spine.set_visible(False)
    from matplotlib.patches import Patch
    ax.legend(handles=[Patch(color="#2c6e87", label="Conditional structural execution (4)"),
                       Patch(color="#e8ebed", label="No structural execution (236)")],
              loc="upper center", bbox_to_anchor=(0.5, 1.13), ncol=2, frameon=False)
    FIGURES.mkdir(exist_ok=True)
    SUPPLEMENT.mkdir(exist_ok=True)
    fig.savefig(FIGURES / "candidate_execution_matrix.png", dpi=280)
    fig.savefig(FIGURES / "candidate_execution_matrix.pdf")
    plt.close(fig)

    evidence = {"root_relative_source": SOURCE.relative_to(HERE.parent).as_posix(),
                "sha256": hashlib.sha256(content).hexdigest(), "case_count": len(rows),
                "geometry_definition_hashes": len(geometry_hashes), "structural_execution": dict(summary),
                "case_status": dict(status_counts), "conditionally_executed_ids": retained,
                "field_counts": {stage: dict(Counter(row[stage] for row in rows)) for stage in stages}}
    (SUPPLEMENT / "registry_analysis.json").write_text(json.dumps(evidence, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"case_count": len(rows), "execution": dict(summary), "structural_ids": retained}, indent=2))


if __name__ == "__main__":
    build()
