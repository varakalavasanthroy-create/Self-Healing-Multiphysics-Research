# Formal model verification and design optimization phase

Start with [RESULTS.md](RESULTS.md) for actual execution results and [VERIFICATION_PLAN.md](VERIFICATION_PLAN.md) for assumptions, mathematical scope, acceptance criteria, literature and calibration gates. `LATEST_RUN.json` identifies the retained run directory; raw MATLAB objects and tables are preserved there.

This phase adds no governing equation and does not change the existing physics implementation. It reruns the framework/independent suites and the connected study, then performs a volume-integrated hazard design screen at fixed capsule position, fixed load and fixed reference volume. The older scalar peak-hazard optimizer remains a historical conditional alternative.

From workspace root in MATLAB:

```matlab
addpath('engineering_enhancement/formal_verification');
summary=runFormalVerification();
```

Then run `independent_checks.py` using Python 3. It independently recomputes scalar/closed-form outputs, history samples, dimensions, candidate feasibility and Pareto membership for the most recent completed run. A failed or incomplete newest run is rejected rather than silently replaced by earlier success. New MATLAB runs get unique directories.

The archived dashboard and literature register remain in `../connected_assessment`. The new formal result record is authoritative for this verification phase. Its results do not select a target DCPD grade/catalyst or establish calibrated material recovery. Source hashes are recorded after execution; they are not represented as a pre-execution lock or proof of zero external edits during execution.

Readiness decision: mathematically verified within tested assumptions; suitable for controlled calibration and conditional design studies. Experimental performance, manufacturing selection and physical validation remain open evidence gates.
