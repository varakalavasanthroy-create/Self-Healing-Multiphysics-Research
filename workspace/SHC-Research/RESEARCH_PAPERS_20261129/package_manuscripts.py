"""Verify the rendered papers and assemble a portable review package."""

import csv
import hashlib
import json
import re
import shutil
from pathlib import Path
from urllib.parse import unquote
from zipfile import ZIP_DEFLATED, ZipFile

from docx import Document
from pypdf import PdfReader


HERE = Path(__file__).resolve().parent
WORKSPACE = HERE.parent.parent
SUPPLEMENT = HERE / "supplement"
PACKAGE = HERE / "SELF_HEALING_RESEARCH_MANUSCRIPTS.zip"
PAPERS = {"mechanics": ("14.3693", "899.794", "0.591853"),
          "transport": ("2.06438", "1.75543", "0.184"),
          "workflow": ("240", "236", "12.7342", "0.59185")}


def digest(path):
    with path.open("rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest()


def inside(path):
    resolved = path.resolve()
    resolved.relative_to(WORKSPACE)
    return resolved


def main():
    summary = json.loads((SUPPLEMENT / "EVIDENCE_INVENTORY_SUMMARY.json").read_text(encoding="utf-8"))
    assert summary["registry_verified_cases"] == 240 and summary["shell_fracture_level"] == 1
    assert summary["original_contact_decision"] == "REJECTED"
    assert summary["sealed_slit_decision"] == "FAILED_FIXED_TOPOLOGY"
    named_files = {"README.md": HERE / "README.md"}
    source_rewrites = {}
    records = []
    for name, markers in PAPERS.items():
        filename = f"{name}_manuscript"
        rendered = HERE / f"qa/final_{name}/{filename}.pdf"
        docx = HERE / f"{filename}.docx"
        markdown = HERE / f"{filename}.md"
        reader = PdfReader(rendered)
        pages = [page.extract_text() for page in reader.pages]
        assert all(page.strip() for page in pages)
        assert all(marker in " ".join(pages) for marker in markers), name
        document = Document(docx)
        assert not document.core_properties.author
        provenance = json.loads((SUPPLEMENT / f"{name}_figure_provenance.json").read_text(encoding="utf-8"))
        assert digest(markdown) == provenance["markdown_sha256"]
        assert len(document.inline_shapes) == len(provenance["figures"])
        assert len(document.tables) >= 2
        figures = []
        local = markdown.read_text(encoding="utf-8")
        for figure in provenance["figures"]:
            path = inside(HERE / unquote(figure["source"]))
            assert digest(path) == figure["sha256"]
            asset = f"manuscript_figures/{name}_{figure['figure']:02d}_{path.name}"
            named_files[asset] = path
            local = local.replace(f"]({figure['source']})", f"]({asset})")
            figures.append({"archive_path": asset, "source_path": figure["source"], "sha256": figure["sha256"]})
        source_rewrites[markdown.name] = local
        pdf = HERE / f"{filename}.pdf"
        if pdf.exists() and digest(pdf) != digest(rendered):
            raise FileExistsError(f"Final PDF already exists with different bytes: {pdf.name}")
        if not pdf.exists():
            shutil.copyfile(rendered, pdf)
        named_files.update({docx.name: docx, pdf.name: pdf})
        records.append({"paper": name, "pages": len(reader.pages), "tables": len(document.tables),
                        "figures": figures, "word_sha256": digest(docx), "pdf_sha256": digest(pdf)})

    with (SUPPLEMENT / "EVIDENCE_ANCHOR_HASHES.csv").open(encoding="utf-8-sig", newline="") as handle:
        for row in csv.DictReader(handle):
            path = inside(WORKSPACE / row["path"])
            assert path.stat().st_size == int(row["bytes"]) and digest(path) == row["sha256"]
            if "STORAGE_" not in path.name:
                named_files[f"verification_sources/{row['path']}"] = path
    for relative in (
        "SHC-Research/ACTUAL_CAPSULE_SHELL_FRACTURE/v02/retry_inward/NATIVE_CAVITY_PRESSURE_WORK_COMPARISON.csv",
        "SHC-Research/ACTUAL_CAPSULE_SHELL_FRACTURE/v01/05_cohesive_verification/PMMA_MODE_I_COUPON/INTER204_NATIVE_TRACTION_SEPARATION.csv",
        "SHC-Research/ACTUAL_CAPSULE_SHELL_FRACTURE/v01/13_matlab_comparison/MATLAB_ANSYS_MATCHED_COMPARISON.csv",
    ):
        named_files[f"verification_sources/{relative}"] = inside(WORKSPACE / relative)

    reference_dir = HERE / "paper_orchestra_reference"
    reference = {"repository": "https://github.com/google-research/paper-orchestra",
                 "commit": "d9bae997e793a015ed38bb1605be9eb58c00284f",
                 "upstream_python_executed": "utils/common_utils.py:load_md_file",
                 "upstream_cloud_cli_invoked": False,
                 "file_hashes": {path.name: digest(path) for path in reference_dir.iterdir() if path.is_file()}}
    result = {"manuscripts": records, "papers": len(records), "total_pages": sum(row["pages"] for row in records),
              "total_manuscript_figures": sum(len(row["figures"]) for row in records),
              "registry_identities_verified": 240, "paper_orchestra": reference}
    receipt = SUPPLEMENT / "MANUSCRIPT_VERIFICATION.json"
    receipt.write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    for directory in (SUPPLEMENT, reference_dir):
        for path in directory.iterdir():
            if path.is_file() and path.suffix.lower() in {".json", ".csv", ".md", ".py", ""}:
                named_files[path.relative_to(HERE).as_posix()] = path
    for script in HERE.glob("*.py"):
        named_files[script.name] = script

    with ZipFile(PACKAGE, "x", compression=ZIP_DEFLATED, compresslevel=6) as archive:
        for name, path in sorted(named_files.items()):
            archive.write(path, name)
        for name, content in sorted(source_rewrites.items()):
            archive.writestr(name, content)
    with ZipFile(PACKAGE) as archive:
        assert archive.testzip() is None
        assert len(set(archive.namelist())) == len(named_files) + len(source_rewrites)
        for name, path in named_files.items():
            with archive.open(name) as stream:
                assert hashlib.file_digest(stream, "sha256").hexdigest() == digest(path)
    print(json.dumps({"papers": result["papers"], "pages": result["total_pages"],
                      "figures": result["total_manuscript_figures"],
                      "archive_entries": len(named_files) + len(source_rewrites), "sha256": digest(PACKAGE)}, indent=2))


if __name__ == "__main__":
    main()
