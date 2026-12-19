Execution v20261118_06C4; 2026-11-18T06:22:18.658966+00:00

The earlier H1/L2-pressure indicator in CONTACT_PRESSURE_SPACE_RANK.csv is an algebraic finite-mesh diagnostic. L2 pressure is a stronger multiplier norm than the natural trace dual H^-1/2; its decreasing beta must not be interpreted as proof of an unstable contact method.

A second independently assembled surface-Laplacian norm is evaluated here. For Sp V=Mp V Lambda,V^T Mp V=I, define Qminus=Mp V (I+Lambda)^(-1/2) V^T Mp. After x/L,u/L,lambda/E scaling, beta^2=lambda_min(C H^-1 C^T,Qminus). Sp is assembled from tangential derivatives on the actual flat mesh, with natural Neumann edges. It is not fitted from the contact Schur complement, so this comparison is not tautologically beta1. This finite spectral norm approximates a trace-dual norm; it does not prove equivalence for arbitrary nonmatching/curved/open contact spaces.

n2: H1/L2 beta=0.478764266; H1/spectral-Hminus-half beta=1.420619040.
n3: H1/L2 beta=0.389253607; H1/spectral-Hminus-half beta=1.427110534.
n4: H1/L2 beta=0.335956284; H1/spectral-Hminus-half beta=1.429625256.

The appropriate spectral indicator has now been calculated, not guessed. Neither finite sequence establishes native inf-sup stability, native multiplier uniqueness or a uniform theorem. Pressure-space stability remains CONDITIONAL and original Gate6A REJECTED. Source: fractional_stability.py and operator model hashes in delivered manifest. No native input, reference or threshold changed.
