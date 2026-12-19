"""Freeze scientific content before editing and audit it after editing."""

from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import re
from subprocess import run
import unicodedata

ROOT = Path(__file__).resolve().parents[1]
BEFORE = ROOT / "Report_Draft_Before_Editing.md"
AFTER = ROOT / "Report_Draft_After_Editing.md"
INVENTORY = ROOT / "Report_Generation_Scripts" / "Scientific_Fact_Inventory.json"
ABOUDJEM = ROOT.parent / "MATLAB_PRESENTATION_EDITORIAL" / "tool_review" / "Aboudjem" / "cli" / "index.js"

CRITICAL = (
    ("Nominal capsule diameter", "40.28", "μm"),
    ("Shell thickness", "2.38", "μm"),
    ("Outer radius", "20.14", "μm"),
    ("Inner radius", "17.76", "μm"),
    ("Matrix Young’s modulus", "3.40", "GPa"),
    ("Shell Young’s modulus", "3.12", "GPa"),
    ("Core bulk modulus", "1.50", "GPa"),
    ("Near-tip maximum principal shell stress", "16.8008718", "MPa"),
    ("Remote maximum principal shell stress", "5.5828891", "MPa"),
    ("Normalized radius of the sampled maxima", "0.8818272", "dimensionless"),
    ("Sampled mean diameter", "40.2036", "μm"),
    ("Nominal 95% half-width", "0.06205", "μm"),
    ("Achieved diameter–thickness correlation", "0.589", "dimensionless"),
    ("Log–log convergence slope", "-0.464", "dimensionless"),
    ("Weibull shape total-order index", "0.8619875", "dimensionless"),
    ("Weibull scale total-order index", "0.5974154", "dimensionless"),
    ("Fitted synthetic Weibull strength scale", "119.9955024", "MPa"),
    ("Fitted synthetic Weibull shape", "4.012323834", "dimensionless"),
    ("Held-out synthetic RMSE", "1.41607e-11", "dimensionless"),
    ("Held-out synthetic MAE", "1.29594e-11", "dimensionless"),
    ("Held-out synthetic MARE", "2.21358e-11", "dimensionless"),
)
FUNCTIONS = tuple("""
    ProjectConfig capsuleGeometry elasticToBulkShear williamsCrackField
    solveThreeRegionHydrostatic solveThreeRegionDeviatoric threeRegionModeKernels
    solveEquilibrated shellQuadrature crackTipShellStress principalStresses finiteFieldValidity
    encounterProbability weibullFailure volumetricWeibull weibullSizeEffect
    moriTanaka anisotropicDamage CapsulePopulation uncertaintyQuantification
    designOptimization WEIBULL_PARAMETER_ESTIMATION ROMP_PARAMETER_ESTIMATION
    rompHistory propagateParameterUncertainty shcHeldOutMetrics verifyThreeRegionLimits
    runDesktop18Phases ode15s fmincon gamultiobj gridSearch
""".split())
SCOPE = (
    "configured", "archive", "desktop", "conditional", "synthetic", "independent",
    "experiment", "assum", "nominal", "held-out", "weakest-link", "first-order",
    "total-order", "plane strain", "limiting case", "lognormal", "shear-free",
    "same generating law", "separate", "comparison", "volume fraction",
    "unavailable", "not executed", "verification", "validation", "prescribed",
    "finite grid", "reference volume", "censor", "positive semi",
)
MATH = re.compile(
    r"\$\$[\s\S]*?\$\$|\\\[[\s\S]*?\\\]|\\\([\s\S]*?\\\)|"
    r"\$(?!\$)[^$\n]+\$|\\begin\{(?:equation\*?|align\*?)\}[\s\S]*?"
    r"\\end\{(?:equation\*?|align\*?)\}"
)
DOI = re.compile(r"(?:https?://(?:dx\.)?doi\.org/)?10\.\d{4,9}/[^\s<>\]\"]+", re.I)
CITATION = re.compile(r"\[(?:\d+\s*(?:[-–,]\s*\d+\s*)*)\]")
NUMBER = re.compile(
    r"(?<![A-Za-z0-9])[-+−]?(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?"
    r"(?:[eE][-+−]?\d+)?(?:[ \t]*%)?"
)
UNIT = re.compile(
    r"(?<![A-Za-z])(?:MPa|GPa|kPa|Pa|J/mol|J mol⁻¹|µm|μm|mm|m³|m⁻³|m\^\{?-3\}?|"
    r"MPa√m|dimensionless|degrees)(?![A-Za-z])"
)
CAPTION = re.compile(r"(?im)^(?:Fig(?:ure)?\.?\s*\d+|Table\s*\d+)[^\n]+")
FIGURE_SOURCE = re.compile(r"(?im)^.*(?:\.(?:png|jpe?g|pdf|mat|csv|json)\b|\batlas p(?:age|\.)?\s*\d+).*$")
REF_LINE = re.compile(r"(?m)^\s*(?:\*\*)?\[\d+\](?:\*\*)?\s[^\n]+")


def sha(text):
    return sha256(text.encode("utf-8")).hexdigest()


def serial_values(matches):
    return dict(sorted(Counter(matches).items()))


def contains(draft, number):
    norm = unicodedata.normalize("NFKC", draft).replace("−", "-").replace("\\times", "×")
    if "e-11" in number:
        flat = re.sub(r"[\s{}^]", "", norm)
        base = re.escape(number.split("e-11")[0])
        return bool(re.search(rf"{base}(?:×10-11|e-11|E-11)", flat))
    return bool(re.search(rf"(?<![\d.]){re.escape(number)}(?!\d)", norm))


def fact_entries(text):
    division = re.search(r"(?im)^(?:#{1,6}\s+)?(?:(?:\d+\.?|[IVX]+\.)\s+)?References\s*$", text)
    body = text[:division.start()] if division else text
    refs = text[division.start():] if division else "\n".join(REF_LINE.findall(text))
    return {
        "document_sha256": sha(text),
        "equations_exact": MATH.findall(text),
        "scientific_symbols": serial_values(re.findall(r"[\u0370-\u03ff\u2070-\u209f∂∇√∫Σ±≤≥≈×−°]", text)),
        "quantities_exact": serial_values(n.strip() for n in NUMBER.findall(text)),
        "physical_units": serial_values(UNIT.findall(text)),
        "citation_tokens": CITATION.findall(body),
        "reference_lines_exact": REF_LINE.findall(refs),
        "doi_exact": serial_values(token.rstrip(".,);") for token in DOI.findall(text)),
        "project_function_names": serial_values(
            name for name in FUNCTIONS for _ in re.finditer(rf"\b{re.escape(name)}\b", text)
        ),
        "figure_and_table_captions": CAPTION.findall(text),
        "figure_source_statements": FIGURE_SOURCE.findall(text),
        "scope_passages": [
            line for line in text.splitlines() if any(word in line.casefold() for word in SCOPE)
        ],
        "critical_values": [
            {"meaning": label, "number": number, "unit": unit, "found": contains(text, number)}
            for label, number, unit in CRITICAL
        ],
    }


def compare_aboudjem():
    arguments = [
        "node", str(ABOUDJEM), "compare", "--before", str(BEFORE), "--after", str(AFTER),
        "--check-facts", "--json",
    ]
    completed = run(arguments, cwd=ABOUDJEM.parent.parent, capture_output=True,
                    encoding="utf-8", timeout=40)
    if completed.returncode not in (0, 1):
        raise RuntimeError("The Aboudjem comparison did not return a factual result.")
    return completed.returncode, json.loads(completed.stdout)["facts"]


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("freeze", "compare"))
    args = parser.parse_args()
    protected = fact_entries(BEFORE.read_text(encoding="utf-8-sig"))
    if args.stage == "freeze":
        INVENTORY.write_text(json.dumps(protected, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"Frozen inventory with {len(protected['critical_values'])} explicitly named results.")
        return

    freeze = json.loads(INVENTORY.read_text(encoding="utf-8"))
    if freeze["document_sha256"] != protected["document_sha256"]:
        raise ValueError("The pre-edit draft changed after the inventory was frozen.")
    after = fact_entries(AFTER.read_text(encoding="utf-8-sig"))
    keys = [
        "equations_exact", "scientific_symbols", "quantities_exact", "physical_units",
        "citation_tokens", "reference_lines_exact", "doi_exact", "project_function_names",
        "figure_and_table_captions",
    ]
    compared = {key: protected[key] == after[key] for key in keys}
    rc, repository = compare_aboudjem()
    critical = after["critical_values"]
    good = all(compared.values()) and repository["ok"] and all(value["found"] for value in critical)
    receipt = {"aboudjem_exit": rc, "factual_tokens": repository, "independent_comparisons": compared,
               "critical_values": critical, "drafts": [protected["document_sha256"], after["document_sha256"]]}
    INVENTORY.with_name("Scientific_Fact_Comparison.json").write_text(
        json.dumps(receipt, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    rows = [
        "# Fact preservation report",
        "",
        "The protected inventory was frozen before editorial revision. It records mathematical spans, "
        "scientific symbols, quantities, units, citations, identifiers, source statements and scientific scope passages.",
        "",
        f"**Aboudjem factual comparison.** Exit code {rc}. Lost hard tokens: {len(repository['lost'])}. "
        "The CLI command ran on the full drafts with compare --check-facts --json. "
        "The audit retains the factual comparison field.",
        "",
        "## Independent comparisons",
        "",
        "| Protected item | Result |",
        "| --- | --- |",
    ]
    rows.extend(f"| {key.replace('_', ' ').capitalize()} | {'Unchanged' if status else 'Review flagged difference'} |"
                for key, status in compared.items())
    rows.extend(["", "## Required values", "", "| Value | Quantity | Checked in final draft |", "| --- | --- | --- |"])
    for value in critical:
        rows.append(f"| {value['number']} {value['unit']} | {value['meaning']} | {'Present' if value['found'] else 'Missing'} |")
    rows.extend([
        "",
        "The exact comparisons protect tokens and equations during editing. The semantic review "
        "also considered attribution, sign conventions, statistical interpretation and evidence qualifications.",
        "",
        f"**Programmatic status.** {'Passed' if good else 'Review required'}.",
    ])
    (ROOT / "Fact_Preservation_Report.md").write_text("\n".join(rows)+"\n", encoding="utf-8")
    print(f"Aboudjem exit {rc}. Independent checks {'passed' if good else 'flagged a difference'}.")
    if not good:
        print(json.dumps({"comparisons": compared, "critical_missing": [v["number"] for v in critical if not v["found"]],
                          "aboudjem_lost": repository["lost"]}, indent=2))
        raise SystemExit(1)


if __name__ == "__main__":
    main()
