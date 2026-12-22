<h1 align="center">
  <img src="docs/images/microcapsule.svg" width="100%" alt="Self-Healing Epoxy Composites — a schematic cross-section of a PMMA microcapsule">
</h1>

<p align="center">
  <a href="#the-240-case-campaign"><strong>Cases</strong></a> ·
  <a href="#read-the-studies">Studies</a> ·
  <a href="#multi-agent-architecture">Agents</a> ·
  <a href="#development-roadmap">Roadmap</a><br>
  <a href="#check-the-register">Replay</a> ·
  <a href="#restore-the-archive">Restore</a> ·
  <a href="PUBLICATION_STATUS.json">Status</a>
</p>

**Can a crack in epoxy rupture a microcapsule and draw liquid into the damaged region?** This private research archive follows that question through MATLAB models, ANSYS Mechanical analyses and Fluent simulations. The proposed composite contains spherical poly(methyl methacrylate) (PMMA) microcapsules.

> [!IMPORTANT]
> **Physical healing remains unverified.** The archive preserves numerical results, failed checks and open questions. A flow calculation with a prescribed opening can study transport, but it cannot establish that a crack created the opening.

## The 240-case campaign

The [case register](workspace/SHC-Research/ACTUAL_CAPSULE_SHELL_FRACTURE/v01/20_validation/UPDATED_240_CASE_REGISTRY.csv) combines **12 legacy geometry labels × 5 crack definitions × 4 loading modes**. Each mark below represents one candidate. The four conditional runs all use the same geometry and crack, `G01_C01`.

[![Case matrix showing four conditional structural runs in G01 and C01, one per loading mode, and 236 cases without a structural run](docs/images/case-matrix.svg)](workspace/SHC-Research/RESEARCH_PAPERS_20261129/supplement/registry_analysis.json)

The register records **zero accepted cases** for capsule fracture, a connected breach, production computational fluid dynamics (CFD) or experimental validation. The 12 geometry labels reduce to seven distinct capsule definitions under the original normalization.

[Registry analysis](workspace/SHC-Research/RESEARCH_PAPERS_20261129/supplement/registry_analysis.json) · [Original matrix figure](workspace/SHC-Research/RESEARCH_PAPERS_20261129/figures/candidate_execution_matrix.pdf) · [Evidence across 14 stages](workspace/SHC-Research/RESEARCH_PAPERS_20261129/supplement/SCIENTIFIC_ADMISSION_CROSSWALK.csv)

## Read the studies

![Conceptual cross-section of a crack approaching an amber-filled spherical microcapsule in blue epoxy](docs/images/epoxy-cross-section.webp)

*AI-generated illustration of the proposed material. See the studies below for model dimensions and simulation results.*

Start with the [manuscript collection](workspace/SHC-Research/RESEARCH_PAPERS_20261129/README.md). These drafts separate three questions that require different kinds of evidence.

| Question | What the study found |
| --- | --- |
| [Did the shell rupture?](workspace/SHC-Research/RESEARCH_PAPERS_20261129/mechanics_manuscript.md) | The G01 model retains an intact ligament of about 6 µm. Stationary fracture checks and a separate cohesive coupon leave shell rupture unresolved. |
| [How far did liquid enter a prescribed crack?](workspace/SHC-Research/RESEARCH_PAPERS_20261129/transport_manuscript.md) | At 30 µs, the simulated liquid volume corresponded to 1.755 µm of fully filled crack. This fell below the study’s 4 µm resolution threshold. |
| [Which cases actually ran?](workspace/SHC-Research/RESEARCH_PAPERS_20261129/workflow_manuscript.md) | Replaying the register separates case identity, solver execution, numerical acceptance and physical validation. |

For a claim-by-claim review, follow the [quantitative claim ledger](workspace/SELF_HEALING_RESEARCH_PAPER/consolidated/QUANTITATIVE_CLAIM_LEDGER.csv) to the [result evidence](workspace/SELF_HEALING_RESEARCH_PAPER/consolidated/RESULT_EVIDENCE_LEDGER.csv). Some native files and figures referenced by the drafts reside in the release bundles.

## Multi-agent architecture

**Local agents review the evidence. Prefect schedules the calculations.** The [default workflow](workspace/SHC-Research/research/local_agents/v20261109_01/IMPLEMENTATION_REPORT.md) ends with draft proposals. Running a fixed benchmark requires separate owner approval.

![Four local reviewers produce proposals from read-only evidence. In the approved Prefect workflow, seven LangGraph roles review the inputs before fixed MATLAB and ANSYS checks.](docs/images/agent-architecture.svg)

- **Four specialist profiles.** The [local team](workspace/SHC-Research/workflows/local_scientific_team.py) reviews the science, MATLAB implementation, structural mechanics and Fluent setup. Each profile uses Qwen3 4B through Ollama. The host retrieves evidence and instructions from a read-only [Model Context Protocol (MCP) server](workspace/SHC-Research/mcp/local_scientific_agents.py) because the model failed its direct tool-use test.
- **Seven review roles.** The [LangGraph coordinator](workspace/SHC-Research/shc/reasoning_graph.py) steps through discovery, paper analysis, physics, MATLAB, structural analysis, CFD and independent validation. It saves progress in SQLite. In a [restart test](workspace/SHC-Research/research/architecture_f/v20261108_01/ACTUAL_CHECKPOINT_RESUME_TEST.json), the coordinator resumed after approval without repeating any of the seven model calls.
- **Numerical verification.** The [Prefect workflow](workspace/SHC-Research/workflows/all_agents.py) checks the approved inputs and runs fixed solver scripts. The agents cannot launch solvers, approve material laws or certify their own proposals.

The [run log](workspace/SHC-Research/research/local_agents/v20261109_01/VERIFIED_IMPLEMENTATION_RESULT.json) records six passing MATLAB geometry tests. The structural and steady-flow benchmarks each passed on three meshes. The [architecture notes](workspace/SHC-Research/research/architecture_f/v20261108_01/CORRECTED_ARCHITECTURE_F.md) explain why transferring a fracture opening into Fluent still requires separate verification.

## Development roadmap

The equivalent filled length reached only 1.755 µm at 30 µs, below the study’s 4 µm threshold. The four specialists [reviewed the failed check and refinement data](workspace/SHC-Research/MICROCAPSULE_REAL_ANSYS_SIMULATION/19_local_llm_continuation/README.md). They proposed next steps for scientific review without starting another solver run.

| Next step | Evidence needed to move forward |
| --- | --- |
| **Verify transport** | Test Fluent initialization on an isolated two-phase case, check the wall-force balance and refine the mesh and time step independently. |
| **Connect fracture to flow** | Calibrate shell and interface failure against specimens. Demonstrate a connected breach and verify the opening geometry and mass balance before transferring it to Fluent. |
| **Measure recovery** | Measure wetting and cure kinetics for the target formulation. Compare matched virgin, damaged and healed specimens before expanding the candidate study. |

[14-stage progress report](workspace/SHC-Research/multiphysics/RESEARCH_COMPLETION_20261129/FOURTEEN_STAGE_STATUS.md) · [Experimental and numerical tasks](workspace/SELF_HEALING_RESEARCH_PAPER/consolidated/REMAINING_RESEARCH_TASKS.md)

## Check the register

With private repository access, Git and **Python 3.10+**, you can check the case counts without a solver, extra Python packages or release downloads.

```sh
git clone https://github.com/varakalavasanthroy-create/Self-Healing-Multiphysics-Research.git
cd Self-Healing-Multiphysics-Research
```

Run this in Python from the repository root. It checks the CSV against the saved SHA-256 digest before counting structural runs.

```python
import csv
import hashlib
import json
from collections import Counter
from pathlib import Path

root = Path("workspace/SHC-Research")
summary = root / "RESEARCH_PAPERS_20261129/supplement/registry_analysis.json"
record = json.loads(summary.read_text(encoding="utf-8"))
register = root / record["root_relative_source"]
assert hashlib.sha256(register.read_bytes()).hexdigest() == record["sha256"]

with register.open(encoding="utf-8-sig", newline="") as stream:
    cases = list(csv.DictReader(stream))

counts = Counter(row["capsule_structural_execution"] for row in cases)
assert len({row["case_id"] for row in cases}) == len(cases) == record["case_count"]
assert counts == record["structural_execution"]
print(len(cases), counts["CONDITIONAL_SOLVED"], counts["NOT_EXECUTED"])
```

Expected output is `240 4 236`. This reproduces the register totals only. The model inputs, calibration decisions and native solver outputs remain necessary for a scientific review.

## Archive contents

[Publication status](PUBLICATION_STATUS.json) records completion of the approved transfer with documented exclusions. The archive covers the original `vasanth_25mem4r27` workspace and the `D:/SHC-Research-Backups` native evidence collection.

| Where to look | What it preserves |
| --- | --- |
| [Workspace](workspace/) and [Git file catalog](catalogs/git_files.jsonl.gz) | 65,275 files in Git, including selected sources, records and research documents |
| [Release index](catalogs/releases/BATCH_INDEX.json) and [SHA-256 receipts](catalogs/REMOTE_ASSET_SHA256_RECEIPT.json) | 147 release assets across 12 bundles in four batches, totaling about 100.38 GB |
| [Path and date catalog](catalogs/date_and_directory_coverage.json) | 83,366 original file occurrences and 119 labeled derivatives. Identical contents can share storage while retaining distinct paths. |
| [Exclusions](catalogs/coverage/) and [derivative records](catalogs/sanitized/) | Private state, credentials, generated environments and caches remain outside the publication. Sanitized archives have separate provenance and differ from the originals. |

## Restore the archive

![Combine the Git checkout and four downloaded release batches. Verify the archive before restoring to a new directory. Investigate mismatches before proceeding.](docs/images/restore-flow.svg)

Cloning retrieves the Git layer. To reconstruct the native evidence as well, follow the [download layout](RESTORE_AND_VERIFY.md) and [restore helper guide](tools/RESTORE_PUBLICATION.md).

1. Use the [batch index](catalogs/releases/BATCH_INDEX.json) to download the required [private release assets](https://github.com/varakalavasanthroy-create/Self-Healing-Multiphysics-Research/releases). Preserve each batch’s `plan.json`, `file_catalog.jsonl`, bundle directories and manifests. Individual ZIP parts must stay together.
2. Verify all four batch directories with the offline helper. The example assumes they are under `../downloads/` relative to the checkout.
3. After verification, change `verify` to `restore` and append `--dest ../fresh-research-restore`. The destination must be new, with an existing parent, outside the repository, downloads and original source trees.

```sh
python tools/restore_publication.py verify --repo . \
  --group ../downloads/batch0001_clean \
  --group ../downloads/batch0002 \
  --group ../downloads/batch0003 \
  --group ../downloads/batch0004
```

The catalogs retain original creation and modification times. Git commit dates describe publication activity. On Windows, `--restore-creation-times` requests creation-time restoration. Some engineering projects may need manual relinking to local paths.

## Research integrity

For corrections, identify the case ID, source path, campaign version and evidence supporting the change. Preserve the original record and document revisions separately. Keep private assets within authorized channels and check applicable permissions before reuse. Archived workflows remain under their original project paths.

This continues the original **single epoxy–PMMA research project**, including the existing 240 candidate identities. Historical assumptions, failed benchmarks, conditional predictions and missing experimental calibration must be interpreted from their original evidence. No new material-system substitution or scientific qualification is implied by this repository.

Publication started on **19 December 2026 (Asia/Calcutta)**. Consult `PUBLICATION_STATUS.json` for the current transfer status.
