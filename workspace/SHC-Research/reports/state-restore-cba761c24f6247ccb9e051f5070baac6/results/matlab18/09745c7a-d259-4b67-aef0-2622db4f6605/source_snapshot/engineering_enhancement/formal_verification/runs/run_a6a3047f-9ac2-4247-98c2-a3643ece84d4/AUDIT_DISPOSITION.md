# Initial formal run: superseded following independent review

The actual MATLAB execution passed 53 framework tests, 16 independent mechanics tests and four connected scenario groups. The first independent Python audit then failed the frozen 5e-6 relative crack-volume tolerance: actual 3.2681033917749366e-12 m3 versus closed-form 3.268122297953953e-12 m3. This is a profile-discretization error, not experimental disagreement.

Source review also identified a duplicate nominal geometry caused by binary-roundoff differences between equivalent decimal inputs converted to metres. Thus this initial run screened 30 rows over 13 nearly distinct floating-point geometries. These counts and Pareto membership must not be used as the final declared-grid result.

Corrective actions: refine the connected gap discretization from 201 to 401 nodes; normalize geometry coordinates to 1e-8 um precision before deduplication. No independent check tolerance was relaxed. Retain all initial files as execution history; the subsequent unique run and successful independent-check record determine final acceptance.
