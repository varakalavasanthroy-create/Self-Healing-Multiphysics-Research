# Target material evidence and cure comparator

The specified target intake still has ten observation and provenance tables with zero data rows. All nine formulation requirements remain open. The frozen case register contains 240 unique identities and no target experimental validation. The proposed core is DCPD. Its grade, stereoisomer fractions, inhibitor and purity remain unidentified. Catalyst identity, activity, loading and location also remain open. The existing V12 calculation bounds conditional heat inventory with an earlier literature enthalpy. Target cure rates, gel times and recovery remain unresolved. [Direct readback and source hashes](PHYSICAL_GATE_READBACK.json)

## New independent literature calculation

Madbouly et al. tested neat DCPD with dissolved second-generation Grubbs catalyst in a temperature-controlled parallel-plate rheometer. Figure 4 shows logarithmic crossover times at four loadings. We recovered its original raster from the Europe PMC article bundle, checked the pixel axes against all labeled ticks and reconstructed the centers of 16 plotted markers. A regression used a separate intercept for each loading and one shared slope. All slopes are positive versus inverse temperature, as expected from the time equation ln(t) = ln(A) + E/(RT) and the plotted lines. The paper's nearby prose assigns a negative sign to that slope. [Primary article metadata and DOI](https://pubmed.ncbi.nlm.nih.gov/41487219/) · [Original figure bundle](https://www.ebi.ac.uk/europepmc/webservices/rest/PMC12756721/supplementaryFiles)

| Quantity | Independent result |
| --- | ---: |
| Shared apparent activation energy | 81.43 kJ/mol |
| 95% graphic-reading sensitivity interval, using ±3 pixels per coordinate | 79.20–83.56 kJ/mol |
| Separate apparent activation energies at 0.04, 0.12, 0.20 and 0.30 wt% | 78.60, 81.57, 90.48 and 83.35 kJ/mol |
| Leave-one-temperature-out RMS log-time error, shared slope | 0.176 |
| Leave-one-temperature-out RMS log-time error, separate slopes | 0.250 |
| Shared slope prediction at 0.04 wt% and 55 °C, absent from that loading's Figure 4 markers | 29.40 min |
| Figure 1 reported crossover at the same nominal loading and temperature | 19.7 min |

The 55 °C point differs by 49.2% from the model prediction. It is a comparison between two figures in one article. Replicate identifiers, fit weights, raw histories and the definition of the paper's uncertainty are unavailable in the figure. The image sensitivity interval overlaps the reported shared 79.3 kJ/mol. A global slope that agrees within digitization uncertainty can still yield a poor local gel-time prediction. This reduction supplies no catalyst-specific intrinsic rate or conversion law for G01. [Digitized points](G2_DCPD_FIGURE4_DIGITIZED.csv) · [Reduction and uncertainty](G2_DCPD_GEL_TIME_REPLAY.json) · [Plot](G2_DCPD_GEL_TIME_REPLAY.png)

## Physical stage decisions

| Stage | Evidence required for target qualification |
| --- | --- |
| 7 and 8 | Identified epoxy and thin-shell PMMA lots, matched fracture observations, calibrated shell and interface laws, and a specimen-matched crack activation result. |
| 12 | Identified core and catalyst, matched conversion, thermal and rheology histories and a declared formulation-specific gel criterion. |
| 13 | Fracture-energy measurements on matched virgin, damaged and healed samples under the intended modes, plus a measured healed/interface constitutive response. |
| 14 | A withheld specimen batch with raw records, instrument uncertainty and preregistered outcome limits. |

No target calibration data were added. Neither the existing loss-of-stiffness mathematical benchmark nor this literature gel-time analysis measures the original fracture-energy recovery quantity. [Existing recovery benchmark](../../../MICROCAPSULE_REAL_ANSYS_SIMULATION/remaining_stages_validation/v20261116_03/06_mechanical_recovery/CONDITIONAL_RECOVERY_BENCHMARK.md)

Run `replay_gel_figure.py` followed by `inspect_target_evidence.py` using the project Python environment from the same task directory. The recorded file hashes identify the verified inputs. Both scripts work from saved evidence without a licensed solver or network access.
