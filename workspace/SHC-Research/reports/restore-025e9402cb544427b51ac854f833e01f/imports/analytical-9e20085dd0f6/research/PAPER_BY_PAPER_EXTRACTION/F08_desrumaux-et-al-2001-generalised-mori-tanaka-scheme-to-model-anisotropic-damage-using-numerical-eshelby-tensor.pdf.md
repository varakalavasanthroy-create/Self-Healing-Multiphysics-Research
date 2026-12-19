## **Generalised Mori-Tanaka Scheme to Model Anisotropic Damage Using Numerical Eshelby Tensor** 

F. DESRUMAUX, F. MERAGHNI<sup>1</sup> AND M. L. BENZEGGAGH 

_Université de Technologie de Compiègne LG2mS—“Polymères & Composites” CNRS-UPRES A 6606_ 

_BP 20529 60205 Compiègne, France_ 

(Received January 6, 2000) 

(Revised September 2, 2000) 

**ABSTRACT:** This work presents a new micromechanical model to describe the 3-D elastic and damaged behaviour of randomly oriented fibre composite. The damage mechanisms are described by the progressive introduction of oriented microcracks in a random discontinuous fibre composite. In this work, the homogenisation is performed using a Mori-Tanaka scheme. Whereas, symmetry is not obtained in estimates of the overall stiffness for multiphase systems with heterogeneity of different shapes or orientations. For this reason, in this work two levels of homogenisation are considered. The Mori-Tanaka method is applied on the matrix with microcracks to give an equivalent damaged matrix, which can be anisotropic. The Mori-Tanaka scheme is used for the second time to homogenise fibres embedded in the new equivalent damage matrix. Generally, this new matrix is anisotropic and for this case no explicit formula for the Eshelby tensor ( _S_ ) has been obtained. Thus, it is necessary to compute numerically the components of this fourth order tensor. Moreover damage mechanisms can be modelled using statistical considerations. The damage onset and growth can appear in the matrix, fibres or interface. Hence, overall damaged behaviour can be modelled and predicted as well as the microscopic damage accumulation process. 

**KEY WORDS:** micromechanics, probabilistic approaches, glass-mat reinforced polyester, damage mechanisms. 

### **INTRODUCTION** 

HE DAMAGE MECHANICS of composite materials are very complex. Damage can occur in each phase of the material and involves several types of local deg- 

# **T** 

> 1Author to whom correspondence should be addressed. 

_Journal of_ COMPOSITE MATERIALS, _Vol. 35, No. 07/2001_ 

1530-793X/01/07 0603–22 $10.00/0   DOI: 10.1106/NNKC-VVM2-D78W-4KA5 © 2001 Technomic Publishing Co., Inc. 

603 

604 

F. DESRUMAUX, F. MERAGHNI AND M. L. BENZEGGAGH 

radation processes including matrix microcracking, interfacial debonding [1], fibre breakages, etc. 

Moreover, composite materials show high levels of rupture stresses scatter. For these reasons, the reliable way to model the mechanical behaviour of these materials is through the use of a micro-macro probabilisitc approach. In other words, at the local scale the failure of each constituent (matrix, fibres and interfaces) can be governed by a probabilistic fracture criteria. The progressive damage mechanisms are taken into account by the evolution of a damage variable representing the onset and the coalescence of microcracks inside of each constituent. The evolution of microcracks densities relies upon the probabilistic Weibull law. 

Chou [2] presents different statistical treatments of composite strength: 

- strength of individual fibres 

- strength of fibre bundles 

- strength of unidirectional composite: equal load sharing idealised local load sharing and Monte Carlo simulation 

For the first case (strength of individual fibres), the form for the cumulative strength distribution function is obtained. It is assumed that the fibre tensile strengths are independent of the rate of loading. This assumption is made for our study and it is the justification of the use of the Weibull law. In addition, only the axial component is considered (only a tensile failure). The strength of the fibre is affected independently of the others. The other cases are not considered in our study and the works of Phoenix and Harlow [3] are touched only as examples for the unidirectional fibre composite. 

Other authors used the statistical treatment for the randomly oriented fibre composite; Fitoussi [4] presents a very interesting micromechanical model. 

In this present work, the mechanical behaviour is obtained by homogenisation using the Mori-Tanaka scheme [2,4–13]. The formulation of the Mori-Tanaka method based on the self-consistent approach estimates the overall material stiffness tensor. Whereas, the works of Benveniste, Dvorak and Chen [6] prove that the stiffness tensor estimate is not necessarily symmetric for this particular case. These works show that the Mori-Tanaka overall stiffness is symmetric in all two-phase systems of any geometry and in those multiphase systems where all have heterogeneity of the same shape and orientation. In other cases, such symmetry cannot be obtained for a multiphase system with heterogeneity of different shapes or orientations. In this present work, the composite material studied is a three-phase system (fibres, matrix and microcracks). Moreover reinforcement can be randomly oriented, and microcracks can have one or more specific orientations and specific shapes. Thus, according to Benveniste [6], the self-consistent scheme of the Mori-Tanaka model is not directly admissible in this case; however, it is possible to compute it in a two step homogenisation. First and for each level of microcrack density using the Mori-Tanaka method, it is possible to homogenise 

605 

_Generalised Mori-Tanaka Scheme to Model Anisotropic Damage_ 

microcracks with matrix (without fibre) to deduce a new damaged matrix (see Figure 1). Second, fibres are introduced inside of this new matrix. So the Mori-Tanaka scheme can always be applied to a two-phase system. It should be pointed out here that due to the microcracks the new damaged matrix can be an anisotropic material. For this case no explicit formula for the Eshelby tensor _Sijkl_ has been developed. Nevertheless, Gavazzi and Lagoudas [10] have proposed a numerical scheme for the evaluation of the components of the Eshelby tensor _Sijkl_ and this method is applied here. In this approach, there is no direct interaction between microcracks and fibres. Whereas, cracks act on the fibres through the new damaged matrix but the reverse is not true. The power of the developed model is the description of the damage mechanism. It is possible to identify the constituent responsible for the final failure of the considered material. In fact, the Mori-Tanaka model can estimate the average anisotropic stress in the matrix and inside and outside the fibre. Hence, the interfacial state of stress can be calculated [11]. These stresses are introduced in probabilistic failure criteria to predict the microcrack densities. In addition, this approach is able to take into account the orientation of reinforcement to predict the behaviour of misoriented fibre composite materials or randomly oriented heterogeneity having various shapes [4,12,13]. Material constituting fibre may be isotropic and anisotropic. It is possible to consider the 



<!-- Start of picture text -->
心<br>Fibre degradation Interfacial decohesion Matrix degradation<br>First step of homogenisation<br>+<br>X2↑<br>New damaged matrix Oriented fibres<br>X<br>X3 Second step of homogenisation<br>Homogenised material<br><!-- End of picture text -->

**_Figure 1._** _Two-step homogenisation scheme._ 

606 

F. DESRUMAUX, F. MERAGHNI AND M. L. BENZEGGAGH 

anisotropic matrix case with the numerical evaluation of the Eshelby tensor. The objective of this paper is to introduce the damage in three microscopic constituents: fibre, matrix and interface, so the damaged mechanical behaviour can be simulated for all types of composite materials. The originality of this work is then the use of Mori-Tanaka scheme to model the damage behaviour in a three-phase material (fibres, matrix and microcracks). 

In the following section, Mori-Tanaka model is briefly summarised and basic results of this model are given. Based on Gavazzi’s work [10], a numerical evaluation of Eshelby tensor for an inclusion embedded in an anisotropic media is performed. Statistical approaches used to model the damage evolution are briefly presented. Owing to the notions that the Eshelby tensor formulation and the statistical approach can be coupled together, it is possible to set up a powerful model to predict the overall behaviour of several types of fibrous composite material. Specific results are given and compared with experimental data. 

### **DESCRIPTION OF THE DEVELOPED MODEL** 

### **Statistical Failure Criterion** 

Scaling concepts and reliability approaches justify the use of statistical failure criterion [14,15]. Indeed, the application of statistical methods to evaluate composite strength have proved to be important analytical tools for the obvious reason that the strengths of brittle fibres and matrix are statistical in nature and the damage progression is stochastic. 

In the present work a tensile failure is assumed to occur in the fibre and an in-plane failure in the matrix when a macroscopic tensile stress is applied. The breakage of matrix, as well as fibre, is assumed to be governed by a probabilistic distribution under a local stress field. The strength is generated following the two-parameter Weibull distribution. Other common distribution functions may be used as the Bernoulli or Poisson distribution. However, the Weibull distribution is probably best known in composite strength theories. 

For the fibre case, it was assumed that the strength of each fibre is independent and identically distributed with common distribution function given by Equation (1). This implies one failure per fibre for short fibre composite. 



where _L_ 0 is the original gage length, at which the single filament tension tests were performed, _mf_ and _Xfibre_ are the Weibull shape and scale parameters, _L_ is the actual fibre length, and σ is the actual tensile stress. 

607 

_Generalised Mori-Tanaka Scheme to Model Anisotropic Damage_ 

It is assumed that each fibre is associated with one and only one strength. Therefore, the inverse function based on Equation (1) is used, the strength of the _j_ th fibre can be written: 



where _z_ is a random number taken from the uniform distribution on the interval [0,1]. _j_ is taken on the interval [1,2,…, _M_ ] where _M_ is the total number of fibres in the Elementary Representative Volume (ERV). The ERV is a volume that contained fibres and microcracks. Its dimensions are conditioned by the use of Mori and Tanaka’s model. They must be large to be characteristic of the mechanical behaviour of the composite material considered. 

Contrary to the fibre, probabilistic failure concepts are applied to the entire volume of the matrix. This represents a major difference in modelling damage in fibre and matrix. In this case, a one-dimension failure criteria for the matrix takes the form: 



where _V_ 0 represents the original gage volume of the matrix and _V_ the actual volume. To describe the mechanical behaviour of the composite under off-axis loads, it is necessary to introduce a two-dimensional failure criteria to describe the matrix degradation. According to Sun and Yamada [16], this failure criteria can be expressed using a distribution function given by the following equation: 



where _FX_ , _FY_ and _FS_ are the probability functions expressed in the form of Weibull distributions: 





608 

F. DESRUMAUX, F. MERAGHNI AND M. L. BENZEGGAGH 



and σ11, σ22 are the maximum stresses and τ12 is the maximum shearing stress. Concerning the interfacial decohesion between fibre and matrix, statistical consideration is used on the linear combination of the interfacial stresses. For each step of calculation or state of damage, the interfacial stress tensor is evaluated using results of Mura and Chang [11,12]. The interfacial stress tensor is expressed from the stress inside the fibre σ _i_ and can be split up into two parts: normal stress (σ _N_ ) and tangential stress (τ): 



_n_ is the normal vector describing the equator of the fibre and _T_ is the interfacial stress vector defined by σ _in_ . The failure criterion used at the interface is a linear combination between the normal and the shear stress. This combination is called the Coulomb form and can be defined for each point 1 at the interface by: 



In this criterion, β and _Rl_ are two parameters, which are necessary to identify. They characterise the interface failure process. Measurement techniques concerning the interfacial strength at fracture have been proposed. For example, the pull-out test, involving a single filament embedded in a matrix block, is one of the most popular measurement techniques for evaluating the interfacial strength. Nevertheless, this form can be associated with a probabilistic approach for any point at the interface giving the following equation: 



_mi_ and _R_ 0 are the Weibull shape and scale parameters. It must be noted that the interfacial volume or length does not affect _Pinterf._ ( _R_ ). In fact, to take into account some geometric characterisation of the interface is a very difficult task. Thus, it is assumed that the interfacial volume can be regarded as constant and remain unchanged. The probabilistic failure functions depend on the local stress, Weibull modulus and geometric considerations. For the fibre the length is introduced, for the matrix the entire volume is used, and for the interface no geometric dimensions 

609 

_Generalised Mori-Tanaka Scheme to Model Anisotropic Damage_ 

are considered. Each probabilistic function taken at the interface, matrix or fibre governs the progressive introduction of the microdiscontinuities or microcracks representing the damge evolution. To homogenise fibre, matrix, and microcracks, the Mori-Tanaka scheme is applied. 

### **Mori-Tanaka Theory for Three-Phase System** 

With the Mori-Tanaka scheme, it is possible to predict the overall mechanical properties of fibrous composite material. Moreover, average internal stress inside fibres and inside the matrix can be calculated as well. In this section, only general results are given for a general two-phase material. For a comprehensive introduction to self-consistent models, the reader is referred to the book by Mura [9] and other related works [2,4–13]. 

If different orientations, shapes of fibres, or voids exist, then each heterogeneity class, with the same shape, orientation and mechanical properties will be denoted by the subscript _i_ . In fact, in a random discontinuous-fibre composite, the particulate phase will be partitioned into _N_ families. Fibres have the same orientation and shape inside each family. To take into account this orientation, it is necessary to introduce a 3-D rotation tensor. To stay in a two-phase material, the homogenisation process will be carried out in two steps. Firstly, the Mori-Tanaka scheme is applied on the matrix and microcracks to give a new damaged matrix. Secondly, fibres are introduced in this new damaged matrix which can be an anisotropic material. 

The first basic equation given by the Mori-Tanaka model is the overall effective stiffness estimate: 



where _Li_ is the localisation tensor defined by: 



_C_ 0 and _Ci_ are the stiffness tensor of the matrix and the phase _i_ , respectively. _Si_ is the Eshelby tensor, _fi_ is the volume fraction, defined for each family. _I_ is the fourth rank identity tensor. The stiffness tensors _Ci_ and the Eshelby tensors _Si_ of the reinforced phases are defined in the local coordinates of each phase or family. The global coordinates are the macroscopic solicitation direction. These coordinates are attached to Σ in Equation (14). This means that (Σ1, Σ2, Σ3, Σ12,…) is expressed in these global coordinates (1,2,3). 

In the case where the fibres are embedded in a general anisotropic matrix, it is 

610 

F. DESRUMAUX, F. MERAGHNI AND M. L. BENZEGGAGH 

necessary to evaluate the Eshelby tensor with a numerical method. The Eshelby tensor is given by the following surface integral, parameterised on the surface of the unit sphere [9]: 

where 





_a_ 1, _a_ 1 and _a_ 3 are the three principal axes of the ellipsoid. They are expressed in a rectangular Cartesian coordinate system which is directly attached to the fibre. ε _ijk_ is the permutation tensor and _C_ 0 the matrix stiffness tensor. ω and ζ3 are the two Gaussian points. ω is an angular position and ζ3 is the longitudinal coordinate. For detailed discussion of the determination of the Gaussian points and weight, please refer to the book by William [17]. 

When the matrix is an isotropic or transversally isotropic material, an analytical solution exists for Equation (9). For all the other cases, no explicit formula has been developed. Thus, the components of _Sijkl_ must be evaluated numerically. One numerical evaluation of _Sijkl_ has been developed by Lagoudas [10]. This numerical scheme is performed using the following Gaussian quadrature formula: 



where _A_ and _B_ are the number of points used for the integration over ζ3 and ω, _Wpq_ are the Gaussian weights. 

The second basic equation of Mori-Tanaka model is the evaluation of the microscopic state of stress in the matrix σ0 and inside an oriented family σ _i_ generated by the applied macroscopic stress Σ: 



and for the fibre: 

611 

_Generalised Mori-Tanaka Scheme to Model Anisotropic Damage_ 



Note that the internal stresses in the matrix σ0 or inside the fibre σ _i_ are assumed as average stresses. In fact the local perturbation in the matrix is described by an average disturbance in strain of the matrix due to the presence of all fibres. This is due to the average nature of the homogenisation techniques. Nevertheless, this aspect of the model is totally consistent with the probabilistic concept of the failure and hence to the reliability approach. 

### **Description of the Developed Model** 

The flow-chart depicted in Figure 2 represents a calculation algorithm of the proposed model. Each step of this algorithm is detailed in this section of the paper. When the composite material is subjected to a solicitation, fibres are supposed to break only by tension along their principal direction. A 2-D failure criterion is applied to the matrix at the microscopic scale. It is assumed that the matrix failure occurs in a plane and this degradation may introduce microcracks. The latter are transversally oriented to the maximum principal stress direction. For interface, damage cracks grow inside the matrix and transversal to the fibre direction by the interfacial decohesion. These local failure assumptions allow an easy description of damage mechanisms at the microscopic scale. The first computational step is the introduction of initial conditions. It is necessary to provide the microstructural characteristics of the studied material. These characteristics are geometric and mechanic. They are depicted in Tables 1 and 2. The strength of each fibre is defined according to a Weibull function given by Equation (2). 

In the case of randomly oriented fibre composite as well as for the case of particular direction of reinforcement, families or class of orientations must be introduced (one orientation per class or family). In other words and for the case of randomly oriented discontinuous fibre composite, the aggregate model is adopted and orientations are defined by _N_ families. Each family has a particular direction characterised by θ _i_ , _i_ ∈ [1,2,…, _N_ ]. At this stage, the overall stiffness tensor of the new damaged matrix is calculated. This new matrix consists of an equivalent homogenised material, matrix containing microcracks, generated by fibre, matrix or interface degradations. Its stiffness tensor is calculated using the Mori-Tanaka scheme. For each fibre family orientation embedded in the new matrix, the numerical evaluation of the Eshelby tensor is performed in the local coordinate system which makes an angle of θ _i_ with the principal coordinate system for the _i_ th orientation family. To evaluate numerically _S_ , it is necessary to express the stiffness ten- 



<!-- Start of picture text -->
Data input* Start<br>C_{0,C<br>df, Lf, Vf, Nfam<br>dμ, L�, V, Xmatrix Give the boundary conditions<br>Xfbr, σN, τ, β<br>mf, L0, mi Assign Weibull random number  Detailed step<br>mm, V0 to each fibre (σ) fibe i<br>This step is detailed farther **<br>Calculate elastic moduli of composite Čc, Calculate the damaged effective<br>average internal stress in the matrix σo,in the fibre σi and the linear stiffness of the new matrix Čm by theMori-Tanaka scheme<br>combination at the interface Ri<br>Čm = Cm + VOIDSfibres, matrix, interphase<br>Replace the broken<br>fibre by a void<br>no yes σi > (σb ribe i For each fibre orientation family,<br>numerical evaluation of the Eshelby tensor<br>global failure? no with the new matrix Čm<br>yes Estimate PMatrix (σ0)and PInterface (Ri) Calculate the damaged effective stiffness<br>of composite Čc by the Mori-Tanaka<br>scheme with the initial number of fibre<br>Introduce damage Accumulation minus the number of broken fibres<br>into the matrix with P(σ0) and P(Ri)<br>Estimate σ inside each fibre family<br>Increase the macroscopic stress and δ inside the new matrix.<br>∑=∑+d∑ Deduce σ , the state of stress inside<br>the real matrix.<br>Data output<br>Cc<br>and the global failure? no<br>Global<br>behaviour<br>of composite yes<br>material<br>End<br>*see Table 2<br><!-- End of picture text -->

**_Figure 2._** _Flow chart._ 

613 

_Generalised Mori-Tanaka Scheme to Model Anisotropic Damage_ 

**_Table 1. Mechanical properties for the used polyester._** 

||**Young’s Modulus**|**Strength**|**Density**|
|---|---|---|---|
|**Poisson Ratio**|**(MPa)**|**(MPa)**|**(g/cm**<sup>**3**</sup>**)**|
|0.36|3236.14|23.25|1.198|
|±0.00|±814.80|±7.18|—|



**_Table 2. Geometrical and mechanical parameters for the glass mat reinforced polyester._** 

|Fibre<br>(glass fibre)|Young’s modulus,_Ef_<br>Poisson’s ratio,ν_f_<br>Tensile strength,_Xfibre_<br>Weibull modulus,_mf_|68 000 MPa<br>0.25<br>2500 MPa<br>4.95|
|---|---|---|
||Gage length,_L_0|10 mm|
||Young’s modulus,_Em_|3236 MPa|
||Poisson’s ratio,ν_m_|0.36|
|Matrix<br>(polyester)|Tensile strength,_Xmatrix_=_Ymatrix_<br>Shear strength,_Smatrix_<br>Weibull modulus,_mx_=_my_|23.25<br>12<br>1.7|
||Weibull modulus,_ms_|1.7|
||Gage volume,_V_0|2000|
||Maximum normal stress,σ_N_|60 MPa|
|Interface|Maximum shear stress,τ|30 MPa|
|(glassE/PE) system|Weibull modulus|5.1|
||Rate between the normal and shear stress,β|0.5|
||Fibre diameter|_d_= 10µm|
||Fibre length|_L_= 25 mm|
|Fibre volume fraction|Class 1|_Vf_= 12%|
|in the composite|Class 2|_Vf_= 30%|



614 

F. DESRUMAUX, F. MERAGHNI AND M. L. BENZEGGAGH 

sor of the new matrix in local coordinate. A 3-D rotation tensor _T_ and the Reutor tensor _R_ are used in general classic form: 



where ~ denotes the damaged state (the damage stiffness tensor) and _T_ the rotation tensor around the third axis _X_ 3 (see Figure 1): 



and _c_ = cos(θ), _s_ = sin(θ). 

The new expression of the fourth order tensor _C_ 0 _Local_ was introduced in Equation (11) ( _C_ 0 _mnkl_ ) to express the Eshelby tensor in local coordinates. To homogenise all oriented fibres embedded in the new damaged matrix, the Eshelby tensors (for each orientaion family denoted by subscript _i_ ) must be expressed in the global coordinate with the help of the relation: 



The Mori-Tanaka scheme is used for the second time to evaluate the global stiffness tensor of composite material. Each internal stress is calculated, σ _i_ inside each fibre family and σ0 into the actualised matrix. On the basis of σ0 , the state of stress into the undamaged matrix σ0 is also deduced. This process at two levels allows us to stay in a two-phase material where the Mori-Tanaka scheme is always valid. For each fibre, the actual tensile stress σ _i_ is compared to the strength defined at the beginning of the computation process. If one or more fibres are broken, they are replaced by some microdiscontinuities, that is the stiffness tensor of one broken fibre is reduced to zero. This fibre is removed from the whole fibre and one void is introduced inside the matrix. This void has the same orientation and shape as the broken fibre. Contrarily to the model of Phoenix and Harlow [3], when a broken fibre occurs, it is replaced by a void. It is assumed that the reload affects only the undamaged fibres. To include this level of refinement in the model, the damaged fibre must be replaced by two undamaged fibres. The length for the two fibres is not equal and each piece of fibre represents a new class of heterogeneity. After a few broken fibres, the number of classes is so important that the calculation is too difficult (in Equation (9), _N_ is too large). Moreover, it concerns one and only 

615 

_Generalised Mori-Tanaka Scheme to Model Anisotropic Damage_ 

one fibre, consequently the effect on the entire structure stays moderate. In this case, the macroscopic stress is not increased and calculations are performed with actualised conditions: one void more and one fibre less for each broken fibre. Concerning the matrix degradation, the cumulative probability function [Equation (3) or (4)] is directly used. Under σ0, Equation (3) or (4) gives the microcracks density in the matix. These cracks have a particular shape and are transversely oriented to the maximum principal applied stress. To describe the damage mechanism at the interface, Equation (6) gives the microcracks density leading to the interfacial decohesion. These interfacial cracks have a particular shape and are transversely oriented to the fibre family, which is responsible for the interfacial decohesion. 

At this stage, the macroscopic stress can be increased and the process can be repeated until the final stage of damage evolution in the composite material. The final stage can be defined by a large quantity of microcracks. It is assumed that 30% of microcracks (in volume) is necessary to stop the calculation. Hence, two step homogenisation allows us to apply the Mori-Tanaka scheme to a three-phase system to take into account the microdiscontinuities. In addition, it is possible to take into account the interaction between all damage mechanisms at the local scale. Furthermore, there is no direct interaction between fibres and microcracks but this interaction is reached indirectly by the use of the new damaged matrix. This seems the optimal way to continue to use the Mori and Tanaka scheme in a three-phase material. The anisotropy induced by all damage mechanisms can be described by the model developed. Moreover, the chronology of damage events can be analysed. 

### **APPLICATIONS** 

### **Material Description** 

Glass mat reinforced polyester is extensively used in many different applications including transport, automotive and many other larger industrial structures. In this study, two classes of this material are investigated; these are referred to as 12% and 30% of fibre volume fraction. 

In order to investigate the mechanical properties of the matrix system constituting these composites, tensile tests are performed directly on the polyester specimens and results are summarised in Table 1 [Figure 3(a)]. These types of tests do not yield accurate matrix system properties because they do not account for the presence of sizing on the fibres and other manufacturing variables that affect the properties of the matrix system. This represents a real problem for all the micromechanical models. Each mechanical property for each component is different evaluated in-situ or apart (maybe except fibres). The tests on neat resin are not accurate but another technique doesn’t exist. This problem is more important con- 

616 

F. DESRUMAUX, F. MERAGHNI AND M. L. BENZEGGAGH 



<!-- Start of picture text -->
PE<br>PE<br>a<br>Class 1 Class 2<br>Class 1 Class 2<br>b C<br><!-- End of picture text -->

**_Figure 3._** _Specimen for the tensile test: (a) polyester, (b) mat class 1 and (c) mat class 2._ 

cerning the interface case where it is impossible to extract a piece of this material for tests and the push out, pull out or other tests must be carefully used. 

To apply the failure probabilistic considerations on the matrix as well as the interface, it is supposed that their failure is brittle (theory of the weakest bundle). On the basis of this assumption, Equations (2), (3), (4) and (8) can be used to define the damage mechanism of these constituents. Only fibre volume fraction varies. The other geometrical and mechanical parameters remain unchanged. These are described in Table 2. The interfacial decohesion is taken into account by the proposed model but to characterise the mechanical properties at the interface remains a very difficult task. In fact, the interfacial mechanical behaviour depends on manufacturing processes, fibre, matrix and interface characteristics. For these reasons, the interfacial parameters are considered as unknown and must be identified with some experimental tests. For example, a tensile test directly on the composite material must be performed. 

### **Results and Discussions** 

For both classes of composite material, tensile tests are performed and simulated on the randomly oriented fibre composite [the glass mat reinforced polyester, see Figures 3(a) and (b)]. Figures 4 and 5 show both simulated and experimental curves. For the first class of material (12%) shown in Figure 4, it is easy to note the good agreement between theoretical simulation and experimental results. As can 

617 

_Generalised Mori-Tanaka Scheme to Model Anisotropic Damage_ 



<!-- Start of picture text -->
120<br>100<br>80<br>30% of microcracks<br>60<br>Stre s  (MPa) 40<br>Experimental curves<br>Simulated curves<br>20<br>E22 E11<br>0<br>-1 -0.5 0 0.5 1 1.5 2 2.5<br>Strain (%)<br>Figure 4. Stress-strain curve for the class 1 material.<br>250<br>200 B va<br>30% of microcracks<br>150<br>100<br>Stre s  (MPa)<br>Experimental curves<br>50 Simulated curves<br>E22 E11<br>0<br>-1.5 -1 -0.5 0 0.5 1 1.5 2 2.5<br>Strain (%)<br><!-- End of picture text -->

**_Figure 5._** _Stress-strain curve for the class 2 material._ 

618 

F. DESRUMAUX, F. MERAGHNI AND M. L. BENZEGGAGH 

be seen in Table 3, there is an excellent correlation between the proposed model and experimental results for the elastic data. 

For the first simulation on class 1, interfacial properties have been identified. It is noted that the strength at the interface is greater than the matrix strength and less than the fibre strength (see Table 2). This can be explained by the fact that the interface represents a gradient of properties between the fibre and the matrix. Nevertheless, the interfacial properties are functions of manufacturing processes and other parameters which are not really defined. For these reasons, the interface is considered as a “black box” where normal debonding and shear slip are taken into account inside a maximum stress criterion. 

For the second simulation on class 2, only the volume fraction of fibres has been changed. In Figure 5, the curves of the experimental data are compared with analytical results. The simulated results overestimate the experimental ones whereas the agreement stays fairly good. 

This good agreement means that the model is able to describe the different damage mechanisms. These damage mechanisms are described by the microcrack density evolution. Figures 6 and 7 show this damage evolution. In two cases, it is possible to see that the damage initiation occurs in the matrix first and secondly it is the interfacial decohesion which governs the final failure of the composite material considered. It is noted that the maximum value of the matrix microcrack density for class 2 is smaller than the microcrack density for class 1. For the two classes of materials, the fibre degradation is not an important phenomenon. 

Using the micro-macro model, each damage mechanism can be interconnected. In other words, fibre degradation acts upon the matrix and the interfacial failure and vice versa. This aspect represents the power of the proposed model. 

The basic damage processes and their chronology during material deformations have been predicted by the developing model. But, there exists one experimental procedure which allows us to investigate the damage evolution at the local side. This procedure is based on acoustic emission and was found to be a useful damage investigation method and has been extensively used during tests for locating damage sources and following their progression notably for this kind of composite material [12]. 

**_Table 3. Comparison between model and experience for the class 1 material._** 

||**_E_11 =****_E_22**<br>**(MPa)**|**_E_33**<br>**(MPa)**|**_G_23 =****_G_13**<br>**(MPa)**|**_G_12**<br>**(MPa)**|�**12**|�**13 =**�**23**|
|---|---|---|---|---|---|---|
|Simulated|6493|4605|1459|2430|0.34|0.36|
|Experimental|6645|5373|1575|2517|0.35|0.40|
|Deviation between<br>exp. and sim.|2.29%|14.29%|7.38%|3.46%|2.86%|10%|



619 

_Generalised Mori-Tanaka Scheme to Model Anisotropic Damage_ 



<!-- Start of picture text -->
20%<br>18% Fibres<br>16% □ Matrix<br>14% △ Interface<br>12%<br>10%<br>8%<br>6% □<br>4%<br>Microcracks density (%)<br>2%0%<br>0.0 0.5 1.0 1.5 2.0 2.5<br>Longitudinal strain (%)<br>Figure 6. Damage evolution for each constituent for the class 1 material.<br>25%<br>020% Fibres<br> Matrix<br>△ Interface<br>15%<br>10% △<br>5%<br>Microcracks density<br>□ □<br>0 0.5 1.5 2 2.5<br>Longitudinal strain (%)<br><!-- End of picture text -->

**_Figure 7._** _Damage evoluation for each constituent for the class 2 material._ 

620 

F. DESRUMAUX, F. MERAGHNI AND M. L. BENZEGGAGH 

Figure 8 shows the acoustic emission for the class 1 material. The sensor measures are made between 100 kHz and 1 MHz. After amplification, the signal is treated. The interval [30..100 dB] is partitioned into _N_ equal classes. In each class, the number of events is counted during the test. They confirm the damage chronology predicted by the developed model. For the macroscopic strain of 0.84% and 1.16%, the matrix microcracking is the lone damage mechanism. Interfacial decohesion occurs for the strain of 1.56% and 1.83% and for these macroscopic strains, there is a little fibre breakage. In Figure 6, the model predicts the interfacial decohesion after 1.25% of macroscopic strain. The acoustic emission confirms the chronology proposed by the model. 

In addition, Figures 9 and 10 represent the cumulative run of acoustic emission activity during damage progression and the total microcrack density plotted versus the macroscopic strain. The total microcrack density is the sum of fibre, matrix and interfacial microdiscontinuities density. These curves represent supplementary information concerning the damage evolution. 

Finally, the developed model is able to predict the strength of composite material. Figure 11 illustrates this point where the strength is plotted versus the volume fraction of fibre, both simulated and experimental data are depicted. The model overestimates the strength of composite material. When the volume fraction of fibres increases, all parameters stay unchanged. In fact, it is well known that the interface quality depends on the volume fraction of fibre. Moreover, the manufactur- 



<!-- Start of picture text -->
900<br>800 Macroscopic strain<br>700 2 0,84 %<br>600 。1,16%<br>500 1,56%<br>1,83%<br>400<br>à<br>Number of events<br>300<br>200<br>100<br>0<br>0 20 40 60 80 100 120<br>Matrix Microcrack Interfacial Fibre / matrix Fibre<br>microcrackingroowih decohesion friction breakage<br>Amplitude (dB)<br><!-- End of picture text -->

**_Figure 8._** _Amplitude intervals and assignment of damage mechanisms: experimental schematic for the class 1 material._ 

621 

_Generalised Mori-Tanaka Scheme to Model Anisotropic Damage_ 



<!-- Start of picture text -->
6.E+05 1<br>Cumulative run of AE 0.9<br>5.E+05<br>-0- Microcrack density 0.8<br>0.7<br>4.E+05<br>0.6<br>3.E+05 0.5<br>Cumule<br>0.4<br>2.E+05 Voids volume fraction<br>0.3<br>0.2<br>1.E+05<br>0.1<br>0.E+00 0<br>0 0.5 1.5 2 2.5<br>Longitudinal strain (%)<br>Figure 9. Increase in total microcracks density and total event for class 1 material.<br>8.E+05 1<br>7.E+05 0.9<br>Cumulative run of AE<br>0.8<br>6.E+05  Microcrack density<br>0.7<br>5.E+05<br>0.6<br>4.E+05 0.5<br>Cumule<br>3.E+05 0.4<br>Voids volume fraction<br>0.3<br>2.E+05<br>0.2<br>1.E+05<br>0.1<br>0.E+00 0<br>0 0.5 1 1.5 2 2.5<br>Longitudinal strain (%)<br><!-- End of picture text -->

**_Figure 9._** _Increase in total microcracks density and total event for class 1 material._ 

**_Figure 10._** _Increase in total microcracks density and total event for class 2 material._ 

622 

F. DESRUMAUX, F. MERAGHNI AND M. L. BENZEGGAGH 



<!-- Start of picture text -->
250<br>200<br>Simulated<br>Experimental<br>150<br>100<br>Strength (MPa)<br>50<br>0<br>0 5 10 15 20 25 30 35 40<br>Fibre volume fraction Vf (%)<br><!-- End of picture text -->

**_Figure 11._** _Ultimate strength evolution (_ σult _) with the fibre volume fraction._ 

ing process implies a limit value for the volume fraction of fibres. From this value, areas exist where the resin is absent and fibres are “dry.” Moreover, voids induced by manufacturing are more and more important. The proposed model doesn’t take into account these phenomena. Thus, the error is foreseeable. Nevertheless, the very large reliability in the experimental data (around 15%) reduces the importance of the error between model and test data. Consequently, these phenomena justify the inaccuracies between experimental and simulated data for some large values of fibre volume fraction. 

### **CONCLUSION** 

A new model has been developed to predict the overall behaviour of a random discontinuous fibre composite. This model is based on a micromechanical approach coupled to probabilistic failure criteria. It has been introduced at the local scale to take into account the interfacial debonding, the matrix and fibre degradations. The damage growth is simulated by the evolution of fibres and microcracks volume fractions ( _Vf_ and _V_ µ). Moreover, with the orientation of microcracks, it is possible to describe the anisotropy induced by the damage mechanism at the local scale. 

The homogenisation process in two steps has permitted the use of Mori and Tanaka scheme for a three-phase material (fibres, matrix and microcracks). Even if the local perturbation owing to the coexistence of matrix microcracks does not 

623 

_Generalised Mori-Tanaka Scheme to Model Anisotropic Damage_ 

act directly upon the fibres, the interaction between fibres and microcracks is assumed realised by the use of the new damaged matrix. 

The local damage mechanisms are well predicted and the use of the acoustic emission amplitude analysis confirm this conclusion. Because a correlation exists between the microscopic damage processes and the acoustic emission amplitudes, this has permitted the evaluation of their contributions in the material failure. 

The good agreement between the theoretical results and the experimental data has been noted on the tensile curves. To replace the broken fibre by a void seems to be a very strong hypothesis. Nevertheless, to replace the fibre by reinforcement having reduced properties (or null) is a classical method [18]. Because random discontinuous fibre composites are considered the fibre breakage is not the dominant damage mechanism. To corroborate this solution, it is necessary to perform other tensile tests on unidirectional composites. 

Finally, the use of micromechanical modelling coupled with statistical failure criteria seems to be an efficient method to model the overall behaviour of composite materials and to describe the initiation and the chronology of damage mechanisms at the microstructure scale. 

### **REFERENCES** 

1. J.F. Arnould. 1982. Etude de l’endommagement des matériaux composites par décohésion fibre-matrice. _C.R. JNC_ 3 Paris: 159–169. 

2. T-W. Chou. 1992. Microstructural design of fiber composites. Cambridge Solid State Science Series, Cambridge University Press (GB), ISBN: 0-521-35482-X, 99–168. 

3. D. G. Harlow and S. L. Phoenix. 1978. The chain of bundles probability model for the strength of fibrous materials I: Analysis and conjectures. Journal of Composite Materials, 12: 195–214. 

4. J. Fitoussi, G. Guo and D. Baptiste. 1998. A statistical micro mechanical model of anisotropic damage for SMC composites. Composites Science and Technology, 58: 759–763 G.B. 

5. Y. Benveniste. 1987. A new approach to the application of Mori-Tanaka’s theory. Mechanics of Materials, 6: 147–157 North-Holland. 

6. T. Chen, G. J. Dvorak and Y. Benveniste. 1992. Mori-Tanaka estimates of the overall elastic moduli of certain composite materials. Journal of Applied Mechanics, 59: 539–546. 

7. S. Nemat-Nasser and M. Hori. 1993. Micromechanics: Overall properties of hetergeneous materials. North-HollandSeriesinApplied Mathematicsand Mechanics, Vol. 37, ISBN 0-444-89881-6. 

8. T. Mori and K. Tanaka. 1973. Average stress in matrix and average elastic energy of materials with misfitting inclusion. Acta. Metal., 21: 571. 

9. T. Mura. 1982. Micromechanics of defects in solids. Martinus Nijhoff, la Hague. 

10. A.C. Gavazzi and D.C. Lagoudas. 1990. On the evaluation of Eshelby’s tensor and its application to elastoplastic fibrous composites. Computational Mechanics, 7: 13–19. 

11. T. Mura and P.C. Cheng. 1977. The elastic field outside an ellipsoidal inclusion. ASME Journal of Applied Mechanics, 44: 591–594. 

12. F. Meraghni, C.J. Blakeman and M.L. Benzeggagh. 1996. Effect of interfacial decohesion on stiffness reduction in a random discontinuous fibre composite containing matrix microcracks. Composites Science and Technology, 56: 541–555. 

13. F. Meraghni and M. L. Benzeggagh. 1995. Micromechanical modelling of matrix degradation in randomly oriented discontinuous fibre composites. Composites Sciences and Technology, 55: 171–186. 

624 

F. DESRUMAUX, F. MERAGHNI AND M. L. BENZEGGAGH 

14. M.R. Wisnom. 1991. Relationship between strength variability and size effect in unidirectional carbon fibre/epoxy. Composites, 22: 47–52. 

15. J.W. Hitchon and D.C. Phillips. 1978. The effect of specimen size on the strength of CFRP. Composites, 9: 119–124. 

16. C.T. Sun and S.E. Yamada. 1978. Strength distribution of a unidirectional fibre composite. Journal of Composite Mateirals, 12: 169–176. 

17. H. William. 1989. Numerical recipes in Fortran: The art of scientific computing. Cambridge University Press, N.Y., 121–126. 

18. C. G’sell and J.M. Haudin. 1995. Introduction à la mécanique des polymères. Institut National Polytechnique de Lorraine, 345–393, ISBN 2-905267-22-4. 

