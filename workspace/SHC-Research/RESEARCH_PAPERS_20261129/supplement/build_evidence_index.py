"""Build local source, visual asset, and scientific-admission indices."""

import csv
import hashlib
import json
import os
import re
import stat
from collections import Counter
from pathlib import Path, PurePosixPath
from zipfile import BadZipFile, ZipFile

import fitz
from PIL import Image, UnidentifiedImageError


OUTPUT = Path(__file__).resolve().parent
WORKSPACE = OUTPUT.parents[2]
SCOPES = (
    "SHC-Research", "ANSYS_ENGINEERING_REPORT", "MATLAB_15_STAGE_PRESENTATION", "MATLAB_IMAGE_ATLAS",
    "MATLAB_ONLY_REPORT", "MATLAB_PRESENTATION_EDITORIAL", "MATLAB_PRESENTATION_MATLAB_IMAGES",
    "MATLAB_PRESENTATION_OPTIMIZED", "MATLAB_WORKFLOW_REPORT", "SELF_HEALING_RESEARCH_PAPER",
    "SEMINAR_TECHNICAL_REPORT", "SEMINAR_TECHNICAL_REPORT_10_PAGES", "build/project", "build/research",
    "build/seminar", "build/seminar_revised", "output/seminar", "output/seminar_revised",
)
SHELL = "SHC-Research/ACTUAL_CAPSULE_SHELL_FRACTURE"
V11 = "SHC-Research/multiphysics/WORKBENCH_MULTIPHYSICS_CAMPAIGN_v11"
V12 = "SHC-Research/multiphysics/WORKBENCH_MULTIPHYSICS_CAMPAIGN_v12"
V01_VALIDATION = f"{SHELL}/v01/20_validation"
LIT = "SHC-Research/research/literature/v20261109_master_01"
ADMISSION = f"{V01_VALIDATION}/SCIENTIFIC_ADMISSION_STATUS.json"
REGISTRY = f"{V01_VALIDATION}/UPDATED_240_CASE_REGISTRY.csv"
NATIVE_SLIT = f"{SHELL}/v02/NATIVE_SEALED_SLIT_DECISION.json"
ARCHIVE_RECEIPT = f"{V12}/L2_A01_STORAGE_ARCHIVE.json"
ARCHIVE_FILE_MANIFEST = f"{V12}/L2_A01_STORAGE_REPLICA.json"
IMAGE_PROVENANCE_TABLES = (
    "ANSYS_ENGINEERING_REPORT/CAPTURE_COVERAGE.csv", "ANSYS_ENGINEERING_REPORT/IMAGE_MANIFEST.csv",
    "ANSYS_ENGINEERING_REPORT/IMAGE_PAGES.csv", "MATLAB_IMAGE_ATLAS/MATLAB_IMAGE_LOCATIONS.csv",
    "SELF_HEALING_RESEARCH_PAPER/FIGURE_PROVENANCE.csv", "SEMINAR_TECHNICAL_REPORT_10_PAGES/Figure_Source_Manifest.json",
)
EXCLUDED_DIRS = {
    ".git", ".codex", ".prefect", "__pycache__", ".pytest_cache", ".mypy_cache", ".ruff_cache",
    ".axiomcode", "node_modules", "npm-cache", "runtime-cache", "tool_review", "private", "credentials",
    "secrets", "tokens",
}
SENSITIVE_FILE = re.compile(r"(^[.]env(?:[.]|$)|^id_(?:rsa|dsa|ecdsa|ed25519)(?:[.]|$)|"
                            r"(?:^|[-_.])(?:credentials?|secrets?|tokens?|auth|passwords?)(?:[-_.]|$)|"
                            r"[.](?:key|pfx|p12|pem)$)", re.I)
IMAGE_SUFFIXES = {".png", ".jpg", ".jpeg", ".webp", ".tif", ".tiff", ".gif", ".svg", ".bmp", ".ico",
                  ".eps", ".emf", ".wmf", ".avif", ".heic", ".fig"}
FORMATS = {
    "standalone image or visual source": IMAGE_SUFFIXES,
    "video or animation": {".mp4", ".mov", ".avi", ".webm", ".mkv"},
    "native solver or geometry": {".rst", ".rth", ".wbpz", ".wbpj", ".wbjn", ".mechdb", ".mechdat", ".cdb",
                                  ".scdoc", ".step", ".stp", ".iges", ".igs", ".brep", ".stl", ".msh", ".h5",
                                  ".cas", ".dat", ".inp", ".db", ".mco", ".bdf", ".rdb", ".emat", ".full"},
    "data or parameter metadata": {".csv", ".tsv", ".json", ".jsonl", ".parquet", ".xlsx", ".xls", ".mat",
                                   ".npz", ".npy", ".sqlite", ".geojson", ".ris", ".bib"},
    "report, presentation or literature": {".md", ".pdf", ".docx", ".doc", ".pptx", ".ppt", ".rtf", ".tex"},
    "code or configuration": {".py", ".m", ".ps1", ".jl", ".r", ".ipynb", ".bat", ".sh", ".js", ".ts",
                              ".mjs", ".toml", ".yaml", ".yml", ".xml", ".html", ".css", ".qmd"},
    "execution output or text": {".log", ".txt", ".err", ".out"},
    "archive": {".zip", ".gz", ".7z", ".tar", ".rar", ".tgz"},
}
STAGES = (
    ("Analytical models", "Verification applies within the stated mathematical and elastic scope.",
     (f"{SHELL}/v01/13_matlab_comparison/GEOMETRY_A_ELASTIC_COMPARISON.md", f"{LIT}/MASTER14_ACCEPTANCE_REPORT.md")),
    ("Historical and fixed-crack response", "Historical structural solutions and the bounded fixed-crack sensitivity are retained.",
     (f"{SHELL}/v01/04_original_baseline/V11_BASELINE_REPRODUCTION.json", f"{V11}/G01_COHESIVE_NATIVE_READBACK.json")),
    ("Provenance", "The archived original-path receipt and latest case registry document preservation.",
     (ARCHIVE_RECEIPT, ARCHIVE_FILE_MANIFEST, REGISTRY)),
    ("Homogeneous global fracture reference", "The admitted numerical reference applies to the homogeneous limit.",
     (f"{V11}/DETERMINISTIC_GATE_READBACK.json", "SELF_HEALING_RESEARCH_PAPER/FIGURE_PROVENANCE.csv")),
    ("Stationary fracture integrals", "Weighted-window evidence applies to the admitted stationary evaluation.",
     (f"{V11}/MODE_I_NUMERICAL_ADMISSION.json", f"{V11}/DETERMINISTIC_GATE_READBACK.json")),
    ("Contact and limited Mode I", "Original full-patch contact criteria failed. Separate 10 nm stationary Mode I admission remains in scope.",
     (ADMISSION, f"{V11}/MODE_I_NUMERICAL_ADMISSION.json")),
    ("Matrix cohesive screen", "Saved 50 nm fixed-crack response was replayed. Physical matrix propagation remains unqualified.",
     (f"{SHELL}/v01/04_original_baseline/V11_BASELINE_REPRODUCTION.json", f"{V11}/G01_COHESIVE_NATIVE_READBACK.json")),
    ("PMMA shell initiation and fracture", "The independent bulk PMMA coupon qualifies the numerical law for that fixture. Target shell damage remains unqualified.",
     (ADMISSION, f"{SHELL}/v01/19_reports/FRACTURE_RESULT_ACCEPTANCE_REPORT.md", f"{SHELL}/v02/03_material_calibration/PMMA_CAPSULE_RUPTURE_COMPARATOR.md")),
    ("Connected opening and cavity coupling", "Three unsolved meshes support topology checks. The later native sealed fixture solved 40 states after the winding correction and failed volume increment and stored mass acceptance.",
     (ADMISSION, f"{SHELL}/v01/07_mesh/INNER_CAVITY_SEAM_VERIFICATION.json", NATIVE_SLIT)),
    ("Fluent flow qualification", "The accepted A03 checkpoint remains 15 ns. The rejected wall fixture and production admission are separate outcomes.",
     (ADMISSION, f"{V11}/FLUENT_WALL_FORCE_DECISION.md")),
    ("Prescribed-geometry transport", "Existing prescribed-geometry CFD evidence retains its benchmark scope.",
     (ADMISSION, "SELF_HEALING_RESEARCH_PAPER/FIGURE_PROVENANCE.csv")),
    ("Curing", "Target DCPD catalyst grade and kinetics remain open.",
     (ADMISSION, f"{V12}/TARGET_CALIBRATION_AND_CURE_SCREEN.md", f"{LIT}/D07_KINETIC_REPRODUCTION.json")),
    ("Mechanical recovery", "Measured healed-material response remains open.",
     (ADMISSION, f"{LIT}/MASTER14_ACCEPTANCE_REPORT.md")),
    ("Validation and sensitivity", "Sensitivity evidence remains distinct from matched target experiments.",
     (ADMISSION, f"{LIT}/MASTER14_ACCEPTANCE_REPORT.md", "SELF_HEALING_RESEARCH_PAPER/RESULTS_VERIFICATION_TABLE.xlsx")),
)


def relative(path):
    return path.relative_to(WORKSPACE).as_posix()


def file_class(name):
    suffix = Path(name).suffix.lower()
    return next((label for label, suffixes in FORMATS.items() if suffix in suffixes), "other artifact")


def exclusion(name, is_directory):
    lower = name.lower()
    if is_directory and (lower in EXCLUDED_DIRS or lower.startswith((".venv", "venv", "__macosx"))):
        return "private metadata or generated tooling directory"
    if not is_directory and SENSITIVE_FILE.search(lower):
        if lower.endswith((".template.json", ".example.json", ".example")):
            return ""
        return "potential credential or identity material"
    return ""


def write_csv(name, fields, rows):
    with (OUTPUT / name).open("w", newline="", encoding="utf-8-sig") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def load_json(path):
    return json.loads((WORKSPACE / path).read_text(encoding="utf-8-sig"))


def sha256(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def visit(scope, files, folders, exemptions):
    start = WORKSPACE / scope
    if not start.is_dir():
        exemptions.append((scope, "missing scope"))
        return
    pending = [start]
    while pending:
        directory = pending.pop()
        directory_name = relative(directory)
        folders.add(directory_name)
        try:
            with os.scandir(directory) as scanned:
                entries = sorted(scanned, key=lambda row: row.name.casefold(), reverse=True)
        except OSError:
            exemptions.append((directory_name, "unreadable directory"))
            continue
        for entry in entries:
            path = Path(entry.path)
            name = relative(path)
            try:
                metadata = entry.stat(follow_symlinks=False)
                attributes = getattr(metadata, "st_file_attributes", 0)
                is_folder = stat.S_ISDIR(metadata.st_mode)
                if path == OUTPUT.parent:
                    exemptions.append((name, "current manuscript output"))
                elif entry.is_symlink() or attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT:
                    exemptions.append((name, "filesystem link; archive receipts indexed separately"))
                elif reason := exclusion(entry.name, is_folder):
                    exemptions.append((directory_name, reason))
                elif is_folder:
                    pending.append(path)
                elif stat.S_ISREG(metadata.st_mode):
                    files.append((scope, name, file_class(entry.name), metadata.st_size, "live metadata", ""))
            except OSError:
                exemptions.append((directory_name, "unreadable entry"))


def add_relocated_archive(files, folders):
    receipt = load_json(ARCHIVE_RECEIPT)
    archived = load_json(ARCHIVE_FILE_MANIFEST)
    original = Path(receipt["original"])
    destination = Path(receipt["backup"])
    assert original == Path(archived["original"]) and destination == Path(archived["destination"])
    assert receipt["status"] == "RELOCATED_WITH_ORIGINAL_PATH_VERIFIED"
    assert len(archived["files"]) == receipt["file_count"] == archived["file_count"]
    assert sum(item["bytes"] for item in archived["files"]) == receipt["logical_bytes"]
    folders.add(relative(original))
    for item in archived["files"]:
        name = item["name"]
        assert Path(name).name == name and PurePosixPath(name).name == name
        assert (destination / name).stat().st_size == item["bytes"]
        assert (original / name).stat().st_size == item["bytes"]
        files.append(("SHC-Research", relative(original / name), file_class(name), item["bytes"],
                      "verified archive receipt, size replay", item["sha256"]))
    return {"original_path": relative(original), "receipt": ARCHIVE_RECEIPT,
            "file_hash_manifest": ARCHIVE_FILE_MANIFEST, "file_count": archived["file_count"],
            "logical_bytes": receipt["logical_bytes"], "scope": "Declared archived path only. Hashes inherited from verified replica."}


def image_size(path):
    try:
        with Image.open(path) as image:
            return image.width, image.height
    except (UnidentifiedImageError, OSError, Image.DecompressionBombError):
        return "", ""


def visual_rows(files):
    errors = []
    embedded = []
    standalone = []
    for _, name, category, size, state, _ in files:
        suffix = Path(name).suffix.lower()
        path = WORKSPACE / name
        if category == "standalone image or visual source":
            width, height = image_size(path) if suffix not in {".svg", ".fig", ".eps", ".wmf", ".emf"} else ("", "")
            standalone.append(dict(path=name, format=suffix, bytes=size, width_px=width, height_px=height,
                                   provenance="See project figure and capture ledgers. Image alone establishes file presence."))
        elif state == "live metadata" and suffix == ".pdf":
            try:
                with fitz.open(path) as document:
                    if document.needs_pass:
                        errors.append(dict(container=name, reason="encrypted PDF"))
                        continue
                    for page_index in range(document.page_count):
                        for xref, _, width, height, *_ in document.get_page_images(page_index, full=True):
                            embedded.append(dict(container=name, locator=f"page {page_index + 1}, object {xref}",
                                                 kind="PDF raster object reference", width_px=width, height_px=height))
            except (RuntimeError, OSError, ValueError) as error:
                errors.append(dict(container=name, reason=type(error).__name__))
        elif state == "live metadata" and suffix in {".docx", ".pptx", ".xlsx", ".zip"}:
            try:
                with ZipFile(path) as archive:
                    for member in archive.infolist():
                        member_name = member.filename.replace("\\", "/")
                        location = PurePosixPath(member_name)
                        if location.is_absolute() or ".." in location.parts or member.is_dir():
                            continue
                        if any(exclusion(part, True) for part in location.parts[:-1]):
                            continue
                        if location.suffix.lower() not in IMAGE_SUFFIXES:
                            continue
                        if suffix != ".zip" and not member_name.startswith(("word/media/", "ppt/media/", "xl/media/")):
                            continue
                        embedded.append(dict(container=name, locator=member_name, kind="archived image member",
                                             width_px="", height_px=""))
            except (BadZipFile, OSError, RuntimeError) as error:
                errors.append(dict(container=name, reason=type(error).__name__))
    return standalone, embedded, errors


def build():
    files, exemptions = [], []
    folders = set()
    for scope in SCOPES:
        visit(scope, files, folders, exemptions)
    archive_summary = add_relocated_archive(files, folders)
    files.sort(key=lambda row: row[1].casefold())
    file_fields = ["scope", "path", "file_class", "bytes", "inventory_basis", "pinned_sha256"]
    write_csv("FILE_INVENTORY.csv", file_fields, (dict(zip(file_fields, row)) for row in files))
    folder_totals = Counter()
    folder_bytes = Counter()
    for _, name, _, size, _, _ in files:
        for parent in PurePosixPath(name).parents:
            key = parent.as_posix()
            folder_totals[key] += 1
            folder_bytes[key] += size
    write_csv("FOLDER_INVENTORY.csv", ["folder", "recursive_file_count", "recursive_logical_bytes"],
              (dict(folder=name, recursive_file_count=folder_totals[name], recursive_logical_bytes=folder_bytes[name])
               for name in sorted(folders, key=str.casefold)))
    write_csv("SCOPE_EXEMPTIONS.csv", ["location_or_parent", "reason", "entries"],
              (dict(location_or_parent=parent, reason=reason, entries=count)
               for (parent, reason), count in sorted(Counter(exemptions).items())))

    images, embedded, container_errors = visual_rows(files)
    write_csv("STANDALONE_IMAGE_INDEX.csv", ["path", "format", "bytes", "width_px", "height_px", "provenance"], images)
    write_csv("EMBEDDED_IMAGE_INDEX.csv", ["container", "locator", "kind", "width_px", "height_px"], embedded)
    write_csv("IMAGE_CONTAINER_NOTES.csv", ["container", "reason"], container_errors)

    admission = load_json(ADMISSION)
    slit = load_json(NATIVE_SLIT)
    with (WORKSPACE / REGISTRY).open(encoding="utf-8-sig", newline="") as stream:
        records = list(csv.DictReader(stream))
    key = next(name for name in records[0] if name.lower() == "case_id")
    assert len({record[key] for record in records}) == len(records) == admission["candidate_count"] == 240
    assert sha256(WORKSPACE / REGISTRY) == admission["registry_sha256"]
    assert admission["achieved_level"] == 1 and admission["original_contact_gate"]["outcome"] == "REJECTED"
    assert admission["A03_checkpoint_s"] == 15e-9 and slit["status"] == "FAILED_FIXED_TOPOLOGY"
    file_set = {row[1] for row in files}
    anchors = {ADMISSION, REGISTRY, NATIVE_SLIT, ARCHIVE_RECEIPT, ARCHIVE_FILE_MANIFEST, *IMAGE_PROVENANCE_TABLES}
    stages = []
    for number, (label, detail, sources) in enumerate(STAGES, start=1):
        assert all(source in file_set for source in sources), sources
        anchors.update(sources)
        stages.append(dict(stage=number, scope=label, authoritative_status=admission["all_stage_statuses"][str(number)],
                           interpretation=detail, source_paths=" | ".join(sources)))
    write_csv("SCIENTIFIC_ADMISSION_CROSSWALK.csv", list(stages[0]), stages)
    assert anchors <= file_set, sorted(anchors - file_set)
    write_csv("EVIDENCE_ANCHOR_HASHES.csv", ["path", "bytes", "sha256"],
              (dict(path=source, bytes=(WORKSPACE / source).stat().st_size, sha256=sha256(WORKSPACE / source))
               for source in sorted(anchors)))

    classes = Counter(row[2] for row in files)
    embedded_by_kind = Counter(row["kind"] for row in embedded)
    summary = {
        "inventory_scopes": list(SCOPES), "total_files": len(files), "total_folders": len(folders),
        "inventory_logical_bytes": sum(row[3] for row in files), "file_class_counts": dict(classes),
        "standalone_visual_files": len(images), "embedded_visual_references": len(embedded),
        "embedded_visual_kinds": dict(embedded_by_kind), "visual_container_notes": len(container_errors),
        "scientific_anchor_sha256_count": len(anchors), "registry_verified_cases": len(records),
        "shell_fracture_level": admission["achieved_level"], "original_contact_decision": admission["original_contact_gate"]["outcome"],
        "stationary_mode_I_10nm": admission["stationary_Mode_I_10nm"], "sealed_slit_decision": slit["status"],
        "A03_accepted_checkpoint_s": admission["A03_checkpoint_s"], "archive_relocation": archive_summary,
        "ignored_entries_by_reason": dict(Counter(reason for _, reason in exemptions)),
        "top_level_scopes_outside_selection": sorted(entry.name for entry in WORKSPACE.iterdir()
                                                          if entry.is_dir() and entry.name not in {scope.split("/")[0] for scope in SCOPES}),
        "existing_visual_provenance_catalogs": list(IMAGE_PROVENANCE_TABLES),
    }
    (OUTPUT / "EVIDENCE_INVENTORY_SUMMARY.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    build()
