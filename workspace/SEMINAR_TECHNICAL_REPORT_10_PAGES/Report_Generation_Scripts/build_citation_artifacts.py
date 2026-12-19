"""Resolve the internal citation keys and emit the frozen, auditable reference files."""
from collections import Counter
import csv
from hashlib import sha256
import json
from pathlib import Path
import re


SCRIPTS = Path(__file__).resolve().parent
OUT = SCRIPTS.parent
WORKSPACE = OUT.parent
MANUSCRIPT = SCRIPTS / "manuscript_source.md"
DESKTOP = "SHC-Research/results/matlab18/09745c7a-d259-4b67-aef0-2622db4f6605"
ARCHIVE = "SHC-Research/imports/analytical-9e20085dd0f6"
MARKER = re.compile(r"\[@([a-z][a-z0-9]*)\]")
GROUP = re.compile(r"\[@[a-z][a-z0-9]*\](?:[ \t]+\[@[a-z][a-z0-9]*\])*")
PAGE = re.compile(r"<!-- page: (\d+) -->")


def project(key, title, ieee, locators, supports, limits, year=None):
    for locator in locators:
        assert (WORKSPACE / locator).exists(), locator
    locator_list = ", ".join(locators).replace("_", r"\_")
    bibyear = f"  year = {{{year}}},\n" if year else ""
    return {
        "key": key, "title": title, "ieee": ieee, "year": year,
        "supports": supports, "limits": limits, "locators": locators,
        "bibtex": (f"@misc{{{key},\n  title = {{{title}}},\n{bibyear}"
                   f"  howpublished = {{Internal project record}},\n  note = {{{locator_list}}}\n}}"),
    }


def project_sources():
    return [
        project("eng", "MATLAB Engineering Analysis of Self Healing Microcapsule Composites",
                "MATLAB Engineering Analysis of Self Healing Microcapsule Composites, internal engineering report, Nov. 2026.",
                ["MATLAB_ONLY_REPORT/MATLAB_ENGINEERING_REPORT.pdf"],
                "Governing equations, configured case, source audit, limitations and technical model stages.",
                "The report documents project calculations and verification. It supplies no independent physical validation.", 2026),
        project("archive", "Archived MATLAB Analytical Results",
                "SHC-Research, Archived MATLAB Analytical Results, snapshot analytical-9e20085dd0f6, internal project archive.",
                [ARCHIVE, f"{ARCHIVE}/08_uncertainty_sensitivity_reliability/p7_monteCarloConvergence.csv",
                 f"{ARCHIVE}/08_uncertainty_sensitivity_reliability/p10_sobol.csv",
                 f"{ARCHIVE}/08_uncertainty_sensitivity_reliability/p10_morris.csv",
                 f"{ARCHIVE}/09_optimization_engineering_design/paretoObjectives.csv"],
                "Archived population convergence, sensitivity and design studies, source implementations and figures.",
                "The archival study used its own versions, sample budgets and design eligibility rules."),
        project("desktop", "Accepted 18-Phase MATLAB Desktop Execution",
                "SHC-Research, Accepted 18-Phase MATLAB Desktop Execution, MATLAB R2026a Update 5, run 09745c7a-d259-4b67-aef0-2622db4f6605, internal output and verification record.",
                [DESKTOP, f"{DESKTOP}/phase18_report.json", f"{DESKTOP}/verification/desktop_verification.json",
                 f"{DESKTOP}/phase_04/phase_results.mat", f"{DESKTOP}/phase_11/phase_summary.json",
                 f"{DESKTOP}/phase_13/phase_summary.json", f"{DESKTOP}/phase_17/conditional_candidates.csv",
                 f"{DESKTOP}/phase_18/synthetic_heldout.csv"],
                "Accepted case configuration and saved elastic, synthetic fit, design screening, prediction and test results.",
                "The evidence supports numerical and software verification in the named execution. The synthetic fixtures do not supply calibrated material properties or measured recovery."),
        project("atlas", "MATLAB Results Image Atlas",
                "MATLAB Results Image Atlas, ti.pdf, Claude archive and local MATLAB workspace, internal figure atlas.",
                ["MATLAB_IMAGE_ATLAS/ti.pdf", "MATLAB_IMAGE_ATLAS/MATLAB_IMAGE_LOCATIONS.csv"],
                "Original archived source plots and pre-existing report plots from saved MATLAB results.",
                "A figure's evidence scope comes from the associated version and result records, not from its presence in the atlas."),
    ]


def read_metadata():
    return json.loads((SCRIPTS / "literature_verified.json").read_text(encoding="utf-8"))


def resolve(source, metadata):
    body, separator, references = source.partition("<!-- references -->")
    assert separator and not references.strip()
    assert body.count("<!-- page: 10 -->") == 1
    order = list(dict.fromkeys(MARKER.findall(body)))
    assert set(order) <= metadata.keys(), set(order) - metadata.keys()
    numbers = {key: index for index, key in enumerate(order, 1)}
    hits = Counter(MARKER.findall(body))
    pages = {key: [] for key in order}
    for number, content in zip(PAGE.findall(body), PAGE.split(body)[2::2], strict=True):
        for key in set(MARKER.findall(content)):
            pages[key].append(int(number))
    resolved = GROUP.sub(lambda hit: ", ".join(f"[{numbers[key]}]" for key in MARKER.findall(hit.group())), body)
    # Citation substitution can only affect the annotated citation markers.
    assert MARKER.search(resolved) is None
    assert re.findall(r"^\$\$.*$", resolved, flags=re.M) == re.findall(r"^\$\$.*$", body, flags=re.M)
    assert all(pages.values()), pages
    ref_lines = [f"[{numbers[key]}] {metadata[key]['ieee']}" for key in order]
    return resolved + "\n".join(ref_lines) + "\n", order, numbers, hits, pages


def write_audits(metadata, order, numbers, hits, pages):
    chosen = [metadata[key] for key in order]
    (OUT / "Research_References.bib").write_text("\n\n".join(row["bibtex"] for row in chosen)+"\n", encoding="utf-8")
    with (OUT / "Literature_Evidence_Matrix.csv").open("w", newline="", encoding="utf-8-sig") as file:
        columns = ("Reference", "Title", "Authors", "DOI", "Year", "Primary source", "Verified evidence", "Supported method or finding",
                   "Report pages", "Limitations")
        writer = csv.writer(file)
        writer.writerow(columns)
        for row in chosen:
            if not row.get("doi"):
                continue
            key = row["key"]
            writer.writerow((numbers[key], row["title"], ", ".join(row["authors"]), row["doi"], row["year"], row["url"],
                             row["verification"], row["supports"], ", ".join(map(str, pages[key])), row["limits"]))
    map_rows = [{"key": key, "number": numbers[key], "mention_count": hits[key], "pages": pages[key]} for key in order]
    (SCRIPTS / "citation_key_map.json").write_text(json.dumps(map_rows, indent=2)+"\n", encoding="utf-8")

    receipt_path = SCRIPTS / "publisher_metadata_receipt.json"
    receipt = {row["key"]: row for row in json.loads(receipt_path.read_text(encoding="utf-8"))["records"]} if receipt_path.exists() else {}
    peer_count = sum(1 for row in chosen if row.get("doi"))
    lines = [
        "# Citation verification report", "",
        f"The manuscript uses {peer_count} peer-reviewed journal articles and {len(chosen)-peer_count} internal project records. "
        "Reference numbers follow each source’s first appearance in the report body. All listed references occur in the text or captions. "
        "The same set appears in the BibTeX file.", "",
        "## Published evidence", "",
        "| Ref. | Research evidence used | DOI verification |", "|---:|---|---|",
    ]
    for row in chosen:
        if not row.get("doi"):
            continue
        key = row["key"]
        mark = receipt.get(key, {}).get("status")
        verdict = " Crossref fields matched." if mark == "matched" else ""
        lines.append(f"| {numbers[key]} | {row['supports']} | [{row['doi']}]({row['doi_url']}). {row['verification']}{verdict} |")
    lines.extend(["", "## Internal evidence", ""])
    for row in chosen:
        if row.get("doi"):
            continue
        key = row["key"]
        lines.extend([f"**[{numbers[key]}] {row['title']}.** {row['supports']} {row['limits']}", ""])
        for locator in row["locators"]:
            path = WORKSPACE / locator
            checksum = f" SHA-256 `{sha256(path.read_bytes()).hexdigest()}`." if path.is_file() else ""
            lines.append(f"- `{locator}`.{checksum}")
        lines.append("")
    lines.extend([
        "## Attribution checks", "",
        "- The engineering inputs, shell-stress peaks, archived sensitivity scores, design candidates, synthetic fitting values and software test results point to project records.",
        "- The literature establishes the physical mechanisms and theoretical methods. The published toughness and capsule-compression observations belong to the formulations tested by those authors.",
        "- Figure captions identify the project source. The workflow diagram is based on the project execution sequence. The scientific plots are original archived figures or pre-existing project report plots from saved arrays.",
        "- Published figures are excluded. The annotated literature matrix records the limitations of each paper’s use.", "",
    ])
    (OUT / "Citation_Verification_Report.md").write_text("\n".join(lines), encoding="utf-8")


def main():
    metadata = {row["key"]: row for row in (read_metadata() + project_sources())}
    source = MANUSCRIPT.read_text(encoding="utf-8")
    draft, order, numbers, hits, pages = resolve(source, metadata)
    (OUT / "Report_Draft_Before_Editing.md").write_text(draft, encoding="utf-8")
    write_audits(metadata, order, numbers, hits, pages)
    print(f"Resolved {sum(hits.values())} citations into {len(order)} references")


if __name__ == "__main__":
    main()
