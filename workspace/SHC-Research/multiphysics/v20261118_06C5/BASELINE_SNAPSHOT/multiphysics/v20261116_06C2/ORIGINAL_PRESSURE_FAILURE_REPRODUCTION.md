# Independent reproduction of the original pressure failure

Execution v20261116_06C2; 2026-11-16 Asia/Calcutta. Python/native versions: ENVIRONMENT.json. Inputs and SHA-256: SOURCE_ARTIFACT_MANIFEST.json and PACKAGED_SOURCE_MAPPING.json. Frozen input criteria: FROZEN_STAGE6C_CRITERIA.json.

All16 saved comparisons were recomputed from pinned Stage6C native nearest-Gauss pressure records. The new sampler uses tensor-product Lagrange basis through the four Gauss locations; it imports none of Stage6C's coefficient-fit or sampling routines. Maximum absolute difference is6.661338147750939e-16. Thus no erroneous sampling implementation was found that would reverse the original full-patch failure.

For reference fine field b and comparison a: L1=sum(|a-b| A)/sum(|b| A); L2=sqrt(sum((a-b)^2 A)/sum(b^2 A)); Linf=max|a-b|/max|b|. Uniform physical cell-centre grid weights A cancel. Full patch x[-1,0]mm,z[-1,1]mm; last result time1.0. Both81/161 grids and bilinear/element-mean reconstructions are retained. Values outside support cause an error, never zero padding. Reconstruction extends the Gauss polynomial to element boundaries; these are interpolated/extrapolated fields, not exported native point coordinates. The exact boundary itself is not sampled.

| Comparison | Region | Grid/axis | Interpolant | L1 | L2 | Linf |
|---|---|---:|---|---:|---:|---:|
| coarse_middle | FULL | 81 | bilinear | 27.76605415% | 33.18302690% | 70.46674747% |
| middle_fine | FULL | 81 | bilinear | 12.72317147% | 17.50793506% | 53.04082585% |
| coarse_middle | FULL | 81 | mean | 22.36798739% | 30.22169784% | 66.19314072% |
| middle_fine | FULL | 81 | mean | 9.64040884% | 17.97109559% | 66.66559050% |
| coarse_middle | FULL | 161 | bilinear | 27.79798499% | 33.25489749% | 72.59834317% |
| middle_fine | FULL | 161 | bilinear | 12.73415320% | 17.48568425% | 55.19863184% |
| coarse_middle | FULL | 161 | mean | 22.46192062% | 30.32156329% | 66.19314072% |
| middle_fine | FULL | 161 | mean | 9.84756115% | 18.08579878% | 66.66559050% |
| coarse_middle | INTERIOR | 81 | bilinear | 12.93751479% | 16.25580555% | 39.40424999% |
| middle_fine | INTERIOR | 81 | bilinear | 2.19618473% | 3.24613264% | 9.03615689% |
| coarse_middle | INTERIOR | 81 | mean | 9.02430570% | 10.16668967% | 19.29011727% |
| middle_fine | INTERIOR | 81 | mean | 1.75701498% | 2.12693279% | 3.44143925% |
| coarse_middle | INTERIOR | 161 | bilinear | 12.93779713% | 16.25783614% | 40.30508572% |
| middle_fine | INTERIOR | 161 | bilinear | 2.19719810% | 3.24763986% | 9.23061082% |
| coarse_middle | INTERIOR | 161 | mean | 8.92448978% | 10.03199386% | 19.29011727% |
| middle_fine | INTERIOR | 161 | mean | 1.76415041% | 2.13751880% | 3.44143925% |

All frozen full-patch requirements remain <=5% individually. No interior-only result, peak-pressure scalar or alternative norm replaces them. Frozen Stage6C narrow INTERIOR and the new mutually-exclusive diagnostic INTERIOR have different definitions and must not be conflated.
