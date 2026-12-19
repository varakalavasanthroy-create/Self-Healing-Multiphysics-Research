# Verified project evidence for eight-slide seminar

Latest inspected seminar report: `SEMINAR_TECHNICAL_REPORT/Self_Healing_Composite_Seminar_Report_Copyedited.pdf`, modified 24 November 2026 23:54 local; first page:

- Title: Analytical and Simulation Analysis of Microcapsule-Based Self-Healing Polymer Composites
- Student: Varakala Vasanth Roy
- Registration: 25MEM4R27
- Programme: M.Tech Machine Design
- Supervisor: Dr. Satish Ben
- Department of Mechanical Engineering
- National Institute of Technology Warangal

Nominal inputs verified in report §3.1 and supplied MATLAB 15-stage presentation slide 4: D=40.28 µm, h=2.38 µm, b=20.14 µm, a=17.76 µm, E_shell=3.12 GPa (analogue input, not formulation-specific calibration). Matrix E=3.40 GPa; shell ν=.37, matrix ν=.35, liquid K=1.50 GPa.

## Recovery notation

Latest seminar report §3.6 explicitly says to report `K_I,healed/K_I,virgin` for a matched Mode I test, with unhealed baseline. It does not name a critical subscript C in that expression. Use η_K = K_I,healed / K_I,virgin, labelled matched Mode I fracture recovery, if matching the latest report. Do not equate the engineering framework's energy ratios G_c,healed/G_c,virgin with a toughness ratio.

## Ready-to-use original MATLAB visuals

All 15 images extracted losslessly from `MATLAB_PRESENTATION_MATLAB_IMAGES/MATLAB_Self_Healing_15_Stage_Original_Figures.pptx` into this directory.

| Asset | Interpretation | Citation |
|---|---|---|
| image-1-1.png | 1177×985 original capsule cutaway; shell orange, core blue; source atlas p.203 | MATLAB Engineering Report §1; ti.pdf p.203; original `MATLAB_PRESENTATION_OPTIMIZED/figures_original/01_geometry_capsule_cutaway.png` |
| original_figure_slide_04.png | 1080×641 original cross-section of crack approaching PMMA capsule | MATLAB Engineering Report §4; ti.pdf p.2; original `SHC-Research/imports/analytical-9e20085dd0f6/06_computational_workflow/visualizations/2d_figures/01_geometry.png`, isolated original panel |
| image-15-1.png | 2430×795 two shell-principal-stress fields with independent scales | MATLAB Engineering Report §15.1, Fig.6; ti.pdf p.137; `MATLAB_ONLY_REPORT/figures/shell_loading_angles.png` |
| matlab_near_tip_shell_stress.png | 1215×795 crop isolating entire left near-tip panel, retaining axes, MPa scale and peak marker | Same source, near-tip panel only; crop (0,0,1215,795) |

The original image1-1 cutaway identifies only shell and core; it does not itself depict crack/rupture/release. Prefer White Fig.1 for slide1 mechanism requirements if available. Original paper figures may retain source fonts; these project figures also retain authentic archived source fonts.

Peak verified in MATLAB Engineering Report pp17–18 (§15–15.1): near-tip sampled σ1,max=16.8008718 MPa at 0° and inner surface r/b=.8818272; rounded saved 16.8009 MPa. Remote 5.5828891 MPa at 90° under a different load superposition. These are analytical MATLAB calculations. Sample size and assumptions do not establish measured rupture. Caption should state 'MATLAB near-tip analytical case; inner shell surface'.

## Completion status and limitations

MATLAB Engineering Report supports completed analytical shell stress, conditional Weibull rupture, population sampling, sensitivity, finite design grid, synthetic cure/inference and software/analytical verification. It records 92 required checks passed with two optional optimizer tests excluded. Do not call these experimental validation or independently identified material data.

Latest seminar report §3.7 frames matched FEA/transport benchmarks and target-material physical validation as proposed. However the wider local ANSYS report documents native ANSYS/Fluent benchmark trials, so avoid claiming no ANSYS/Fluent simulations exist:

- `ANSYS_ENGINEERING_REPORT/ANSYS_STRUCTURAL_AND_FLOW_ENGINEERING_REPORT.pdf`, main pp9–11: native pure mode fracture references and stationary capsule structural screen exist. G01 V11 records zero damage energy and no unrestricted crack advance or capsule rupture evidence.
- Fluent A07 30 µs endpoint exists, but controlled three-grid campaign aborted; medium/fine not executed. Independent spatial convergence and full matched transport qualification remain open. Static meniscus fixture was rejected for transfer.
- Physical shell/interface failure, material release, viscosity/wetting and mechanical recovery require target measurements.

Suggested compact wording: 'Completed: MATLAB mechanics, conditional rupture, sampling/design screening; synthetic cure/inference. Next: matched FEA and transport verification; material validation.' If needed: 'ANSYS/Fluent benchmark trials exist; matched validation remains open.'

## Missing requested files

No `IMG_0143(1).jpeg` found in recursive searches of project workspace, current Codex attachments and Downloads. No exact FINAL or Blader seminar report found. The latest Copyedited report above supplied verified identity. Source style must be reconstructed from user's written arrangement; disclose photograph absence in quality check.
