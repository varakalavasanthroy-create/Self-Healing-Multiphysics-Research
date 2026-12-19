# Paper calculation reproduction

Execution: literature_synthesis_20261108_corpus_01; client date2026-11-08; Python3.12.14; inputs: D28 Table1 p5 and exact-hash PDF.

Status: EXECUTED. Source internal-consistency check: FAILED.

D28/F27 is DGEBA/TETA plain epoxy and20 vol% mallow-fibre composite, not DCPD ROMP. The recovered original matches SHA256 0ca2326294713ea47e29a720d06e5c538745c1607195d4edfe71648af6c9003b. Its p5 was rendered and visually inspected. Table1 prints plain-resin E=58.97kJ/mol and Z=1.080x10^5 perminute. Substitution in k=Z exp(-E/RT), with Kelvin temperature, predicts rates about1000 below the same table. The mallow row uses another E/Z pair; do not mix rows. Raw calculations are in D28_TABLE1_REPRODUCTION.json.

The internally inconsistent plain-resin Z is excluded from target inputs. This is a failed published-data consistency check, not a failed numerical solver, and it must remain visible. Its equation1 assumes n=1 for its specific analysis; it is not evidence for a DCPD kinetic law. The visual record is reacquired/D28_page5.png. Publisher DOI: https://doi.org/10.3390/ma12233939 .

F18 supports diameter/supply scaling at its specified system and specimen assumptions. Its missing OCR equations were not reconstructed as published equations. The new ideal supply relation is independently derived and labelled accordingly. New MATLAB10tests and independent quadrature/ODE17checks verify the implemented mathematics, not actual material healing.
