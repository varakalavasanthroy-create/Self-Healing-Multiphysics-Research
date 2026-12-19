# Phase 1 - Materials

Generated 2026-11-06 13:38:16 UTC by the Self-Healing Microcapsule digital twin.

## Status

CONDITIONAL - Elastic records verified against the elastic identities to machine precision. 6 of 7 healing-agent fluid properties are NOT AVAILABLE and carry admissible intervals only, so every transport result downstream is a working point with a sensitivity band, not a prediction. DCPD at 298.15 K is ASSUMED_LIQUID.

## Elastic material records

| material | E | nu | K | G | rho | tier |
|---|---|---|---|---|---|---|
| epoxy | 3.4e+09 | 0.35 | 3.77778e+09 | 1.25926e+09 | 1150 | A |
| pmma | 3.12e+09 | 0.37 | 4e+09 | 1.13869e+09 | 1180 | B |
| core | NOT AVAILABLE | NOT AVAILABLE | 1.5e+09 | 0 | 980 | D |

## Healing-agent fluid property status

| system | property | value | unit | recordStatus | tier | lower | upper | usable | note |
|---|---|---|---|---|---|---|---|---|---|
| DCPD | viscosity | NOT AVAILABLE | Pa*s | UNKNOWN | F | 0.003 | 0.015 | false | DG-14 Touazi 2018/2020 measure BINARY MIXTURES, not pure DCPD; paywalled |
| DCPD | surfaceTension | NOT AVAILABLE | N/m | UNKNOWN | F | 0.03 | 0.035 | false | DG-12 NO PRIMARY SOURCE; secondary compilation states estimated 30-35 mN/m, uncited |
| DCPD | contactAngle | NOT AVAILABLE | deg | UNKNOWN | F | 10 | 30 | false | DG-13 NO PRIMARY SOURCE; secondary states expected below 30 deg, uncited |
| DCPD | meltingPoint | NOT AVAILABLE | K | UNKNOWN | F | NOT AVAILABLE | NOT AVAILABLE | false | DG-09 grade/isomer-dependent phase behavior; no universal cutoff. Supply composition and phase evidence at operating temperature |
| DCPD | density | 1071 | kg/m^3 | LITERATURE | D | 970 | 1080 | true | The widely cited 1.0710 g/cm3 is a SOLID-PHASE stoichiometric constant from a table footnote, not a liquid measurement |
| TETA | viscosity | NOT AVAILABLE | Pa*s | UNKNOWN | F | 0.0139 | 0.0267 | false | VENDOR ONLY and CONFLICTING: 13.9 versus 26.7 mPa*s at 20 C; isomer-content dependent |
| TETA | surfaceTension | NOT AVAILABLE | N/m | UNKNOWN | F | 0.0222 | 0.0222 | false | VENDOR ONLY, single temperature, no temperature dependence |

## Local material sensitivity of peak shell stress

| parameter | baseValue | perturbedValue | relativeSensitivity |
|---|---|---|---|
| matrixNu | 0.35 | 1.60255e+07 | -0.922972 |
| shellNu | 0.37 | 1.75614e+07 | 0.905347 |
| shellE | 3.12e+09 | 1.73125e+07 | 0.609076 |
| matrixE | 3.4e+09 | 1.63768e+07 | -0.504811 |
| coreBulkModulus | 1.5e+09 | 1.67215e+07 | -0.0945143 |
| shellThickness | 2.38e-06 | 1.68068e+07 | 0.00708822 |

