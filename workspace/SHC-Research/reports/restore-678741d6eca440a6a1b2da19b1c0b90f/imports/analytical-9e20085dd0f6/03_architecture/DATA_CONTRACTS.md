# DATA CONTRACTS — Stage 3

## Principle
One evidence-tier and ID system, not three. MATLAB's own `phase0/parameterEvidenceTable.m` already implements a tier system (A-F) and a citation-ID system (`EV-xx`, `DG-xx`) that Stage 2 found to be authoritative and largely correct. Stage 1 independently built a `Doc_ID` system (D01-D39). **Decision: unify under a single cross-reference, not a third ID scheme.** Every data contract below carries both IDs where applicable (`Doc_ID` for the source PDF, `EV_ID`/`DG_ID` for the MATLAB-side citation, if one exists).

## Record types

### EquationRecord
```
Equation_ID          string   (e.g. EQ-D27-01, matches 01_literature/full_corpus/FULL_CORPUS_SCIENTIFIC_EVIDENCE.xlsx)
Doc_ID                string   (D01-D39, or "NONE" for a standard textbook result e.g. Williams field)
EV_ID                 string   (MATLAB citation ID if one exists, else "NONE")
MATLAB_File            string
MATLAB_Function         string
Original_Extraction     string   (AMBIGUOUS_EXTRACTION where the symbolic form wasn't captured -- never guessed)
Normalized_Form         string
Variables                object   (name -> {unit, description})
Evidence_Strength       enum(A..F)   (per parameterEvidenceTable.m's own tier definitions)
Disposition             enum(KEEP, CORRECT, REPLACE, REMOVE, CONDITIONAL, UNSUPPORTED)   (per Stage 2's vocabulary)
Last_Audited_Stage      integer
```

### ParameterRecord
```
Parameter_ID       string
Symbol              string
MATLAB_Property     string   (e.g. "shellE", matching ProjectConfig.m property names exactly)
Value                double or NaN   (NaN by construction for tier F, per existing MATLAB convention)
Unit                 string   (SI internally; no silent conversion, per project rule)
Evidence_Tier       enum(A,B,C,D,E,F)
Doc_ID               string
EV_ID                string
Uncertainty          string
Status               enum(ACTIVE, SENSITIVITY)   (matches parameterEvidenceTable.m's own "status" column)
```

### MaterialRecord / GeometryRecord
Thin wrappers around groups of ParameterRecords (e.g. "PMMA shell" = {shellE, shellNu, shellSigma0, shellWeibullM, shellThickness}). Not a new database — a named view over ParameterRecord, matching `getMaterialProperties.m`'s existing `material.tier`/`material.source` fields.

### SimulationInput / SimulationOutput
```
Run_ID              string (UUID)
Timestamp            ISO-8601
MATLAB_Phase         integer (0-10)
Config_Snapshot       object   (serialized ProjectConfig, or diff from default)
Git_Commit            string   (MATLAB project's commit hash at run time)
Inputs                object
Outputs               object
Solver                string
Tolerances            object
Status               enum(COMPLETED, FAILED, PARTIAL)
```

### ValidationRecord
```
Claim                string
Component            string  (MATLAB module or physical mechanism)
Evidence_Level       enum(VERIFICATION, CALIBRATION, VALIDATION)   -- per the project's own non-negotiable
                                                                        distinction (Rule 5 from the original
                                                                        master prompt): never conflate these.
Comparison_Method    enum(ANALYTICAL_BENCHMARK, FEA, CFD, SIMULINK, EXPERIMENTAL, LITERATURE)
Result               string
Metric               string
Tolerance            double
Status               enum(VERIFIED, PARTIALLY_VERIFIED, UNVERIFIED, VALIDATED, NOT_VALIDATED, BLOCKED)
```

### UncertaintyResult / OptimizationResult
```
Run_ID                string
Method                 enum(MONTE_CARLO, LHS, SOBOL, MORRIS, GRID, BAYESIAN_OPT, NSGA2, FMINCON)
Input_Distributions     object   (each parameter tagged with its Evidence_Tier -- a tier-F/sensitivity-only
                                    input MUST be labeled as such in every output, never silently treated
                                    as a calibrated distribution)
Sample_Size             integer
Seed                    integer
Convergence_Evidence     string
Result                 object
Interpretation_Limits    string
```

## Common fields (every record, where applicable)
`ID, timestamp, source, version, units, provenance, status, checksum` — as required by this project's own governance rules. `checksum` = SHA-256 for any file-backed record (already the practice for source PDFs in `01_literature/full_corpus/MASTER_PDF_INVENTORY.csv`).

## Provenance rule
No record may claim `Evidence_Tier = A` (direct experimental measurement) unless it traces to a `Doc_ID` with a Tier-1 (deep-read) extraction in `01_literature/full_corpus/RESEARCH_PAPER_REGISTER.csv`, or to MATLAB's own `EV_ID` citation independently cross-checked in `02_scientific_audit/STAGE2_LITERATURE_DATABASE_CROSSCHECK.csv`. This prevents a Tier-2 (keyword-scanned) paper's value from silently being promoted to a higher confidence than its actual read-depth supports.
