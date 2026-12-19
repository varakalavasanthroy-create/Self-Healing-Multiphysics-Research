# Enforcement diagnosis

Execution v20261116_06B;2026-11-16 Asia/Calcutta. Python3.12; MAPDL2026R1 Academic Research. Native fields and hashes are indexed; all materials remain conditional benchmark inputs.

Original solver output reports FTOLN0.001 produces allowable penetration132.81nm, whereas the scientific limit is1.5625nm. Thus native nonlinear convergence did not enforce the scientific target. The correction changes only FTOLN to negative5e-10, the documented absolute0.5nm tolerance, with FKN1 and geometry/load unchanged. No acceptance limit was relaxed. This reduced measured point/mean penetration, but increased/already retained a numerical stiffness warning. A separate N-to-MN force-unit trial scales EX by1e-6 and converts native forces/pressures/energies back by1e6. Numeric warning removal is not a proof of improved dimensionless condition number.

Official release261 source: https://ansyshelp.ansys.com/public/Views/Secured/corp/v261/en/ans_ctec/Hlp_ctec_realkey.html . Negative FTOLN is absolute; default KEYOPT10 updates stiffness each iteration. Docs recommend force-unit scaling for huge numeric contact stiffness. Installed standalone guide availability was limited; primary release-matched online docs used. No invented commands or global settings changed.
