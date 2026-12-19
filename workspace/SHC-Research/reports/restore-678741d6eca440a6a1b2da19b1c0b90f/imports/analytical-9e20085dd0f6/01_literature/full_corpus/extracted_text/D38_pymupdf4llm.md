# **Predicting Crack Initiation and Propagation Using XFEM, CZM and Peridynamics: A Comparative Study** 

Abigail Agwai, Ibrahim Guven, Erdogan Madenci Aerospace and Mechanical Engineering Department, The University of Arizona 

Tucson, AZ 85721 

## **Abstract** 

This study presents a comparison of extended finite elements (XFEM), cohesive zone model (CZM) and the peridynamic theory (PD).  By comparisons against two experimental benchmark studies, the capability of these techniques to predict dynamic fracture is demonstrated through both qualitative and quantitative observations. 

## **Introduction** 

Unlike in quasi-static fracture, the effects of inertia are of significance in dynamic fracture.  Dynamic fracture has many applications such as impact loading as evident in electronic package drop test.  Numerous experimental, analytical and numerical investigations have been conducted in the area of dynamic fracture; however, there are certain mechanisms and aspects of dynamic fracture that are not fully understood and are still under discussion.  It is clear that high energy loading is necessary for dynamic fracture and that fracture surface presents roughening, crack branching and fragmentation [1]. Upon onset of dynamic fracture, the cracks grow at speeds that depend on the applied load and material property [2]. There exists a limiting theoretical Rayleigh wave speed at which cracks can grow.  However, experimental work, such as that of Ravi-Chandar and Knauss [3], measured the maximum crack speed to be about half of the Rayleigh wave speed showing a disparity between theoretical and experimental findings.  On the other hand, the study by Sharon and Fineberg [4] confirm the validity of the theoretical limiting crack speed.  These authors stated that beyond a critical velocity, which is about forty percent of the Rayleigh wave speed, an intrinsic instability occurs that causes microbranching.  A microbranch can momentarily be considered as a single crack which instantaneously attains the theoretically predicted velocity. 

During dynamic fracture, branching is a phenomenon that can occur as both microbranching and bifurcation of a single crack into two or more branches.  It is evident from experiments that microscale processes have a crucial role in dynamic fracture events.  In fact certain researchers [5] propose these microscale processes as the mechanism governing crack branching, stating that crack branches evolve from microcracks in the fracture process region.  Nonetheless, other researchers [6, 7] hold to the school of thought that when the crack attains a critical velocity it chooses to develop into a new mode to dissipate energy.  The crack branches and therefore energy is released to create more new surfaces. 

A number of numerical studies have been conducted with varying success to model dynamic fracture.  The development of numerical models that can correctly capture dynamic fracture phenomena would lead to better understanding of the various governing mechanisms and enhance predictive and 

design capabilities.  A sound numerical model should be able to capture crack speeds accurately and predict the crack path, including crack bifurcation type of branching and microbranching.  Cohesive zone method, extended finite element method and peridynamics are all techniques that have been utilized to model dynamic fracture phenomena. 

The cohesive zone method introduced by Barenblatt [8] describes fracture process through a cohesive law/model.  The cohesive strength and work to fracture is incorporated into the description of the material; therefore, the fracture process can develop as part of the solution to the classical solid mechanics equations without an external criterion.  The cohesive zone model has been incorporated in the finite element formulation and has been employed to solve various fracture problems. Materials and material interfaces are modeled through a traction-separation law for which the tractions are zero when the opening displacement (separation) reaches a critical value. The parameters that characterize the fracture process are the area under the curve, which is the work of separation, and the peak stress also the fracture strength.  It has been shown by Chandra et al. [9] that the shape of the traction-separation law is also critical to accurately simulate material interface and capture macroscopic mechanical behavior. 

Cohesive zone elements are usually surface elements that are placed along bulk element boundaries; hence crack growth occurs only between bulk elements where cohesive elements are present, leading to mesh dependence.  Crack paths are highly sensitive to mesh texture and alignment [10], furthermore remeshing is required when crack paths are not known a priori.  The existence of cohesive surface between elements also results in a substantial increase in the size of the model, for instance the number of nodes in a mesh with tetrahedral elements increases by a factor of 12 or more [10]. 

Xu and Needleman [11] simulated dynamic fracture employing cohesive zone elements.  The entire mesh was populated with surface cohesive elements for different mesh refinement. They examined crack speeds and were able to capture crack branching.  Initial insertion surface cohesive elements through the entire mesh does alleviate the problem of not knowing where to place cohesive zone elements when crack paths are not known a prior; howeve, it introduces other problems.  The elastic properties of the system become dependent on the surface and bulk elements resulting in the distortion of the elastic properties even when the system is in an undeformed state [10].  The elastic properties become mesh dependent; the material softens as the mesh size is decreased and anisotropy is introduced based on mesh orientation. 

In light of the issues involved with placing surface cohesive elements at the boundaries of all elements, adaptive insertion of cohesive surface elements was introduced by 

## 978-1-4244-6412-8/10/$26.00 ©2010 IEEE 

1178 2010 Electronic Components and Technology Conference 

Authorized licensed use limited to: NATIONAL INSTITUTE OF TECHNOLOGY WARANGAL. Downloaded on August 30,2026 at 08:30:44 UTC from IEEE Xplore.  Restrictions apply. 

Camacho and Ortiz [12].  An external criterion, however, is required for the adaptive insertion of cohesive elements making the cohesive model no longer criteria free.  Therefore, the predicted fracture will depend on the adaptive insertion criterion. 

When traditional finite elements are used for fracture analysis, special elements are required to capture the correct singular behavior at the crack tip.  Remeshing may be unavoidable when the body is redefined to handle the discontinuity in the displacement field as the crack propagates.  The concept of extended finite elements (XFEM) was introduced as a technique to model crack growth without remeshing [11, 13].  XFEM is based on the partition of unity property of finite elements.  Local enrichment functions, with additional degrees of freedom, are included in the standard finite element approximation, and that XFEM does require external criteria in order to predict crack growth.  Moes et al. [13] incorporated discontinuous displacement enrichment using Heaviside functions to capture displacement discontinuity across a crack along with the near crack tip asymptotic displacement enrichment.  The concept of stress intensity factor was employed to determine when crack growth occurred and the maximum circumferential stress criterion determined the direction of crack growth.  Later, cohesive law was used to model crack growth in XFEM. Tractions on the crack surface were governed by the tractionseparation law [14]. 

Dynamic fracture has also been modeled using XFEM. Belytschko et al [15] applied XFEM to study dynamic crack. In their study, crack initiation and growth was based on the loss of hyerbolicity criterion.  XFEM tracks cracks in a continuous manner through the level set method for representing cracks and internal discontinuities.  This method is capable of capturing single discontinuities; however, it is unable to naturally capture branching.  As a result, complicated crack patterns are very difficult to predict using level sets.  Therefore, the cracking node method was introduced into the framework of XFEM in order to capture complicated crack patterns [16].  The cracking node method is a tracking-fitting method, which represents cracks as discrete discontinuities.  These discontinuities are inserted at the node and span the two elements adjacent to the node.  The method necessitates an external criterion to determine the orientation of the discrete crack.  Song and Belytschko [16] chose to insert the discrete “crack” in the direction of the maximum principal tensile plane using the maximum principal tensile strain criterion.  However, employment of discrete discontinuities inserted at the nodes to represent a continuous introduces some ambiguity regarding the crack path. 

The major difficulty in predicting fracture with computational methods, which are based on classical continuum theory, is rooted in mathematical formulation which assumes that the body remains continuous as it deforms.  These methods suffer from the inherent limitation that the spatial derivatives required by the partial differential equations do not, by definition, exist at crack tips or along crack surfaces.  Therefore, the basic mathematical structure of 

the formulation breaks down whenever a crack appears in a body. 

Silling [17, 18] introduced a nonlocal theory that does not require spatial derivatives - the peridynamic (PD) theory. This theory provides nonlinear material response with respect to displacements.  Furthermore, the material response includes damage in the PD theory.  The main difference between the PD theory and FEM is that the former is formulated using integral equations as opposed to derivatives of the displacement components.  This feature allows damage initiation and propagation at multiple sites, with arbitrary paths inside the material, without resorting to special crack growth criteria.  In the PD theory, internal forces are expressed through nonlocal interactions between the material points within a continuous body, and damage is a part of the constitutive model.  Interfaces between dissimilar materials have their own properties and damage can propagate when and where it is energetically favorable for it to do so.  The PD theory has been utilized for dynamic damage prediction in many problems.  Silling [19] used PD to model a KalthoffWinkler experiment in which a plate having two parallel notches was hit by an impactor,  Later, impact damage was predicted by Silling and Askari [20] using the PD theory. 

The goal of this study is to compare predictions from PD against those from the finite elements using XFEM and CZM for benchmark dynamic fracture experiments.  Song et al [21] compared the capability of various finite element methods to capture dynamic cracking observed in experiments.  These authors [21] modeled crack propagation in glass and PMMA using XFEM, employing the level set method, and CZM. Later, Song and Belytschko [16] used XFEM, utilizing the cracking node method, to model the same crack propagation in glass.  In the current study the same crack propagation problems in glass and PMMA modeled by Song et al. are modeled using the PD and comparison of crack paths and speeds are made against the experimental observation along with XFEM and CZM predications. 

## **Problem Description** 

The two problems considered by Song et al [21] are described in this section. 

## _<u>Problem 1: Crack Growth in Pre-notched Glass Sheet</u>_ 

This problem considers a rectangular glass plate, 100 mm long and 40 mm high, with a 50 mm long notch starting from the left vertical edge of the plate situated along the horizontal midline of the plate as shown in Fig. 1.  The material properties for the glass plate are given as elastic modulus of _E_ = 32 GPa, mass density of  = 2450 kg/m<sup>3</sup> and Poisson’s ratio of  = 0.2.  The plate is subjected to outward uniform pressure of  _y_ = 1 MPa along both horizontal boundaries. The load is applied as a step function. 

2010 Electronic Components and Technology Conference 

1179 

Authorized licensed use limited to: NATIONAL INSTITUTE OF TECHNOLOGY WARANGAL. Downloaded on August 30,2026 at 08:30:44 UTC from IEEE Xplore.  Restrictions apply. 



<!-- Start of picture text -->
y<br>50 mm<br>y<br>100 mm<br>40 mm<br>20 mm<br><!-- End of picture text -->

**Fig. 1. Pre-notched glass sheet under tensile loading.** 

## _<u>Problem 2: Fast Crack Growth in PMMA</u>_ 

A rectangular PMMA plate with a length of 380 mm and a height of 440 mm is considered.  An initial edge crack with a length of 4 mm exists at the left edge along the horizontal midline of the plate (see Fig. 2).  The properties for the PMMA is chosen to be identical to those given in Song et al [21] as: Elastic modulus, _E_ = 3.24 GPa and mass density,  = 1190 kg/m<sup>3</sup> .  The experimental study was performed by Fineberg et al [22] (also Sharon and Fineberg [4]).  In the peridynamic model, the specimen was subjected to an initial loading of 0.0033 strain in the vertical direction, after which the displacements were increased slowly. 



<!-- Start of picture text -->
v<br>4 mm<br>v<br>380 mm<br>440mm 40 mm<br>220 mm<br><!-- End of picture text -->

**Fig. 2. Edge cracked PMMA plate under tension.** 

## **Peridynamic Theory** 

The peridynamic theory is concerned with the physics of a material body at a material point that interacts with all points within its range (horizon), as shown in Fig. 3.  As in the classical (local) continuum theory, the material points of a body are continuous, as opposed to discrete as in the case of molecular dynamics.  However, the main difference between the peridynamic and classical continuum-based methods is that the former is formulated using integral equations, as opposed to partial differential equations that include derivatives of the displacement components.  Displacement derivatives do not appear in peridynamic equations allowing the peridynamic formulation to hold everywhere whether or not displacement discontinuities are present. The peridynamic equation of motion at a reference position of **x** and time t is given as 



in which  is the horizon of the material point **x** , **u** is the displacement vector field, _b_ is a prescribed body-force density field,  is mass density in the reference configuration, and **f** is a response function whose value is the force vector per unit volume squared that the particle at point **x**  exerts on the particle at point **x** . 8 

## **Fig. 3.  Interaction of a material point with its neighboring points.** 

The material points interact with each other directly through the response function, which contains all the constitutive information associated with the material. The pairwise response function for isotropic materials can be written as 



in which _c_ is given in terms of bulk modulus  and the 4 horizon radius (  ) as _c_  18  /(  ) [23].  The bond stretch, _s_ , is defined in terms of relative position ( **ξ**  **x**   **x** ) and relative displacement ( **η**  **u**   **u** ) as _s_  ( **ξ**  **η**  **ξ** ) / **ξ** . The bond stretch rate, _s_  , is the time derivative of bond stretch, and  is the viscous damping coefficient.  Failure is introduced through a history-dependent scalar-valued function,  , which is defined as 





where _G f_ denotes the energy release rate. As suggested by Silling and Askari [23], an unambiguous notion of local damage at a point can be defined as 



1180 2010 Electronic Components and Technology Conference 

Authorized licensed use limited to: NATIONAL INSTITUTE OF TECHNOLOGY WARANGAL. Downloaded on August 30,2026 at 08:30:44 UTC from IEEE Xplore.  Restrictions apply. 

Since the response function is nonlinear, the peridynamic equation of motion is solved numerically.  Therefore, in order to carry out the numerical integration, the region of interest is first discretized into sub-domains in which the displacement and velocity fields are assumed to be constant.  Hence, each sub-domain can be represented as a single collocation point located at the mass center of the sub-domain.  After discretization, the peridynamic equation of motion can be cast as 



in which _V_ is the volume of the sub-domain that is _j_ represented by the collocation point located at **x** _j_ . 





**Fig. 4.  Response function with failure.** 

## **Results** 

_<u>Problem 1: Crack Growth in Pre-notched Glass Sheet</u>_ 

The experimental study for this problem was conducted by Ramulu and Kobayashi [24].  The crack branching behavior observed in the experimental study is shown in Fig. 5.  Small branches (which are eventually prematurely terminated) are observed before the crack splits into two main branches. The split occurs after a considerable self-similar growth.  After the split, the main branches remain largely free of small stunted branches. 



**Fig. 5.  Experimentally observed crack propagation and branching behavior (taken from [24]).** 

In the peridynamic model, a grid spacing of 0.1 mm is used, leading to 40,000 material points; the time step size was 16.6 picoseconds.  Using Eq. (5), a critical stretch value of 0.000509 is used for the glass.  Figs. 6a-f show the crack evolution from beginning to 66  s.  It is observed that the crack grows in a self-similar fashion until around 33  s, at which small branches start growing and subsequently terminated.  At around 39  s, the crack splits into two main branches; they grow until they reach the right boundary.  The 

peridynamic simulation captures the experimentally observed behavior exceptionally well. 

This problem is numerically simulated by Song et al [21] using cohesive zone model (CZM) and XFEM.  Crack branching behavior captured by CZM for different mesh configurations are shown in Fig. 7a-c (Fig. 7a: coarse structured mesh, Fig. 7b: refined structured mesh, and Fig. 7c: refined unstructured mesh).  In this particular application of CZM, cracks initiate and propagate only along the element boundaries. Therefore, the crack growth and branching patterns may have dependence on element shape and orientation.  Both of the structured meshes (Figs. 7a and b) use triangular elements (i.e., no quadrilaterals) in order to allow cracks in diagonal directions.  As observed in Figs. 7a and b, the structured mesh CZMs produce crack propagation with no small branching until the crack splits into two branches.  The coarse structured mesh (Fig. 7a) does not capture the experimentaly observed symmetry in the branches while the refined structured mesh (Fig. 7b) captures this symmetry.  The refined unstructured mesh (Fig. 7c) solution yields a slightly jagged crack path before the split.  Although there are no small branches, the jagged crack path may be interpreted as manifestation of mechanisms leading to small branches.  The refined unstructured mesh captures the symmetry of the two branches. 

Crack propagation path using the XFEM obtained by Song et al [21] is shown in Fig. 8.  The contours represent a damage parameter defined by the authors of [21].  The crack propagates a small distance before splitting into three branches, two of which continue to grow consistent with the experimental observations while the third (central) one terminates.  The distance traveled by the initial crack appears to be much less than the experiments.  Similar to the unstructured CZM solution, although a jagged path prior to the split is captured, experimentally observed small branching behavior is absent in XFEM solution.  More recently, Song and Belytschko [16] modified their XFEM methodology (and named it _Cracking Node Method_ – referred to as XFEMCNM herein) and revisited this problem.  The corresponding crack path is shown in Fig. 9.  Similar to the original XFEM solution (Fig. 8), crack splits into two main branches after a short distance travel of self-similar growth.  The XFEM-CNM accomplishes to capture the small branches before the emergence of two main branches.  However, the introduction of small branches (that are eventually seized) is disproportionately carried over to the two main branches; a phenomenon that is not observed experimentally.  Observing the results of [16], it appears that the mechanism controlling the initiation and termination is indiscriminate in the sense that it leads to a binary on/off behavior in terms of small branching (i.e., small branches are introduced along the path of any major crack).  Another dissimilarity between the experiments and the XFEM-CNM is the symmetrical paths of the two branches with respect to the horizontal midline observed in experiments (this is not captured in XFEMCNM).  One possible explanation for this is the meshdependence of the simulations; this particular problem was solved using only an unstructured mesh in [16]. 

1181 2010 Electronic Components and Technology Conference 

Authorized licensed use limited to: NATIONAL INSTITUTE OF TECHNOLOGY WARANGAL. Downloaded on August 30,2026 at 08:30:44 UTC from IEEE Xplore.  Restrictions apply. 



<!-- Start of picture text -->
propagation starts almost exactly at the same time (≈ 10   s)<br>for PD and XFEM-CNM cases with XFEM predicting a close<br>time value (≈ 9   s); crack propagation starts significantly later<br>(≈ 17   s) in CZM simulations.  Both of the XFEM-based<br>simulations predict branching to start at around 30   s.  PD<br>0us solution suggests that branching will start at a much later<br>time, 39   s, which is closer the value predicted by CZM<br>(a)<br>solution (41   s).  Both PD and CZM predictions are<br>consistent with the experimental observations as they allow<br>the crack to propagate a longer time in a self-similar manner.<br>Although PD and the XFEM-CNM predictions for the time of<br>crack branching do not agree, the crack velocity vs. time<br>behavior is similar in appearance as seen in Fig. 10.<br>33μs<br>(b)<br>(a)  (b)<br>39μs<br>(c)<br>45μs Fig. 7. Crack path predicted by CZM (taken from [21]):  (c)<br>(d)<br>(a) coarse structured mesh, (b) refined structured<br>mesh, (c) unstructured mesh.<br>58μs<br>(e)<br><!-- End of picture text -->

propagation starts almost exactly at the same time (≈ 10  s) for PD and XFEM-CNM cases with XFEM predicting a close time value (≈ 9  s); crack propagation starts significantly later (≈ 17  s) in CZM simulations.  Both of the XFEM-based simulations predict branching to start at around 30  s.  PD solution suggests that branching will start at a much later time, 39  s, which is closer the value predicted by CZM solution (41  s).  Both PD and CZM predictions are consistent with the experimental observations as they allow the crack to propagate a longer time in a self-similar manner. Although PD and the XFEM-CNM predictions for the time of crack branching do not agree, the crack velocity vs. time behavior is similar in appearance as seen in Fig. 10. 



<!-- Start of picture text -->
Fig. 8. Crack path predicted by XFEM (taken from<br>[21]).<br><!-- End of picture text -->

(f) **Fig. 6.  Evolution of a crack over time in a pre-notched glass sheet as predicted by PD theory.** 

In addition to the crack path and branching behavior, Song et al [21] (and later Song and Belytschko [16]) also examined the crack velocity.  The time variation of crack velocity for XFEM, CZM, XFEM-CNM and PD are shown in Fig. 10. The horizontal line around 2121 m/s represents the Rayleigh wave speed for glass (past research (e.g., [4]) have identified relationships between Rayleigh wave speed and crack velocity values at different stages of growth).  Crack 



**Fig. 9.  Crack path predicted by XFEM-CNM (taken from [16]).** 

2010 Electronic Components and Technology Conference 

1182 

Authorized licensed use limited to: NATIONAL INSTITUTE OF TECHNOLOGY WARANGAL. Downloaded on August 30,2026 at 08:30:44 UTC from IEEE Xplore.  Restrictions apply. 



<!-- Start of picture text -->
PD ‐ Current Study<br>XFEM [20]<br>CZM ‐ [20]<br>2500<br>XFEM‐CNM ‐ [15]<br>2000<br>1500<br>1000<br>500<br>0<br>0 20 40 60<br>Time (microseconds)<br>Crack velocity (m/s)<br><!-- End of picture text -->

**Fig. 10.  Comparison of time variation of crack velocity predicted by different techniques (parts of data extracted from [21] and [16]).** 

_<u>Problem 2: Fast Crack Growth in PMMA</u>_ 

Experimental results for this study were reported by Sharon and Fineberg [4].  As pointed out by Song et al [21], transient simulation of slow loading conditions are not optimal for numerical methods employing explicit time integration due to prohibitive computational load; sufficiently small time step sizes must be used in order to obtain stable solutions.  Hence, in the peridynamic model, an outward velocity loading of 0.05 m/s is applied along the top and bottom boundaries (horizontal edges).  Also, an initial displacement gradient of 0.0033 in the vertical direction is applied uniformly to the domain.  The peridynamic -model consists of 668,800 material points (grid spacing 0.5 mm); the time step size is taken as 170 picoseconds.  Using Eq. (5), a critical stretch value of 0.008354 is used for PMMA. 

The crack propagation pattern over time is shown in Figs. 11 a-f.  After an initial self-similar growth (until 66  s), small branches start to appear.  As the propagation continues, the sizes of the small branches increase, leading to a crack pattern given in Fig. 11f.  Sharon and Fineberg [4] observed that cracking patterns in amorphous brittle materials are highly dependent on crack velocity.  They decribe a critical velocity below which the crack propagates along a single line without small branches. As the crack velocity reaches this critical value, small branches start appearing at intermittently signalling loss of stability.  With increased crack velocities, stability is lost drastically, leading to frequent small and medium size branches (as shown in Fig. 12).  Comparing Fig. 11f against Fig. 12, it is clear that the behavior predicted by 

the PD simulation captures the experimentally observed crack propagation pattern; crack starts growing along a single line and progressively becomes faster, producing more frequent and larger side branches. 

Song et al. [21] simulated this problem using CZM and XFEM.  Crack velocity variation with time as calculated by CZM and XFEM (provided by [21]) and PD (current study) are compared against the experimental measurements [4] in Fig. 13.  Crack propagation start time is earliest in PD simulation (≈ 5  s), followed by CZM and XFEM (≈ 16  s). Corresponding experimental measurement is around 23  s. Once growth starts, PD and CZM predicts sharp increase in velocity to values around 700 m/s while XFEM values sharply increase to velocities around 600 m/s.  In experiments, a rather gradual increase to about 350 m/s (approximately the critical velocity) is observed after which a highly oscillatory behavior is recorded suggesting unstable growth.  Song et al [21] did not report any simulation results about branching.  While the experimentally observed branching behavior is captured realistically by the PD, the predicted velocity values from all of the simulation methods appear to overestimate.  The highly likely explanation for this phenomenon is the boundary/initial conditions used in the numerical methods and their lack of capturing the actual conditions of the experiments.  In the experiments, the specimens were loaded very slowly to a level slightly less than the required state for crack propagation.  A sharp razor was then used manually on the pre-existing edge crack to trigger propagation.  This particular loading is not simulated in any of the numerical methods and that it is the possible cause of the discrepancy observed in Fig. 13. 

## **Conclusions** 

In this study, a comparison of Cohesive Zone Model (CZM), Extended Finite Element Method (XFEM) and Peridynamic (PD) Theory is presented through comparisons against experimental observations involving dynamic fracture of glass and PMMA.  PD theory captures the small branches in glass plate before the crack splits into two main branches that propagate without additional small branches.  This is exactly what has been observed in experiments; the CZM and XFEM (including the recently introduced XFEM-cracking node method) fail to capture this behavior.  CZM and XFEM do not predict small branches while XFEM-CNM predicts small branching indiscriminately. In the simulation of dynamic fracture of PMMA, experimentally observed crack branching behavior (that is dependent on crack velocity) is predicted exceptionally well by the PD simulations.  CZM and XFEM solutions do not provide information about branching behavior. Quantitatively, time variations of crack velocities computed by the simulation methods are in the same order. PD and XFEM-CNM agree well with each other for the problem involving glass while CZM and PD are in good agreement for the PMMA problem.  It is concluded that the PD theory is a suitable analysis method for dynamic fracture problems involving multiple cracks with complex branching patterns. 

1183 2010 Electronic Components and Technology Conference 

Authorized licensed use limited to: NATIONAL INSTITUTE OF TECHNOLOGY WARANGAL. Downloaded on August 30,2026 at 08:30:44 UTC from IEEE Xplore.  Restrictions apply. 



<!-- Start of picture text -->
V<Vc<br>V~Vc<br>(a)<br>V>Vc<br>66us<br>(b)<br>Fig. 12. Experimentally observed velocity-dependent<br>crack branching behavior (taken from [22]).<br>PD ‐ Current Study<br>XFEM ‐ [20]<br>(c)    86μs 1000 CZM ‐ [20] Experiment ‐ [4]<br>800<br>600<br>400<br>121μs<br>(d)<br>200<br>0<br>0 20 40 60 80<br>155μs Time (microseconds)<br>(e)<br>Crack velocity (m/s)<br><!-- End of picture text -->

**Fig. 13. Comparison of time variation of crack velocity predicted by different techniques and observed in the experiments (parts of data extracted from [4] and [21]).** 





<!-- Start of picture text -->
(f)<br><!-- End of picture text -->

**Fig. 11. Evolution of a crack over time in an edge-cracked** 

**PMMA as predicted by PD theory.** 

1184 2010 Electronic Components and Technology Conference 

Authorized licensed use limited to: NATIONAL INSTITUTE OF TECHNOLOGY WARANGAL. Downloaded on August 30,2026 at 08:30:44 UTC from IEEE Xplore.  Restrictions apply. 

## **References** 

1. Ravi-Chandar, K., “Dynamic fracture of nominally brittle materials,” _International Journal of Fracture_ , Vol. 90, 1998, 83 – 102. 

2. Ravi-Chandar, K. and Knauss, W.G., “An experimental investigation into dynamic fracture:  I. Crack initiation and arrest,” _International Journal of Fracture_ , Vol. 25, 1984, 247 – 262. 

3. Ravi-Chandar, K. and Knauss, W.G., “An experimental investigation into dynamic fracture:  III. On steady-state crack propagation and crack branching,” _International Journal of Fracture_ , Vol. 26, 1984, 41 – 154. 

4. Sharon, E. and Fineberg, J., “Confirming the continuum theory of dynamic brittle fracture for fast cracks,” _Nature,_ Vol. 397, 1999, 333-335. 

5. Ravi-Chandar, K. and Knauss, W.G., “An experimental investigation into dynamic fracture:  II. Microstructural aspects,” _International Journal of Fracture_ , Vol. 26, 1984, 65 – 80. 

6. Sharon, E. et al., “Local crack branching as a mechanism for instability in dynamic fracture,” _Physical Review Letters,_ Vol. 74, 1995, 5096-5099. 

7. Sharon, E. and Fineberg, J., “Microbranching instability and the dynamic fracture of brittle materials,” _Physical Review B,_ Vol. 54, 1996, 7128-7139. 

8. Barenblatt, G., “The formation of equilibrium cracks during brittle fracture, general ideas and hypothesis, axially-symmetric cracks,” _Prikl. Math. Mech._ , Vol. 23, 1959, 434-44. 

_Journal for Numerical  Methods in Engineering_ ., Vol. 77, 2009, 360-385. 

   17. Silling, S., “Reformulation of Elasticity Theory for Discontinuities and Long-Range Forces,” _Journal of Mechanics and Physics of Solids_ Vol. 48, 2000,175-209. 

   18. Silling, S., et al., “Peridynamics states and constitutive modeling,” _Journal of Elasticity,_ Vol 88, 2007,151-184. 

   19. Silling, S. A., “Dynamic fracture modeling with a meshfree peridynamic code,” _Second MIT Conference on Computational Fluid and Solid Mechanics_ , edited K. J. Bathe, Elsevier, Amsterdam, 2003, 641-644. 

   20. Silling, S.A. and Askari, E., “Peridynamic modeling of impact damage,” _American Society of Mechanical Engineers PVP-Vol. 489, edited by F. J. Moody_ , 2004,197-205. 

   21. Song, J., et al., “A comparative study on finite element methods for dynamic fracture,” _Computational Mechanics_ , Vol. 42, 2008, 239-250. 

   22. Fineberg J., et al., “Instability in dynamic fracture,” _Physical Review Letters_ , Vol. 67, 1991, 457–460 

   23. Silling, S. A., and Askari, E., “A Meshfree Method Based on the Peridynamic Model of Solid Mechanics,” _Computers and Structures_ , Vol. 83, 2005, 1526-1535. 

   24. Ramulu M, Kobayashi AS “Mechanics of crack curving and branching—a dynamic fracture analysis,” _International Journal of Fracture_ , Vol. 27, 1985, 187– 201. 

9. Chandra, N. et al., “Some issues in the application of cohesive zone models for metal-ceramic interfaces,” _International Journal of Solids and Structure_ , Vol. 39, 2002, 2827-855. 

10. Klein, P. et al., “Physics-based modeling of brittle fracture: cohesive formulations and the application of meshfree methods,” _Theoretical and Applied Fracture Mechanics,_ Vol. 37, 2001, 99-166. 

11. Belytschko, T. and Black, T., “Elastic crack growth in finite elements with minimal remeshing,” _International Journal for Numerical Methods in Engineering_ ., Vol. 45, 1999, 601-620. 

12. Camacho, G. and Ortiz, M., “Computational modelling of impact damage in brittle materials,” _International Journal of Solids and Structure_ , Vol. 33, 1996, 2899– 2938. 

13. Moes, N., et al., “A finite element method for crack growth without remeshing,” _International Journal for Numerical  Methods in Engineering_ ., Vol. 46, 1999,131150. 

14. Moes, N., and Belytschko, T., “Extended finite element method for cohesive crack growth,” _Engineering Fracture Mechanics_ , Vol. 69, 2002, 813-833. 

15. Belytschko, T. et al., “Dynamic crack propagation based on loss of hyperbolicity with a new discontinuous enrichment,” _International Journal for Numerical Methods in Engineering_ ., Vol. 58, 2003, 1873-1905. 

16. Song, J., and Belytschko, T., “Cracking node method for dynamic fracture with finite elements,” _International_ 

2010 Electronic Components and Technology Conference 

1185 

Authorized licensed use limited to: NATIONAL INSTITUTE OF TECHNOLOGY WARANGAL. Downloaded on August 30,2026 at 08:30:44 UTC from IEEE Xplore.  Restrictions apply. 

