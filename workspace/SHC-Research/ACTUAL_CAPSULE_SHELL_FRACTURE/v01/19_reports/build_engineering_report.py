"""Build the editable campaign report and evidence-linked Markdown supplements."""

import json
from pathlib import Path

from docx import Document
from docx.enum.style import WD_STYLE_TYPE
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor


REPORTS = Path(__file__).resolve().parent
CAMPAIGN = REPORTS.parent
BASELINE = "04_original_baseline/V11_BASELINE_REPRODUCTION.json"
SOURCE_AUDIT = "01_source_audit/SOURCE_REVIEW.json"
MCP = "01_source_audit/ENGINEERING_MCP_CAPABILITIES.json"
COUPON = "05_cohesive_verification/PMMA_MODE_I_COUPON"
NATIVE_COUPON = f"{COUPON}/INTER204_NATIVE_LAW_VERIFICATION.json"
COUPON_SCOPE = "05_cohesive_verification/PMMA_COUPON_SCOPE.md"
GEOMETRY = "06_geometry/G01_THROUGH_SHELL_GEOMETRY.json"
CAVITY = "06_geometry/CAVITY_AND_THROUGH_SHELL_TOPOLOGY.md"
SLIT = "10_shell_fracture/MANUFACTURED_ACCESSIBLE_SLIT_EOS.json"
SLIT_SCOPE = "10_shell_fracture/MANUFACTURED_ACCESSIBLE_SLIT_EOS.md"
MATLAB = "13_matlab_comparison/GEOMETRY_A_COMPARISON_METRICS.json"
MATLAB_EXEC = "13_matlab_comparison/GEOMETRY_A_MATLAB_MCP_EXECUTION.json"
MATLAB_SCOPE = "13_matlab_comparison/GEOMETRY_A_ELASTIC_COMPARISON.md"


def evidence(path, required=True):
    source = CAMPAIGN / path
    if required or source.is_file():
        return json.loads(source.read_text(encoding="utf-8-sig"))
    return None


def percentage(fraction, sig_digits=5):
    return f"{100 * fraction:.{sig_digits}g}%"


def capsule_meshes():
    paths = [f"07_mesh/{level}/MESH_VERIFICATION.json" for level in ("coarse", "medium", "fine")]
    return [(path, evidence(path)) for path in paths]


def coupon_result():
    result = evidence(NATIVE_COUPON, required=False)
    if result:
        return result["status"], result
    return "QUALIFYING_READBACK_UNAVAILABLE", None


def style_document(doc):
    sec = doc.sections[0]
    sec.page_height = Inches(11)
    sec.page_width = Inches(8.5)
    sec.top_margin = Inches(.77)
    sec.bottom_margin = Inches(.68)
    sec.left_margin = Inches(.84)
    sec.right_margin = Inches(.84)
    normal = doc.styles["Normal"]
    normal.font.name = "Calibri"
    normal.font.size = Pt(11)
    normal.font.color.rgb = RGBColor.from_string("282828")
    normal.paragraph_format.space_after = Pt(8)
    normal.paragraph_format.line_spacing = 1.14
    for name, size in [("Title", 27), ("Heading 1", 19), ("Heading 2", 13)]:
        style = doc.styles[name]
        style.font.name = "Calibri"
        style.font.size = Pt(size)
        style.font.bold = True
        style.font.color.rgb = RGBColor(0, 0, 0)
        borders = style.element.find(".//" + qn("w:pBdr"))
        if borders is not None:
            borders.getparent().remove(borders)
    title = doc.styles["Title"].paragraph_format
    title.space_before = Pt(0)
    title.space_after = Pt(13)
    doc.styles["Heading 1"].paragraph_format.space_before = Pt(0)
    small = doc.styles.add_style("Evidence", WD_STYLE_TYPE.PARAGRAPH)
    small.base_style = normal
    small.font.size = Pt(9)
    small.font.color.rgb = RGBColor.from_string("454545")
    small.paragraph_format.space_after = Pt(6)
    small.paragraph_format.keep_with_next = False
    header = sec.header.paragraphs[0]
    header.style = "Evidence"
    header.add_run("SELF HEALING COMPOSITE RESEARCH  /  FRACTURE CAMPAIGN V01").bold = True
    footer = sec.footer.paragraphs[0]
    footer.style = "Evidence"
    footer.alignment = 2
    footer.add_run("Engineering verification  /  ")
    field = OxmlElement("w:fldSimple")
    field.set(qn("w:instr"), "PAGE")
    footer._p.append(field)


def paragraph(doc, text):
    doc.add_paragraph(text)


def table(doc, headers, rows, widths):
    grid = doc.add_table(rows=1, cols=len(headers))
    grid.autofit = False
    for col, width in zip(grid.columns, widths):
        col.width = Inches(width)
    options = grid._tbl.tblPr
    borders = OxmlElement("w:tblBorders")
    for side in ("top", "left", "bottom", "right", "insideH", "insideV"):
        edge = OxmlElement(f"w:{side}")
        edge.set(qn("w:val"), "single")
        edge.set(qn("w:sz"), "5")
        edge.set(qn("w:color"), "D9D9D9")
        borders.append(edge)
    options.append(borders)
    margin = OxmlElement("w:tblCellMar")
    for side in ("top", "start", "bottom", "end"):
        edge = OxmlElement(f"w:{side}")
        edge.set(qn("w:w"), "105" if side in ("top", "bottom") else "135")
        edge.set(qn("w:type"), "dxa")
        margin.append(edge)
    options.append(margin)
    header_repeat = OxmlElement("w:tblHeader")
    grid.rows[0]._tr.get_or_add_trPr().append(header_repeat)
    for idx, row in enumerate([headers, *rows]):
        target = grid.rows[0] if idx == 0 else grid.add_row()
        target._tr.get_or_add_trPr().append(OxmlElement("w:cantSplit"))
        for cell, value, width in zip(target.cells, row, widths):
            cell.width = Inches(width)
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            p = cell.paragraphs[0]
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.08
            run = p.add_run(str(value))
            run.font.size = Pt(10)
            if idx == 0:
                run.bold = True
                run.font.color.rgb = RGBColor(0, 0, 0)
                shading = OxmlElement("w:shd")
                shading.set(qn("w:fill"), "E8ECF0")
                cell._tc.get_or_add_tcPr().append(shading)
    doc.add_paragraph().paragraph_format.space_after = Pt(1)


def source(doc, value):
    doc.add_paragraph(value, "Evidence")


def slit_summary():
    fixture = evidence(SLIT)
    assert fixture["status"] == "MANUFACTURED_BLIND_SLIT_VOLUME_AND_PRESSURE_WORK_VERIFIED"
    fine = next(row for row in fixture["results"] if row["mesh"] == "fine")
    relative_error = percentage(fine["relative_slit_volume_error_vs_analytic_circular_boundary"], 3)
    volume, exponent = f"{fine['accessible_slit_volume_m3']:.5e}".split("e")
    assert not fine["reaches_outer_PMMA_epoxy_edge"]
    power = str(int(exponent)).translate(str.maketrans("-0123456789", "⁻⁰¹²³⁴⁵⁶⁷⁸⁹"))
    return (f"A manufactured blind slit on the same meshes tested accessible volume and pressure work. "
            f"The fine mesh recovered {volume} × 10{power} m³, within {relative_error} of the analytical "
            f"circular-arc calculation. The assumed sealed liquid–gas model gave a pressure drop of "
            f"{-fine['pressure_increment_Pa']:.3f} Pa. The fixture verifies the volume and work accounting "
            "for a prescribed aperture. Native cavity–fracture coupling remains unverified.")


def image(doc, path, caption, width):
    doc.add_picture(str(CAMPAIGN / path), width=Inches(width))
    doc.paragraphs[-1].alignment = 1
    source(doc, caption)


def docx(passed, base, geometry, levels, matlab, coupon):
    doc = Document()
    style_document(doc)
    doc.core_properties.title = "PMMA microcapsule shell fracture verification"
    doc.core_properties.subject = "G01 epoxy composite numerical results and fracture admission"
    doc.core_properties.keywords = "G01, PMMA, INTER204, HSFLD242, Workbench"
    doc.add_paragraph("PMMA microcapsule shell fracture verification", "Title")
    paragraph(doc, "G01 epoxy composite under Mode I loading  ·  Campaign v01  ·  28 November 2026")
    doc.add_heading("Scientific admission", level=2)
    paragraph(doc, "Level 1 is verified for the elastic structural response. The new partition defines a candidate path through the 1.8 µm PMMA wall of the 180 µm G01 capsule. The original bonded capsule remains intact. Level 2 shell initiation, Level 3 progressive shell fracture, Level 4 a connected breach and Level 5 native transfer into Fluent remain unverified.")
    paragraph(doc, "Original Gate 6A is rejected. The stationary 10 nm opening-only methodology retains its limited Mode I numerical admission. The 50 nm V11 benchmark checks a fixed-crack calculation with an epoxy-only cohesive strip.")
    doc.add_heading("Replayed V11 native result", level=2)
    paragraph(doc, f"The saved Workbench result contains {base['native_states']} states, {base['native_epoxy_cohesive_elements']} epoxy cohesive elements and {base['HSFLD242']:,} hydrostatic cavity elements. Displacements and reactions were re-extracted from the binary result. The replay used existing native evidence.")
    t = base["terminal"]
    table(doc, ("Quantity", "50 nm support separation"), [
        ("Upper and lower reactions", f"+{t['top_reaction_N']:.9f} N and {t['bottom_reaction_N']:.9f} N"),
        ("Original crack opening", f"{1e9 * t['indexed_projected_crack_opening_m']:.3f} nm"),
        ("Peak epoxy strip normal traction", f"{t['matrix_cohesive_peak_normal_traction_Pa'] / 1e6:.4f} MPa"),
        ("Recorded cohesive damage energy", f"{t['maximum_raw_cohesive_damage_energy']:g}"),
        ("Conditional absolute cavity pressure", f"{t['cavity_absolute_pressure_Pa_conditional'] / 1e3:.3f} kPa"),
    ], (3.73, 3.09))
    source(doc, f"Native result hashes and extraction scope  /  {BASELINE}")
    source(doc, f"Engineering MCP capabilities and source inventory  /  {MCP}  /  {SOURCE_AUDIT}")

    doc.add_page_break()
    doc.add_heading("PMMA cohesive law verification", level=1)
    paragraph(doc, "The pure Mode I INTER204 coupon uses two quadratic PMMA tetrahedra and an imposed uniform displacement jump. ANSYS 2026 R1 Mechanical solved the fixture through a Workbench journal. The loading history samples the rising branch, peak, softening, unloading and reloading, complete separation and the zero-traction tail.")
    paragraph(doc, "The conditional inputs come from a single bulk PMMA dataset. Using the reported E = 2.45 GPa, ν = 0.400 and Kᵢc = 1.62 MPa√m gives a plane-strain fracture work of 899.794 J/m². The bulk tensile strength of 53.5 MPa serves as the trial peak traction. The resulting bilinear separation is 33.637 µm, about 18.7 times the G01 wall thickness.")
    if coupon:
        table(doc, ("Native verification", "Result"), [
            ("Condition and saved states", f"{'Passed' if passed else 'Rejected'}  /  {coupon['native_saved_sets']}"),
            ("Peak normal traction", f"{coupon['peak_native_traction_Pa'] / 1e6:.6g} MPa"),
            ("Maximum normal force error / peak", percentage(coupon["max_relative_normal_reaction_error_over_peak"])),
            ("Maximum net force residual / peak", percentage(coupon["max_relative_residual_force_error_over_peak"])),
            ("Work of separation", f"{coupon['observed_fracture_work_J_m2']:.6f} J/m²"),
            ("Relative work discrepancy", percentage(coupon["relative_total_energy_error"])),
        ], (3.74, 3.08))
        source(doc, f"Native checks, result hashes and reaction-inferred damage  /  {NATIVE_COUPON}")
    else:
        paragraph(doc, "The coupon formulation and analytical work were reproduced offline. The evidence inventory contains no independently accepted native coupon result at this report revision.")
    doc.add_heading("Material evidence required for G01", level=2)
    paragraph(doc, "The bulk sample is a fixture reference. Target thin-shell strength and fracture work, epoxy fracture resistance, and the curved bond’s normal and shear traction–separation parameters remain uncalibrated. The quoted planar epoxy–PMMA bond energy alone leaves the peak tractions and mixed-mode competition undetermined.")
    source(doc, "Talebi et al.  /  doi.org/10.3390/polym15112454")
    source(doc, "Aranda et al.  /  doi.org/10.1016/j.engfracmech.2021.108076")
    source(doc, f"Input values, limits and source scope  /  {COUPON_SCOPE}")

    doc.add_page_break()
    doc.add_heading("Through shell geometry and mesh", level=1)
    dims = geometry["OCC"]
    paragraph(doc, f"The partition extends the original crack plane through a 30 µm window. The candidate epoxy surface covers {dims['epoxy_plane_area_um2']:.4f} µm². The candidate PMMA surface covers {dims['PMMA_plane_area_um2']:.4f} µm² and meets the inner radius at 88.2 µm. The outer curved epoxy–PMMA bond is a distinct surface. The maximum relative body-volume change from CAD fragmentation was {dims['max_relative_volume_change']:.3g}.")
    table(doc, ("Mesh", "TET10 solids", "PMMA solids", "Cavity edge incidence"), [
        (mesh["level"].capitalize(), f"{mesh['solid_tetra10_count']:,}", f"{mesh['PMMA_tetra10_count']:,}", mesh["closed_cavity_edge_incidence"])
        for _, mesh in levels
    ], (1.36, 1.58, 1.62, 2.26))
    paragraph(doc, "The three meshes establish candidate topology and resolution of the intact capsule. Through-thickness response convergence requires independent native solves with the same active fracture path and load-step protocol. The project target for changes in rupture displacement and breach area is approximately 5% once those quantities are available.")
    doc.add_heading("Cavity closure during loading", level=2)
    paragraph(doc, "HSFLD242 requires a closed surface. The candidate through-wall fracture plane meets that surface at the inner arc. Once the duplicated quadratic edges separate, the original spherical boundary omits the newly accessible slit walls and its pressure work. A cohesive interface can begin opening during its elastic branch. The closure check therefore runs at every accepted substep, independently of complete damage and exterior hydraulic connectivity.")
    paragraph(doc, slit_summary())
    paragraph(doc, "First establish a signed aperture with quadratic edge and face bounds. If the inner seam opens beyond numerical uncertainty, continue only with a verified closed control surface that includes the wetted slit and a cavity law appropriate to the pressure range. A subsequent production Fluent transfer requires a connected positive-aperture path to the matrix crack and a verified fluid volume.")
    source(doc, f"Closure criterion and manufactured slit  /  {CAVITY}  /  {SLIT_SCOPE}")
    source(doc, f"CAD geometry and three mesh records  /  {GEOMETRY}  /  07_mesh")

    doc.add_page_break()
    doc.add_heading("Matched MATLAB and ANSYS elasticity", level=1)
    paragraph(doc, "Geometry A has a 40.28 µm outer diameter and a 2.38 µm PMMA wall. MATLAB MCP ran the existing three-region model against the saved axisymmetric ANSYS calculation under a matched virtual Mode I incident tensor. The reference samples the field at the capsule center and assumes uniform incident stress.")
    table(doc, ("Relative difference", "Current calculation"), [
        ("Displacement L2 at 1,241 nodes", percentage(matlab["node_displacement_relative_L2"])),
        ("Stress tensor RMS at 384 PMMA elements", percentage(matlab["element_stress_relative_RMS"])),
        ("Cavity gauge pressure", percentage(matlab["cavity_pressure_relative_difference"])),
    ], (4.49, 2.33))
    picture = "13_matlab_comparison/GEOMETRY_A_MATLAB_ANGULAR_STRESSES.png"
    if (CAMPAIGN / picture).is_file():
        image(doc, picture, "MATLAB principal and component stresses at the two shell surfaces under the two documented elastic loads.", 5.05)
    paragraph(doc, f"The predicted virtual Mode I gauge pressure is {matlab['MATLAB_cavity_gauge_pressure_Pa'] / 1e6:.6f} MPa. The comparison tests ideal linear hydrostatic elasticity. Physical liquid tension and cavitation require the initial absolute pressure and liquid formulation.")
    source(doc, f"Source cases, reference limits and model assumptions  /  {MATLAB_SCOPE}")
    native_figure = f"{COUPON}/INTER204_NATIVE_TRACTION_SEPARATION.png"
    if coupon and (CAMPAIGN / native_figure).is_file():
        doc.add_page_break()
        doc.add_heading("Native traction separation history", level=1)
        paragraph(doc, f"All {sum(coupon['checks'].values())} of {len(coupon['checks'])} frozen numeric checks passed for the {coupon['native_saved_sets']} saved states." if passed else "The native trace records the outcome of the coupon verification.")
        image(doc, native_figure, "Reaction-based normal traction compared with the prescribed bilinear and unloading law. Numerical time follows the displacement schedule.", 6.45)
        paragraph(doc, "The tiny prescribed initial opening reaches the peak load before softening. During unloading, the reaction follows the reduced secant stiffness and the curve reaches zero force at complete separation. The evidence qualifies the pure Mode I constitutive fixture. Target shell initiation and through-wall propagation require a G01 solve with independently supported material and cavity models.")
        source(doc, f"Native load history  /  {COUPON}/INTER204_NATIVE_TRACTION_SEPARATION.csv")
    doc.save(REPORTS / "ACTUAL_MICROCAPSULE_SHELL_FRACTURE_REPORT.docx")


def link(path):
    return f"[{Path(path).stem}](../{path})"


def write(file_name, body):
    (REPORTS / file_name).write_text(body.strip() + "\n", encoding="utf-8")


def markdown(base, levels, matlab, native_status, coupon):
    native = (
        f"The native coupon produced {coupon['native_saved_sets']} states and returned ` {native_status} `. "
        f"Reaction-inferred damage and fracture work were evaluated from the full loading history. "
        f"The normalized maximum reaction error was {percentage(coupon['max_relative_normal_reaction_error_over_peak'])}. "
        f"The work of separation was {coupon['observed_fracture_work_J_m2']:.6f} J/m². {link(NATIVE_COUPON)}"
        if coupon else
        f"The coupon preflight inputs and offline analytical work are available. Qualifying native readback is unavailable. {link(COUPON_SCOPE)}"
    )
    mesh_rows = "\n".join(
        f"| {mesh['level'].capitalize()} | {mesh['solid_tetra10_count']:,} | {mesh['PMMA_tetra10_count']:,} | "
        f"{mesh['named_group_triangle_counts']['shell_cohesive_tri6']:,} | {mesh['prospective_shell_TRI6_area_um2']:.6f} | {link(path)} |"
        for path, mesh in levels
    )
    t = base["terminal"]
    write("FRACTURE_MODEL_VERIFICATION.md", f"""
# Fracture model verification

## G01 native baseline

Read-only extraction verified {base['native_states']} saved states with {base['native_epoxy_cohesive_elements']} matrix cohesive elements and {base['HSFLD242']:,} hydrostatic cavity elements. At 50 nm applied separation, the paired reactions were ±{t['top_reaction_N']:.9f} N. Existing-crack opening was {1e9 * t['indexed_projected_crack_opening_m']:.3f} nm and epoxy-strip normal traction peaked at {t['matrix_cohesive_peak_normal_traction_Pa'] / 1e6:.4f} MPa. The native epoxy damage energy recorded zero. Conditional absolute cavity pressure was {t['cavity_absolute_pressure_Pa_conditional'] / 1e3:.3f} kPa. {link(BASELINE)}

## Cohesive constitutive law

For a pure Mode I bilinear law with peak traction $T_0$ and complete separation $δ_f$, the area gives $G_c = T_0 δ_f / 2$. The independent coupon uses $G_c = K_{{Ic}}^2(1 − ν^2)/E$ as a plane-strain comparator. These constants produce a characteristic cohesive scale $E' G_c / T_0^2$ of about 0.917 mm. The bulk PMMA tensile peak in the coupon is a surrogate and the thin shell requires its own calibration. {link(COUPON_SCOPE)}

{native}

INTER204 permits a predefined separation surface with history variables and fracture work for the chosen law. A native G01 build must register the epoxy, PMMA and interface displacement traces and preserve the crack front and cavity boundary. SMART would require verified material-domain and remeshing compatibility. The present evidence supports a predefined-path formulation, subject to cavity coupling and material validation. [ANSYS INTER204 element reference](https://ansyshelp.ansys.com/public/Views/Secured/corp/v261/en/ans_elem/Hlp_E_INTER204.html) [ANSYS cohesive laws](https://ansyshelp.ansys.com/public/Views/Secured/corp/v261/en/ans_mat/cozonemats.html)

## Mesh verification

Each mesh preserves the initial crack duplication and the co-noded PMMA path. Cavity edge incidence is two per edge. These checks apply to the intact starting surface. {link(GEOMETRY)} {link(CAVITY)}

| Mesh | TET10 solids | PMMA solids | Candidate PMMA TRI6 facets | TRI6 area (µm²) | Evidence |
| --- | ---: | ---: | ---: | ---: | --- |
{mesh_rows}

{slit_summary()} {link(SLIT_SCOPE)} {link(SLIT)}

Native force equilibrium, energy balance, artificial stabilization, damage irreversibility, load-step sensitivity, stiffness sensitivity, boundary influence and response convergence must be evaluated in the activated G01 fracture model. The project target of approximately 5% successive change in rupture displacement and breach area applies once a reproducible breach is observed.

## Independent elastic comparison

MATLAB MCP ran the matched Geometry A three-region model. Relative error was {percentage(matlab['node_displacement_relative_L2'])} for displacement, {percentage(matlab['element_stress_relative_RMS'])} for stress and {percentage(matlab['cavity_pressure_relative_difference'])} for gauge pressure against the historical ANSYS result. Geometry A has 40.28 µm diameter and a 2.38 µm wall. Its ideal near-tip loading differs from the explicit G01 crack geometry and loading. {link(MATLAB_EXEC)} {link(MATLAB_SCOPE)}
""")
    write("FRACTURE_RESULT_ACCEPTANCE_REPORT.md", f"""
# Fracture result acceptance

**Achieved level 1.** The G01 replay and separate matched elastic fixture support the verified structural scope. Original Gate 6A remains rejected. The previously admitted stationary Mode I methodology applies to the 10 nm opening-only case. {link(BASELINE)} {link(MATLAB_SCOPE)}

| Level | Decision | Basis |
| --- | --- | --- |
| 0 Geometry and mesh | Achieved | Three intact candidate meshes and registered through-wall PMMA surface |
| 1 Elastic structural response | Achieved within stated scope | Saved G01 Workbench result and matched Geometry A analytical benchmark |
| 2 Shell damage initiation | Blocked | Target thin-shell cohesive properties and applicable loaded-cavity representation |
| 3 Progressive shell fracture | Blocked | Active G01 shell damage history with path and convergence evidence |
| 4 Connected through-thickness breach | Blocked | Continuous positive aperture with bounded error and traceable physical connectivity |
| 5 Fluent transfer | Blocked | Verified closed fluid domain and accepted transfer and native transport evidence |

## Failure-mechanism interpretation

| Mechanism | Decisive simulated evidence | Present position |
| --- | --- | --- |
| Crack arrest at current load | Known flaw, resolved crack-driving force and calibrated fracture resistance | V11 has no epoxy-strip damage at 50 nm within its fixed numerical configuration |
| Matrix crack growth | Progressive native epoxy damage localized to a verified crack and converged fracture work | V11 supports a fixed matrix path check |
| Epoxy–PMMA debonding | Normal and mixed-mode interface failure and distinct separated displacement traces | Bond geometry identified and target interface law uncalibrated |
| PMMA shell rupture | Native shell initiation, progressive thickness damage and phase-appropriate pressure coupling | Conditional coupon addresses the numerical law only |
| Connected opening | Contiguous separation through the PMMA wall and matrix ligament, positive aperture and fluid-domain verification | Initial geometry remains intact |

{native}

For Level 2, establish thin-shell properties and a verified cavity representation for all accepted deformation states. For Levels 3 and 4, verify refinement and load-step sensitivity, distinguish damage from aperture, and preserve unloaded and loaded contact checks and force and energy evidence. A single predefined separation surface cannot by itself resolve competition between alternative crack paths. {link(CAVITY)}
""")
    write("FLUENT_GEOMETRY_TRANSFER_REPORT.md", f"""
# Fluent geometry transfer assessment

**Production rupture-driven transfer is blocked at level 1.** The G01 mesh contains a candidate surface through the PMMA thickness. Its initial state forms a closed, watertight cavity. The archived Fluent prescribed-opening cases provide independent transport evidence. The source audit indexes these saved cases. {link(GEOMETRY)} {link(SOURCE_AUDIT)}

When the candidate inner arc is split, a sealed cavity model requires closure along the complete deformed quadratic seam. Any resolved interior opening changes the wetted surface and volume even if the exterior shell still arrests the crack. Pressure work on the slit walls must be included in an independently verified closed-cavity representation before a breach. When a connected positive-aperture path reaches the matrix crack, the simulation requires an open mass balance. {link(CAVITY)} [ANSYS HSFLD242 element reference](https://ansyshelp.ansys.com/public/Views/Secured/corp/v261/en/ans_elem/Hlp_E_HSFLD242.html)

An eligible native result will identify the connected face set, load state, opening bounds, minimum aperture, total positive area, fluid volume, closure away from the breach, orientation, material interface correspondence and units. A transferred Fluent mesh then requires geometric and discrete balance checks with the same topology. The current campaign has no admitted production model or native release history.
""")
    write("FAILED_CASES_AND_LIMITATIONS.md", f"""
# Failed cases and limitations

| Evidence or gate | Disposition |
| --- | --- |
| Original Gate 6A full-patch uniform contact | Rejected under the frozen 5% criteria |
| V11 unloaded geometric gap | Strict sign certification remains unresolved within the arithmetic guard |
| V11 50 nm fixed-crack result | Numerical replay. The epoxy strip carries conditional traction and has zero recorded damage energy |
| Through-shell candidate | Intact partition and three offline meshes. Geometry cannot establish damage or aperture |
| Shell and epoxy–PMMA laws | Thin-shell and curved-interface target calibration absent |
| Coupled cavity after inner-seam opening | Original sealed surface scope ends when separation exceeds signed-aperture uncertainty |
| Historical A03 | Prescribed-opening continuation retains its existing independent admission and checkpoint limits |
| Experimental validation | No independent observations of shell rupture, connected filling, cure or recovered mechanical properties were supplied |

{native}

The numerical interpretation of the older RST was checked using direct displacement readback with DPF and pinned support-node identities. The replay retains original V11 reaction, crack opening, damage and cavity evidence. {link(BASELINE)}

The verified archive moved one timed-out inactive solver attempt to D: while preserving its original logical path. SHA-256 matched all 24 files. The resource log preserves its unknown outcome. The archival operation produced no new physical result. [Archive receipt](../../../multiphysics/WORKBENCH_MULTIPHYSICS_CAMPAIGN_v12/L2_A01_STORAGE_ARCHIVE.json)
""")


if __name__ == "__main__":
    base = evidence(BASELINE)
    assert base["status"] == "PASS_ARCHIVED_NATIVE_REPLAY"
    geometry = evidence(GEOMETRY)
    assert geometry["initially_intact"] and not geometry["material_separation_executed"]
    levels = capsule_meshes()
    assert all(item["status"] == "OFFLINE_QUALIFIED_TOPOLOGY" for _, item in levels)
    matlab = evidence(MATLAB)
    status, native = coupon_result()
    passed = status == "PASS_NATIVE_ELEMENT_CONSTITUTIVE_FIXTURE"
    docx(passed, base, geometry, levels, matlab, native)
    markdown(base, levels, matlab, status, native)

