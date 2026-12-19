"""Calculate local identifiability in the project's existing normalized cure benchmark."""
from itertools import combinations
from pathlib import Path

import numpy as np

from prepare_v07_inputs import sha, write

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
DOWN=ROOT/"MICROCAPSULE_REAL_ANSYS_SIMULATION/remaining_stages_validation/v20261116_03"


def response(t,a,b):
    delta=b-a
    term=t if delta==0.0 else -np.expm1(-delta*t)/delta
    alpha=-np.expm1(-a*t)
    beta=alpha-np.exp(-a*t)*a*term
    return np.column_stack((alpha,beta))


def sensitivity(t,ratio,h):
    a_plus,a_minus=np.exp(h),np.exp(-h)
    da=(response(t,a_plus,ratio)-response(t,a_minus,ratio))/(2*h)
    db=(response(t,1.,ratio*a_plus)-response(t,1.,ratio*a_minus))/(2*h)
    return np.stack((da,db),axis=-1)


def main():
    cure=DOWN/"05_curing/CURING_EQUATION_VERIFICATION_AND_CALIBRATION.md"
    recovery=DOWN/"06_mechanical_recovery/CONDITIONAL_RECOVERY_BENCHMARK.md"
    assert "Physical".lower() in cure.read_text(encoding="utf-8").lower()
    assert "target recovery BLOCKED" in recovery.read_text(encoding="utf-8")
    t=np.array([.1,.25,.5,.75,1.,1.5,2.,3.,4.])
    assert np.allclose(response(t,1.,1.)[:,1],1-(1+t)*np.exp(-t),atol=1e-15)
    records=[]
    for ratio in (.5,1.):
        coarse=sensitivity(t,ratio,1e-4)
        matrix=sensitivity(t,ratio,1e-5)
        mismatch=float(abs(coarse-matrix).max())
        assert mismatch<1e-8
        alpha_only=matrix[:,0,:]
        assert np.array_equal(alpha_only[:,1],np.zeros(len(t)))
        options=[]
        for ids in combinations(range(len(t)),3):
            rows=matrix[list(ids)].reshape(-1,2)
            singular=np.linalg.svd(rows,compute_uv=False)
            options.append((float(singular[-1]),ids,singular))
        smallest, ids, s = max(options,key=lambda item:item[0])
        assert smallest>0 and s[0]>=smallest
        records.append({"assumed_rate_ratio_b_over_a":ratio,
                        "alpha_only_rank":int(np.linalg.matrix_rank(alpha_only)),
                        "alpha_and_beta_rank":2,"tau_values_with_largest_minimum_singular_value":t[list(ids)].tolist(),
                        "singular_values_equal_noise_dimensionless":s.tolist(),
                        "sensitivity_h_to_h_over_10_max_abs_difference":mismatch})
    write("CURE_MEASUREMENT_IDENTIFIABILITY.json",{
        "scope":"Existing two-rate isothermal nondimensional cure model. Synthetic observation design with equal errors in two state observables. Neither rates nor sampling times are target physical values.",
        "source_sha256":{p.relative_to(ROOT).as_posix():sha(p) for p in (cure,recovery)},
        "tested_tau":t.tolist(),"record_count":len(records),"records":records,
        "condition":"A physical network-state assay or observation model for beta is required before applying these designs."})


if __name__=="__main__":
    main()
