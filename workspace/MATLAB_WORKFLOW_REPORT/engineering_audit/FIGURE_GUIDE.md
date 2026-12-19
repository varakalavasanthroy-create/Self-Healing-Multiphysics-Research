# Claude archive figure guide

These notes follow the numbered PNG names in `06_computational_workflow/visualizations` in the Claude ZIP and its import. Check the corresponding versioned result file before quoting values. The 12 figures in the report have individual captions. The legacy figures below include analytical plots, workflow diagrams and illustrations.

| File prefix | How to read the plot | Limit of interpretation |
|---|---|---|
| 01 geometry | Locate the core, shell, matrix and crack and compare the radii and aperture definitions. | Read dimensions from the case config. Schematic separation is not measured. |
| 02 crack field | Follow the changes in stress near the tip and read component and mode in the legend. | The LEFM singularity is an idealization. |
| 03 principal stress | The plotted quantity is obtained from tensor eigenvalues, so compare like principal values. | Principal stress and hoop stress can peak at different angles. |
| 04 hydrostatic stress | Compare hydrostatic solution components from core to shell to matrix. A traction component can be continuous while a tangential stress changes at a material interface. | This is a part of the total load. |
| 05 C2 angular response | Follow the deviatoric angular variation and its extrema. | Check angular origin and which stress component is shown. |
| 06 three region stress | Identify the regions and combine the hydrostatic and deviatoric contributions at the tensor level. | The spherical solution depends on bonded, concentric geometry. |
| 07 finite field validity | Compare the stated local field estimate with its range or criterion. | Passing the check does not calibrate the near-tip damage zone. |
| 08 shell failure probability | Read the predicted probability against the loading or size axis. | Probability is conditional on the assumed strength distribution. |
| 09 Weibull sensitivity | Compare curves with different Weibull settings at the same predictor value. | Spread represents assumptions, not repeated tests. |
| 10 encounter probability | Read likelihood of geometric intersection. | Intersection precedes rupture and release. |
| 11 release fraction | Plot reports the modeled share released, conditional on state and assumptions. | Released liquid may enter regions outside the target crack. |
| 12 reservoir volume | Check initial, transferred and remaining volume using common units. | Closure checks accounting within the model. |
| 13 transport distance | Penetration grows with accumulated time and may stop at an imposed limit. | Read the model's front and path definitions before comparing to Fluent. |
| 14 transport velocity | Read the speed of the reduced-model front or plotted proxy as labeled. | It does not describe a native spatial velocity field. |
| 15 transport pressure | Read pressure and sign convention against the liquid path or time shown. | The prescribed or derived drive differs from a solved two-phase interface pressure. |
| 16 transport sensitivity | Compare output changes across the parameter settings shown. | Ranked influence depends on fixture and ranges. |
| 17 Re Bo Ca Da | Read the dimensionless ratios with the reference scales used for each. | Relative importance can change as the front slows or cure proceeds. |
| 18 population distribution | Read frequencies and sampled distribution parameters. | Histograms show simulated sampling. |
| 19 capsule spacing | Compare spacing statistic and random placement assumption. | Use matching edge effects and minimum separation. |
| 20 Monte Carlo convergence | Examine stabilization as sample count rises. | Sampling convergence leaves model uncertainty. |
| 21 healing coverage | Read modeled agent coverage of crack area or volume. | Physical bonding and recovery require separate tests. |
| 22 MATLAB Simulink comparison | Compare the matching model outputs as a wiring or implementation check. | Shared inputs and physics limit independence. |
| 23 MATLAB ANSYS comparison | Check values, output units and whether the image includes a native result with file provenance. | Later native results in the report supply the structural evidence. |
| 24 analytical ANSYS comparison | Check the labeled analytical reference and case definitions first. | A screening plot cannot replace the native fields or certify matched conditions. |
| 25 experimental comparison | Check whether the figure marks literature proxy data, missing data or physical measurements. | No target physical healing data were established for the paper. |
| 26 uncertainty propagation | Read the output spread against the assumed input distributions. | A predictive confidence statement needs independently justified inputs. |
| 27 Sobol indices | A first-order index measures isolated variance contribution. A total index includes interactions. | Rankings apply to the chosen inputs and response. |
| 28 Morris screening | Mean absolute elementary effect ranks influence. Variation flags nonlinearity or interactions. | This is a screening statistic. |
| 29 design map | Read contours against the model objective and feasibility boundaries. | Best model setting is conditional on inputs and constraints. |
| 30 final gate | Read the individual pass/open evidence checks before the overall outcome. | A computational pass does not establish physical recovery. |
| 31 validation pyramid | The diagram places increasingly demanding evidence above basic verification. | It is a framework diagram. |
| 32 grid convergence | Read the named quantity against resolution and observe whether successive steps stabilize. | Do not transfer convergence between quantities or CFD and FEA. |
| 3D 01 placement | Locate random capsules relative to the crack. | Simulation realization. |
| 3D 02 encounters | Compare geometric intersections with the displayed crack. | Proximity and rupture differ. |
| 3D 03 stochastic rupture | The graphic shows one conditional realization of the release model. | No capsule rupture experiment is shown. |
| 3D 04 seeds | Differences between panels show random placement variability. | Seeds do not alter model assumptions. |
| 2D 05 criterion contrast | Compare the failure indicators based on the respective brittle and ductile assumptions. | A criterion choice requires material evidence. |
