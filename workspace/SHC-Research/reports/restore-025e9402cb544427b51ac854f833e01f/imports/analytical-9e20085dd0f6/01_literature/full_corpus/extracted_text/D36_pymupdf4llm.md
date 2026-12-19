Composite Structures 284 (2022) 115137 

## ELSEVIER 

Contents lists available at ScienceDirect 

### Composite Structures 

journal homepage: www.elsevier.com/locate/compstruct 



<!-- Start of picture text -->
STRUCTURES<br><!-- End of picture text -->

0 

#### XFEM crack growth virtual monitoring in self-sensing CNT reinforced polymer nanocomposite plates using ANSYS 

###### L. Rodríguez-Tembleque<sup>a,∗</sup> , J. Vargas<sup>a</sup> , E. García-Macías<sup>b</sup> , F.C. Buroni<sup>a</sup> , A. Sáez<sup>a</sup> 

a _Escuela Técnica Superior de Ingeniería, Universidad de Sevilla, Camino de los Descubrimientos s/n, Sevilla 41092, Spain_ 

b _Escuela Técnica Superior de Ingeniería de Caminos, Canales y Puertos, Universidad de Granada, Campus Universitario de Fuentenueva, Granada 18071, Spain_ 

A R T I C L E I N F O 

###### A B S T R A C T 

_Keywords:_ Crack growth XFEM Crack detection Damage identification Nanocomposites 

This paper presents an eXtended Finite Element Method (XFEM)-based numerical scheme to compute electrical resistivity changes caused by the presence of cracks and the crack growth. Using the commercial finite element package ANSYS, the virtual continuous monitoring of the structure is solved in two steps. First, the strain response of the cracked composite domain is computed by means of the XFEM. In the second step, the electrical conductivity of the piezorresistive elements located in the domain are updated according to the strain state and the electric resistance between two electrodes of the damaged plate is computed. The comparison with the electric resistance measured for the undamaged plate allows us to detect the presence of a crack and its severity. Moreover, the crack growth process can be also monitored via the electric resistance increments. Several numerical studies are provided to show the capabilities of this computational framework. 

###### **1. Introduction** 

Carbon NanoTube (CNT) reinforced composite (CNTRC) materials are receiving enormous attention from the scientific and engineering communities in recent years. Following the widespread in CNT research that started during the early 1990s and the subsequent investigations on its potential industrial applications, CNT production capacity has increased exponentially in later years and the advances in CNT synthesis and functionalization have allowed its effective use in many fields, ranging from the biomedical or automotive industries to aerospace applications [1–5]. 

From a mechanical point of view, numerous studies reveal how the addition of small quantities of CNT to polymers or precursor resins leads to a significant increase in the stiffness and strength of the resulting CNTRC. Furthermore, fracture toughness and fatigue performance of the CNTRC also improves without compromising other mechanical properties. For instance, Gojny et al. [6] reported relevant improvements of strength (+10%), stiffness (+15%) and fracture toughness (+43%) when adding 0.5 _𝑤𝑡_ % of amino-functionalized Double-Walled CNTs to an epoxy matrix. Similarly, Hsieh et al. [7] observed how the addition of 0.5 _𝑤𝑡_ % of Multi-Walled CNTs (MWCNTs) to a thermosetting epoxy polymer increased the measured fracture energy from 133 to 223 J/m<sup>2</sup> , whilst the threshold strain–energy release rate also increased from 24 J/m<sup>2</sup> to 73 J/m<sup>2</sup> . The review paper by Domun et al. [8] collects many of the available data – prior to 2015 – reporting the improvement on the mechanical properties of nanomaterial toughened composites. 

Furthermore, CNTs are electrically conductive fillers that have the ability to confer to the polymeric CNTRC with conductive properties that, otherwise, would be absent in the neat matrix. CNTs take advantage of their large aspect ratio to form percolative-type conducting networks, all of it at low CNT concentrations [9]. For instance, the review work by Bauhofer and Kovacs [10] reports maximum conductivities of 10,000 S/m for PMMA containing 10 _𝑤𝑡_ % treated SWCNT, while conductivities up to 100 S/m were observed for a polyethylene matrix doped with 1 _𝑤𝑡_ % MWCNT. In this manner, the resulting electrically conductive networks induce a piezoresistive behavior on the CNTRC. Such enabled strain self-sensing capability entails this new class of composites as good candidates for their use in Structural Health Monitoring (SHM) applications. Many studies are scattered in the scientific literature that take advantage of this feature, from cement- to polymer-based composites [11–18]. Of course, enhancement of the electro-mechanical properties of the CNTRC depends on several key factors, like the type of CNT, their alignment, achieving a homogeneous dispersion, the CNT aspect ratio or the CNT interfacial interaction with the matrix, to mention a few. Along these lines, recent advances in fabrication techniques are oriented towards ensuring the scalability and sensing repeatability of such CNTRC, so that they become a real alternative for SHM. 

At any event, research efforts have not only focused on manufacturing processes, but also on developing reliable numerical simulation 

> ∗ Corresponding author. 

> _E-mail address:_ luisroteso@us.es (L. Rodríguez-Tembleque). 

> https://doi.org/10.1016/j.compstruct.2021.115137 

> Received 5 June 2021; Received in revised form 15 November 2021; Accepted 19 December 2021 

> Available online 6 January 2022 

> 0263-8223/© 2022 Elsevier Ltd. All rights reserved. 

_L. Rodríguez-Tembleque et al._ 

_Composite Structures 284 (2022) 115137_ 

tools that assist in predicting the electro-mechanical behavior and the failure of CNTRC components during their service life. In the literature, several numerical approaches permit to simulate crack-type defects in composites. However, within the context of CNTRC for SHM, it is crucial that those methods allow anticipating: (i) how the presence of cracks (and their growth) will affect the CNTRC structural integrity — from a mechanical point of view; and (ii) how such presence will modify its sensor — electrical resistivity-capabilities. This will be precisely the main objective of the paper: developing a computational framework to simulate numerically crack growth in CNTRC. To this end, the eXtended Finite Element Method (XFEM) [19–21], as implemented in the commercial finite element analysis software ANSYS [22], will be used in conjunction with the coupled-field piezoresistive and electrostatic elements available in the ANSYS element library. The XFEM extends the conventional finite element method to account for cracks, based on the concept of partition of unity. Basically, this technique enriches the degrees of freedom in the model with additional displacement functions that account for the jump in displacements across the crack discontinuity. In this way, cracks can be modeled in XFEM without explicitly meshing the crack surfaces and it further allows for arbitrary crack growth within the existing mesh, without the necessity of remeshing. 

Although previous works have applied XFEM for fracture analysis in CNTRC, they have focused on simulating the mechanical problem, but have not tackled the effect of crack growth on the electrical conductivity of self-sensing CNTRC polymer plates. For instance, Joshi et al. [23] analyzed the effects of tensile loading on crack propagation in CNTRC using X-FEM together with contour integral technique to evaluate the stress intensity factor and J-integral. Eftekhari et al. [24] developed an XFEM-multiscale approach to investigate the mechanical properties and fracture behavior of carbon nanotube (CNT)-reinforced concrete. Sahoo et al. [25] proposed an XFEM-based scheme to evaluate the effective elastic properties of 3-D full five-directional braided composites. More recently, Negi et al. [26] utilized the XFEM to conduct the study of crack growth in a thin rectangular plate containing an edge crack and a center crack and, subsequently, extended their approach to analyze the effect of additional defects in the form of voids and inclusions in the material [27]. Liu et al. [28] investigated the mechanical behavior and extra-strengthening and elongation increase mechanisms of CNT/Al-Cu-Mg nanocomposites with the aid of highresolution digital image correlation (DIC) and XFEM. Ebrahimi [29] developed new enrichment functions for CNTRC, using a new local finite element characteristic equation for multi-material orthotropic composite domains. For stationary cracks, the authors analyzed in a previous work [30] the crack-induced electrical resistivity changes in CNTRC by implementing a dual Boundary Element formulation combined with a finite differences scheme. 

On the other hand, Shindo and coworkers realized several studies using the classical FEM displacement-based formulation, as implemented in the commercial finite element code ANSYS, to analyze the behavior of cracked CNTRC and further conducted the experimental validation of the results [31–34]. In Kuronuma et al. [31], the authors presented results for tensile tests on single-edge cracked plate specimens of CNT/polycarbonate composites, aimed at estimating the critical loads for fracture instabilities, and further conducted elastic– plastic finite element simulations of the tests to evaluate the J-integrals corresponding to the experimentally determined critical loads. Later, Kuronuma et al. [32] generalized this study to analyze the fatigue crack growth response of CNT/polycarbonate composites. While these works just focused on the mechanical response of cracked CNT-based polymer composites, subsequent papers tackled also their electrical resistance behavior [33,34]. Shindo et al. presented in [33] the results of tensile tests performed on single-edge cracked plate specimens of CNT/polymer composites, where the electrical resistance change of the specimens was monitored. As in Refs. [31] and [32], numerical simulation using ANSYS was conducted to numerically replicate the obtained experimental mechanical results, whilst to simulate the 

electrical behavior of the cracked specimen, the authors developed and analytical model based on the definition of effective conductive pathways that directly related the change in the composite specimen electrical resistance to the crack extension and geometrical features of the specimen. In this manner, the electrical problem is not solved using FEM, but substituting the results of the mechanical FEM simulation (crack extension) into the proposed analytical formula, with good correlation between the experimental and numerical results. These approach was later extended by Takeda et al. [34] to mixed-mode I/II loading. 

A recent review paper by Yadav et al. [35] summarizes some of the previous contributions in the scientific literature on the topic of fracture analysis of CNTRC for structural applications. 

In this paper, a numerical XFEM-based framework is proposed to analyze crack-growth in CNT reinforced polymer composites that accounts for both the mechanical and piezoresistive behavior of the CNTRC. The objective is twofold: employing the numerical scheme to analyze how the crack affects the CNTRC mechanical integrity of the composite and further assess how its sensor performance is affected by cracking. To this end, the ANSYS software will be employed. The constitutive electro-mechanical modeling of the CNTRC composite follows a two-step procedure [17,30]: (1) in a first step, the homogenization of the mechanical properties is conducted using a double-inclusion mean-field approach; (2) whilst the second step addresses the homogenization of the electrical conductivity and piezoresistivity properties, by implementing the model previously proposed by García-Macías et al. [36] and Buroni and García-Macías [37]. The parameters of this micromechanics model are adjusted in order to fit experimental results available in the literature [17]. Once the constitutive parameters are defined, the XFEM – as implemented in ANSYS – is employed to solve the mechanical problem and compute the strain state in the cracked domain. Subsequently, strains are related to local changes in piezoresistivity, so that an additional non-homogeneous electrical conductivity problem has to be addressed. For this purpose, coupled-field elements are used. In this manner, we can correlate the crack-growth in the CNTRC with the electrical resistance change measured between electrodes. The proposed numerical framework is first validated for stationary cracks and later applied to several crackgrowth configurations. The conducted numerical studies reveal that the presence of the crack and its growth significantly modify the electrical behavior and self-sensing capability of the CNTRC. The remainder of the paper is organized as follows: Section 2 summarizes the micromechanics approach adopted to model both the mechanical and piezoresistive behavior of the CNT reinforced polymer. Section 3 presents and discusses the details of the computational XFEM-based framework implemented in ANSYS to analyze the electromechanical behavior of fractured CNTRC, both under stationary and crack-growth conditions. In Section 4, some numerical results are presented and discussed, in order to investigate the influence that the presence of a crack – and its growth – has in the sensory performance of the CNTRC. Section 5 closes the paper by summarizing the most relevant conclusions of this study. 

###### **2. Micromechanics modeling of the electromechanical properties of MWCNT/epoxy nanocomposites** 

In the notation hereafter, blackboard-bold and bold letters are used to denote fourth-order (A) and second-order tensors ( **𝐀** ), respectively. Colon notation is used to indicate the inner product between two fourth-order tensors (A ∶ B) _𝑖𝑗𝑚𝑛_ ≡ _𝐴𝑖𝑗𝑘𝑙𝐵𝑘𝑙𝑚𝑛_ . 

###### _2.1. Elastic properties_ 

The elastic properties of MWCNT/epoxy nanocomposites are estimated in this work by adopting a core–shell interphase model [38,39]. This approach embodies the filler/matrix interfacial properties through 

2 

_Composite Structures 284 (2022) 115137_ 

###### _L. Rodríguez-Tembleque et al._ 

finite elastic coatings with constant thickness _𝑡_ surrounding the fillers (see Fig. 1). The composite is thus conceived as a three-phase composite, including the matrix, inclusions, and interphases with elastic tensors C _𝑚_ , C _𝑝_ and C _𝑖_ , respectively. Following the double-inclusion method by Hori and Nemat-Nasser [40], the effective stiffness tensor of a Representative Volume Element (RVE) of a MWCNT/epoxy composite can be obtained as: 





where _𝑓𝑝_ , _𝑓𝑖_ , and _𝑓𝑚_ denote the volume fractions occupied by fillers, interphases ratio, and the matrix phase, respectively. Angle brackets ⟨⋅⟩ in Eq. (1) indicate orientational average in the space formed by Euler angles _𝛾_ and _𝜃_ shown in Fig. 1. Interfaces in MWCNT/epoxy composites are characterized by weak van der Waals (vdW) forces, which may be assimilated as penetrable soft interphases with volume fraction _𝑓𝑖_ [41,42]: 



where the term _𝜂_ = _𝑡_ ∕ _𝐷𝑒𝑞_ denotes the ratio between the thickness _𝑡_ and the equivalent diameter _𝐷𝑒𝑞_ of the interphases. The latter stands for the diameter of a sphere with volume equal to that of the particles. Given the aspect ratio of MWCNTs _𝑠_ = _𝐿𝑐𝑛𝑡_ ∕ _𝐷𝑐𝑛𝑡_ , with _𝐿𝑐𝑛𝑡_ and _𝐷𝑐𝑛𝑡_ being the filler length and diameter, respectively, _𝐷𝑒𝑞_ takes the form _𝐷𝑒𝑞_ = _𝐷𝑐𝑛𝑡𝑠_<sup>1∕3</sup> [41,42]. The term _𝑛_ ( _𝑠_ ) in Eq. (2) represents the sphericity of the fillers and is defined as: 

_𝑛_ ( _𝑠_ ) =<sup>2</sup><sup>_𝑠_2∕3 tan</sup><sup>_<u>𝜑</u>_</sup> (3) tan _𝜑_ + _𝑠_<sup>2</sup> _𝜑_<sup>_,_</sup> 

where _𝜑_ is given by _𝜑_ = arcos(1∕ _𝑠_ ). The concentration tensors in Eq. (1) for interphases and inclusions, A _𝑖_ and A _𝑝_ , respectively, can be expressed in terms of the corresponding dilute concentration tensors, A<sup>_𝑑𝑖𝑙_</sup> _𝑖_ and A<sup>_𝑑𝑖𝑙_</sup> _𝑝_<sup>,as:</sup> 





with 





and S being the mechanical Eshelby’s tensor for MWCNTs idealized as prolate ellipsoidal particles, and I the fourth-order identity tensor. Readers may refer to Ref. [43] for further details on the specific formulation of S. 

###### _2.2. Electrical conductivity_ 

Owing to the percolation-type behavior of CNT-based composites, their electrical conductivity experiences a sudden rise of several orders of magnitude when the filler concentration reaches the so-called percolation threshold, _𝑓𝑐_ . Below percolation ( _𝑓𝑝 < 𝑓𝑐_ ), electrons can only travel between CNTs through a quantum tunneling effect, also known as electron hopping mechanism. However, once the percolation threshold is achieved ( _𝑓𝑝_ ≥ _𝑓𝑐_ ), some fillers begin forming electrically conductive paths and both the electron hopping and the conductive networking mechanisms contribute to the composite’s conductivity [44, 45] as sketched in Fig. 2(a). The electron hopping mechanism can be 



<!-- Start of picture text -->
x3 xí<br>x2<br>x3<br>Interphase Dcnt<br>Lcnt<br>MWCNT<br>x2<br>γ<br>x1<br><!-- End of picture text -->

**Fig. 1.** Euler angles defining the relation between the orientation of a MWCNT in the local coordinate system, K<sup>′</sup> ≡<sup>{</sup> 0; _𝑥_<sup>′</sup> 1<sup>_𝑥_′</sup> 2<sup>_𝑥_′</sup> 3} and the global coordinate system, K≡<sup>{</sup> 0; _𝑥_ 1 _𝑥_ 2 _𝑥_ 3}. 

modeled in the shape of interphases with electrical resistivity given by the generalized Simmons’ formula [46]: 



with _𝑚_ and _𝑒_ being the mass and the electric charge of the electron, respectively, _𝜆_ the height of the tunneling potential barrier, _𝑎_ the contact area of the fillers, _ℏ_ the reduced Planck’s constant, and _𝑑𝑎_ the average inter-particle distance. The latter is usually approximated in a piecewise form [44] as _𝑑𝑎_ = _𝑑𝑐_ for _𝑓𝑝 < 𝑓𝑐_ , and _𝑑𝑎_ = _𝑑𝑐_ ( _𝑓𝑐_ ∕ _𝑓𝑝_ )1∕3 for _𝑓𝑝_ ≥ _𝑓𝑐_ , with _𝑑𝑐_ being the maximum filler separation at which tunneling penetration of electrons is possible. The thickness _𝑡𝑐_ and conductivity _𝜅𝑖𝑛𝑡_ of the conductive interphases, as well as the volume fraction _𝑓𝑒𝑓𝑓_ of the effective fillers (MWCNTs plus interphases) can be computed as [44,47]: 



On this basis, MWCNT/interphase ensembles can be modeled as equivalent rod-like particles with transversely isotropic conductivity (refer to [44,48] for further details), and the overall electrical conductivity of the composite can be estimated by the Mori–Tanaka method as [45,49]: 



with 





where subscripts _𝐸𝐻_ and _𝐶𝑁_ refer to the electron hopping and conductive networking mechanisms, respectively, and **_𝜿_** _𝑚_ is the conductivity tensor of the matrix phase. The term _𝜉𝑝_ in Eq. (10) denotes the fraction of percolated MWCNTs, which can be approximated as [50]: 



Quantities related to the electron hopping and the conductive network mechanisms in Eqs. (10)–(12) are computed considering filler aspect ratios _𝑠_ = _𝐿𝑐𝑛𝑡_ ∕ _𝐷𝑐𝑛𝑡_ and _𝑠_ = _𝐿𝑐𝑛𝑡_ ∕ _𝐷𝑐𝑛𝑡_ → ∞ [47], respectively. In particular, the electric field concentration tensors **𝐀** _𝐸𝐻_ and **𝐀** _𝐶𝑁_ in 

3 

_L. Rodríguez-Tembleque et al._ 

_Composite Structures 284 (2022) 115137_ 

##### (a) 



<!-- Start of picture text -->
Electron<br>hopping Electric field<br>e-<br>Kint<br>Percolating<br>network<br><!-- End of picture text -->

##### (b) 



<!-- Start of picture text -->
1l0(1+ε1)<br>x3<br>x1<br>l0(1+ε2)<br><!-- End of picture text -->

**Fig. 2.** (a) Schematic of the conductive mechanisms governing the electrical conductivity of MWCNT/epoxy nanocomposites. (b) Deformable cubic cell containing an embedded filler under a tri-axial strain state ( _𝜀_ 1 _, 𝜀_ 2 _, 𝜀_ 3). 

Eqs. (11) and (12), respectively, can be obtained from the general form of the concentration tensor **𝐀** [44]: 





with **𝐈** being the identity matrix. Assuming ellipsoidal inclusions with symmetry axis _𝑥_<sup>′</sup> 3<sup>,thecomponentsoftheEshelby’stensor</sup><sup>**𝐒**inEq.(15)</sup> read ( _𝑠>_ 1) [51]: 



###### _2.3. Piezoresistance modeling_ 

Within the framework of the previously overviewed micromechanics approach, it is possible to estimate the piezoresistivity properties of MWCNT/epoxy composites through the incorporation of strain-induced alterations of the electron hopping and conductive networking mechanisms. Specifically, three main effects are commonly recognized in the literature [36,52]: (i) volume expansion and reorientation of fillers, (ii) breakage of conductive paths, and (iii) variation of the inter-particle properties. The volume expansion and filler reorientation mechanisms can be simulated by the deformable cell model illustrated in Fig. 2(b). As shown by the authors in Ref. [36], dilation-induced effects are usually more influential than those due to distortion. In this case, when an _𝑙_ 0-sided cubic cell loaded with a MWCNT is subjected to an arbitrary dilation strain ( _𝜀_ 1 _, 𝜀_ 2 _, 𝜀_ 3), its volume changes from _𝑉_ 0 = _𝑙_ 0<sup>3</sup> to _𝑉_ = _𝑙_ 0<sup>3</sup> _<u>𝜀</u>_ 1 _<u>𝜀</u>_ 2 _<u>𝜀</u>_ 3, with _<u>𝜀𝑖</u>_ = 1 + _𝜀𝑖_ (see Fig. 2(b)). The deformation is primarily sustained by the matrix, which is considerably more flexible than the MWCNT, thereby the apparent filler content varies as: 



Additionally, the embedded MWCNT also experiences a reorientation as an result of the applied dilation, which can be defined as a variation of the Euler angles from ( _𝛾, 𝛽_ ) to ( _𝛾_<sup>′</sup> _, 𝛽_<sup>′</sup> ). The closed-form expression of the strain-dependent orientation distribution function (ODF) under general dilation strains, _𝛺_ ( _𝛾_<sup>′</sup> _, 𝛽_<sup>′</sup> ), was derived by the authors as [36]: 



No volume expansion is experienced by the composite when subjected to distortion, thereby the effective filler volume fraction remains unaltered and only filler reorientation takes place. Such reorientation effects can be estimated using a deformable cell model similar to the one previously shown in Fig. 2(b). In the particular case of shear strain _𝜀_ 32 in the cell _𝑥_ 2- _𝑥_ 3 plane, the authors reported in Ref. [36] the corresponding closed-form expression for the distortion-dependent ODF as: 



The filler reorientation induced by external mechanical strains reduces the randomness of the filler dispersion and, as a consequence, the percolation threshold increases. This effect can be accounted for by computing the percolation threshold _𝑓𝑐_ by means of the stochastic percolation model of Komori and Makishima [53], exploiting the straindependent ODFs reported in Eqs. (18) and (19) (refer to [36] for further details). Finally, mechanical strains may also affect the electron hopping mechanism through variations of the inter-particle distance _𝑑𝑎_ and the height of the potential barrier _𝜆_ . Some research works in the literature suggest that, at low strain levels ( _<_ 10<sup>−4</sup> ), these magnitudes vary linearly with strain as [54]: 



where subscript 0 relates the corresponding quantities to the unstrained system. The terms _𝐶_ 1 and _𝐶_ 2 are proportionality constants, usually obtained by fitting experimental data. 

In light of the formulation above, the relative change in resistivity of the plane-stress solids investigated hereafter can be related to the mechanical strain tensor **_𝜺_** as [36]: 



where _𝜌𝑖𝑗_ are the components of the resistivity tensor **_𝝆_** _𝑒𝑓𝑓_ = **_𝜿_**<sup>−1</sup> _𝑒𝑓𝑓_<sup>,</sup> and _𝜌_ 0 is the resistivity of the composite in the absence of mechanical strains. The terms _𝜆𝑖𝑗_ denote the piezoresistivity coefficients. Specifically, _𝜆_ 11 represents the longitudinal piezoresistive effect, _𝜆_ 12 relates the transverse piezoresistive effect, and _𝜆_ 44 describes the shear piezoresistive effect. Once the strain sensitivity curves are obtained ( _𝛥𝜌𝑖𝑗_ ∕ _𝜌_ 0), the piezoresistivity coefficients can be estimated as the slope of a linear regression (interested readers may refer to García-Macías et al. [36] 

4 

_L. Rodríguez-Tembleque et al._ 

_Composite Structures 284 (2022) 115137_ 

for further theoretical details). Alternatively, the piezoresistivity coefficients _𝜆𝑖𝑗_ can also be obtained in closed-form by applying the formulation for the modeling of piezoresistive fiber-reinforced composites with percolation-type behavior proposed by Buroni and GarcíaMacías [37] (further theoretical details can be found in [37], where open-source computer codes in MATLAB and Python languages with the corresponding implementation for the piezoresistive coefficient of CNT/epoxi composites are also presented). 

###### **3. Virtual crack growth monitoring of cracked nanocomposite panels** 

###### _3.1. Mechanical problem solution_ 

Consider a homogeneous and isotropic two-dimensional domain containing pre-existing cracks under complex loading state. Two kind of problems are considered: _stationary crack problems_ and _crack-growth problems_ . Upon growing, a planar crack under the mixed mode possibly kinks at a certain angle from its original plane. This angle depends on the mixticity degree, or in other words, on the relative amount of mode II to mode I loading. Then, we can say that two criteria are required in order to decide if: (i) a pre-existing crack will grow, and if it does, (ii) in which direction. In order to model this complex mechanical problem appropriate computational methodologies are required. As mentioned at the introduction, XFEM technique is selected in this work. In this subsection we briefly review the key points for the analysis of mixedmode cracking problems by means of XFEM methodology implemented in ANSYS Mechanical APDL 19.2 [22]. 

###### _3.1.1. Direction of the kink_ 

A propagating crack seeks the path of maximum driving force, so under mixed-mode it needs not to be confined to its initial plane. In the framework of a cohesive crack model, a crack-growth criterion must be specified for newly cracked cohesive segments to initiate ahead of the existing cracks [22]. In the literature, there exists several methods in order to decide which direction the kink crack takes, based both on energy or on stresses. However in ANSYS Mechanical APDL 19.2 implementation [22] only two criteria are available: maximum circumferential stress criterion and circumferential stress criterion based on _𝜎𝑟𝜃_ = 0. In this work the criterion by Erdogan and Sih [55] is selected, who by looking to experimental data propose that the kink angles are well predicted by the plane with the _maximum circumferential stress_ when sweeping around the crack tip. Up to discretization issues, both methods yield the same result. 

###### _3.1.2. Crack growth criterion_ 

For a _growing crack_ , the XFEM formulation, as implemented in the commercial finite element package ANSYS Mechanical APDL 19.2 [22] does not account for the presence of singularities at the end of the cracks, then classical criteria based on Stress Intensity Factors are not available. Consequently, once the crack path is decided with above criterion, a mode I cohesive growth is herein considered. When the crack-growth criterion is reached ahead of the crack, new cohesive segments are introduced in the elements ahead of the current crack front, and crack propagation evolves. The new crack segments are such that they fully cut the elements ahead of the crack. The crack propagates at the rate of only one element at a time. 

Fracture cohesive processes initiate at a given critical value of the normal stresses, _𝜎𝑚𝑎𝑥_ (see Fig. 3). As the normal displacement between the two surfaces of the cracked segment increases, the cohesive stresses in the cracked segment gradually decrease to zero as the deformation progresses. The decay of the cohesive stresses is modeled based on a rigid linear cohesive law [56]. Fig. 3 shows the linear evolution of the stresses in the newly cracked segments. The value of _𝜎𝑚𝑎𝑥_ is taken from 



<!-- Start of picture text -->
↑<br>σmax A<br>C<br>B<br>0<br>dn<br><!-- End of picture text -->

**Fig. 3.** Linear evolution of the stresses in the newly cracked segments: the cohesive stresses in the cracked segment from A to B whereas the unloading and reloading path at any point C follows the path C-O. 

the fracture energy expression: 



where _𝐺𝐶_ is the fracture energy and _𝛿𝑛_ is the normal displacement jump at the completion of debonding. A detailed explanation about the values of the parameters considered in the cohesive law and the Eq. (22) will be presented in the following section. 

###### _3.1.3. XFEM formulation_ 

It is well known that the XFEM provides a mesh independent approximation for the non-smooth mechanical problems with discontinuous and singular solutions, therefore it has been widely used in fracture mechanics simulations since the pioneering works of Belytschko et al. [19–21], Möes and Belytschko [57], Sukumar et al. [58] or Fries and Belytschko [59]. 

For _stationary crack analysis_ , XFEM makes use of local enrichment functions to model the displacement field near the crack face (discontinuous field) and crack tip (asymptotic field). For instance, in two-dimensional crack modeling, the approximate displacement field for a four-nodes element can be expressed as [19,20]: 



where **𝐮** _𝑖_ represents the nodal displacements vector, _𝑁𝑖_ ( _𝑋_ ) denotes the conventional nodal shape functions, _𝐻_ ( _𝑋_ ) stands for the Heaviside step function which takes values −1 or +1 depending on which side of the crack the sampling point is located, **𝐚** _𝑖_ is the enriched nodal degrees of freedom vector accounting for the jump in displacements, _𝐹𝑗_ ( _𝑋_ ) are the crack-tip enrichment functions and **𝐛**<sup>_𝑗_</sup> _𝑖_<sup>isthenodaldegreesof</sup> freedom vector accounting for the crack-tip singularity (see Fig. 4(a)). The asymptotic crack-tip enrichment functions _𝐹𝑗_ ( _𝑋_ ) are derived from the analytical solution of stress and displacement fields near the crack tip area. See for instance Refs. [19,58] for their expressions in isotropic materials: 



with ( _𝑟, 𝜃_ ) being the coordinates of a polar coordinate system with the origin centered at the crack tip. The interested reader is referred to Ref. [60] for the expressions of _𝐹𝑗_ in anisotropic elastic materials, or Refs. [61] and [62] for piezoelectric and magnetoelectroelastic materials, respectively . The use of these special elements allows us 

5 

_L. Rodríguez-Tembleque et al._ 

_Composite Structures 284 (2022) 115137_ 



<!-- Start of picture text -->
f(X) ><br>f(X) < 0<br>Phantom nodes<br>User-defined nodes<br>(a) (b)<br><!-- End of picture text -->

**Fig. 4.** (a) Crack terminating inside the element. (b) Crack terminating at the edge of the element. 

to handle the crack tip asymptotic stresses in a straightforward manner, eliminating the need to remesh crack-tip regions when further conducting crack-growth simulations. 

In this paper, the XFEM formulation, as implemented in the commercial finite element package ANSYS [22], is employed. To this end, ANSYS considers the following two methods: 

- (i) Singularity-Based Method (SBM): the displacement functions in the FEM formulation are enhanced by introducing both the additional enrichment functions that capture the displacement jumps across the crack surfaces and the crack-tip singularities. SBM corresponds to the formulation sketched in Eq. (23). This will be the approach employed for the stationary crack analysis next presented. For this purpose, the four-nodes ANSYS element _PLANE-182_ is considered under plane stress element behavior. 

- (ii) Phantom-Node Method (PNM) [63–66]: this method accounts only for the displacement jumps across the crack faces, while ignoring the crack-tip singularity contribution. This will be the approach employed in this paper to analyze static crack-growth problems. In the PNM, the crack-tip has to be located at the edge of a finite element and the displacement approximation for a four-nodes _PLANE-182_ element becomes 



However, introducing phantom nodes superposed on the parent element nodes as shown in Fig. 4(b), the displacement function can be rewritten in terms of the displacements of the real nodes and the phantom nodes [63] as a superposed element that splits the parent element into two subelements 



In the expression above, _𝜏_ represents the pseudo-time step, **𝐮**<sup>1</sup> _𝑖_ and **𝐮**<sup>2</sup> _𝑖_<sup>arethenodaldisplacementsvectorsinsubelement1and</sup> 2, respectively, _𝑓_ ( _𝑋_ ) is the crack surface definition ( _𝑓_ ( _𝑋_ ) = 0: Fig. 4(b) shows how the active part of element 1 holds for _𝑓_ ( _𝑋_ ) _<_ 0 and consequently, the active part of element 2 holds for _𝑓_ ( _𝑋_ ) _>_ 0) and _𝐻_ ( _𝑥_ ) is the Heaviside step function 



Regarding the numerical integration over the enriched elements, ANSYS overcomes the discontinuity along the crack by partitioning the affected elements into sub-triangles, as Fig. 5 depicts (see for instance 



<!-- Start of picture text -->
crack-tip<br>element<br><!-- End of picture text -->

**Fig. 5.** Partition of elements cut by the crack into sub-triangles for numerical integration in ANSYS. 

Refs. [19,20] for details on how to deal with the numerical integration of the X-FEM enriched functions and overcome the difficulties associated to both the discontinuity along the crack and the singularity at the crack tip). 

###### _3.1.4. Fracture energy_ 

The addition of the MWCNTs into the epoxy results in a nanocomposite which exhibits enhanced strength and stiffness and, even more important, a significant increase in fracture toughness. These behaviors are for instance reported in Gojny et al. in [6], where the fracture toughness of CNT-based polymeric nanocomposites was investigated. They also showed that the highest value of fracture toughness was obtained when the CNTs were well dispersed in the polymer, as expected. 

More recently, Hsieh et al. [7] showed that the fracture toughness ( _𝐾𝐶_ ) and fracture energy ( _𝐺𝐶_ ) of the epoxy polymers increased steadily as the nanotube content was increased. They measured how the value of _𝐺𝐶_ increased from 133 J/m<sup>2</sup> (for the unmodified epoxy) to 223 J/m<sup>2</sup> by the addition of 0.5 _𝑤𝑡_ % of MWCNTs (see Table 1). Moreover, they observed in the fracture surfaces: river lines typical of brittle failures and the evidence which reveals the origin of the toughening mechanisms: nanotube pull-out and bridging can be clearly observed. Here, the mean pulled-out length is 7.8 μm, with a standard deviation of ±2 _._ 8 μm. Note that the MWCNTs are typically 120 μm long after 

6 

_L. Rodríguez-Tembleque et al._ 

_Composite Structures 284 (2022) 115137_ 



<!-- Start of picture text -->
Matrix<br>CNT<br>(a) (b) (c) (d) (e)<br>Failure mechanisms:<br>(a) Initial state of the MWCNT<br>(b) Debonding and pull-out of the MWCNT<br>(c) Rupture of the MWCNT<br>(d) Fracture of the outer layer and pull-out<br>of the inner layer of the MWCNT<br>(e) Bridging and partial interface<br>debonding of the MWCNT<br><!-- End of picture text -->

**Fig. 6.** Schematic description of possible fracture mechanisms of CNTs [6]: (a) Initial state of the CNT; (b) pull-out caused by CNT/matrix debonding in case of weak interfacial adhesion; (c) rupture of CNT — strong interfacial adhesion in combination with extensive and fast local deformation; (d) telescopic pull-out — fracture of the outer layer due to strong interfacial bonding and pull-out of the inner tube; (e) bridging and partial debonding of the interface — local bonding to the matrix enables crack bridging and interfacial failure in the non-bonded regions. 

###### **Table 1** 

|Fracture energy experimental|values [7].||||
|---|---|---|---|---|
|MWCNT (_𝑤𝑡_%)|0|0.1|0.2|0.5|
|_𝐺𝐶_(J/m<sup>2</sup>)|133|162|188|223|



sonication, so the measured average pulled-out length is much shorter than the nanotube length. Thus, the suggested sequence of events is that the nanotubes will first debond from the matrix to allow pullout. However, as the nanotubes are long and not straight, they rupture rather than pulling-out completely. Therefore, energy will be absorbed by debonding, by friction between the nanotube and the polymer as it is pulled-out and by fracture of the nanotubes. These works [6,7] also reported in their studies that the main observed toughening mechanisms were nanotube pull-out, plus debonding and plastic void growth (see Fig. 6). The sword-in-sheath pull-out could also be considered as a toughening mechanisms. For the sword-in-sheath breaking mechanism, the outer shell of the MWCNT fractures in tension and the inner shells pull-out from within it. However, as no shell were observed in the voids, the sword-in-sheath pull-out mechanism can be discounted. 

In this work, an addition of 0.5 _𝑤𝑡_ % of MWCNTs is next considered for our analysis. Therefore, assuming _𝐺𝐶_ = 223 J/m<sup>2</sup> for the fracture energy value and _𝛿𝑛_ = 7 _._ 5 μm for the normal displacement jump at the completion of debonding, the value of the maximum stress consistent with the Eq. (22) is: _𝜎𝑚𝑎𝑥_ = 60 MPa. 

###### _3.2. Electrical problem solution_ 

The electric resistance between two electrodes of the damaged nanocomposite domain can be computed and, by comparison with the electric resistance measured for the undamaged domain, we can detect the presence of a crack and its severity. For this reason, the electrostatic field in a non-homogeneous domain needs to be computed, in absence of space-charge density, by solving the partial differential equation, 

∇ ⋅ ( **_𝜿_** ∇ _𝜙_ ) = 0 _._ (28) 

This equation describes the electric potential ( _𝜙_ ) distribution within a given region _𝛺𝑒𝑙_ characterized by a non-homogeneous electric conductivity tensor **_𝜿_** , which can be computed as **_𝜿_** = **_𝝆_**<sup>−1</sup> where **_𝝆_** denotes the electrical resistivity tensor. 

Due to the piezoresistive behavior of the CNT-reinforced composite material, once the strains have been computed inside the domain and, therefore, the non-homogeneous electrical conductivity (or its inverse, the electrical resistivity) is known at each internal point, it is possible to solve the corresponding electric problem to characterize how the presence of the crack affects the electrical conductivity. According to Eq. (21), the relative resistivity changes ( **𝐫** = _𝛥_ **_𝝆_** ∕ _𝜌𝑜_ ) can be computed as: **𝐫** = **_𝜫𝜺_** . Consequently, the non-homogeneous electric resistivity tensor can be computed as discussed above [17,36], from: 



Adopting the electrodes configuration similar to the cracked plate presented in Fig. 7, one simple way to quantify the electric resistivity changes induced by the presence of a crack in the cracked plate would be to evaluate the electric resistance between electrodes ( _𝑅_ ) of the damaged plate and compare its value with the electric resistance measured for the undamaged plate ( _𝑅𝑜_ ). The electric resistance ( _𝑅_ ) of a plate of thickness _𝑡_ can be computed as 



where _𝛥𝜙_ = _𝜙_ 1 − _𝜙𝑜_ is the voltage difference recorded between electrodes and _𝐼_ is the electric current flowing through the plate, which may be computed from the electric flux density **𝐉** ( **𝐉** = − **_𝜿_** ∇ _𝜙_ ) as 



with _𝑡_ being the plate thickness. 

It should be emphasized that, even though the mechanical problem is homogeneous, due to the piezoresistive behavior of the MWCNT reinforced composite (i.e. elastic deformations cause electrical conductivities variations) and to the electrical-conductivity discontinuities produced by the crack, the electrical problem ((28)–(31)) has to be solved under non-homogeneous electrical conductivities conditions. We follow such a two-step algorithm, based on first solving the mechanical 

7 

_L. Rodríguez-Tembleque et al._ 

_Composite Structures 284 (2022) 115137_ 



<!-- Start of picture text -->
个个个个个个个 σyy<br>Electrode electric potential: Φ1<br>y L<br>y<br>α<br>a Jn = 0 α Jn = 0<br>x<br>x<br>L<br>分分分分分分分分分分分<br>Electrode electric potential: Φ0<br>L L<br>m<br>(a) (b)<br><!-- End of picture text -->

**Fig. 7.** (a) Cracked plate under uniform stress ( _̄𝜎𝑦𝑦_ ). (b) Electrodes position in the cracked MWCNT/epoxy composite plate. 



<!-- Start of picture text -->
Start<br>For every load step, solve and storage:<br>→ element solutions (ε, σ)<br>→the crack elements<br>Solve the mechanical problem via the the crack tip cordinates<br>XFEM (Phantom-Node Method)<br>For every load step:<br>→ Update the electric conductivity properties<br>ρ = ρ�(I + Π ε)<br>i-d = k1<br>Solve the electrical (Piezoresistive) → Update the electric conductivity properties for those<br>elements belonging to the crack<br>problem for every load step<br>→ Solve and storage the electric potential on nodes<br>0 = (� )  �<br>→ Storage the electric flux density in the electrodes<br>� � = f<br>For every load step, compute:<br>Compute the electric resistance → Electric current<br>between the electrodes 1 = Jn dA ≈ 7+JJntdx<br>for every load step<br>→ Electric resistance<br>φ1�φ0<br>End R = 1<br><!-- End of picture text -->

**Fig. 8.** Solution scheme. 

**Table 2** 

- _3.3. Crack growth monitoring based on resistance changes_ 

Effective electromechanical properties of the MWCNT/epoxy [17,41]. 

|wt%|_𝐸_(GPa)|_𝜈_|_𝜅_(Sm<sup>−1</sup>)|_𝜆_11|_𝜆_12|_𝜆_44|
|---|---|---|---|---|---|---|
|0.5|2.86|0.28|1_._22 × 10<sup>−2</sup>|6.84|7.99|1.19|



XFEM fracture problem and , subsequently defining the corresponding electrical problem because the current _ANSYS_ XFEM implementation does only support linear elastic isotropic material behavior (i.e., it does not directly support coupled field elements). 

The electrical problem is also solved by using the commercial finite element package _ANSYS_ . In this case, the _ANSYS_ element _PLANE-223_ is considered. This element supports the piezoresistive physic, among others. The information about the elements which are located in the crack is transferred from an output file generated by the mechanical problem solution. 

The following solution scheme is proposed in order to monitor the crack growth based on electrical resistance changes. The three main steps are summarized in Fig. 8 and consist in: 

- I. Solve the quasi static crack-growth analysis using the PNM. For every mechanical load step, the crack elements and the tip coordinates are stored in an output file which will be considered in the step II. 

- II. For every mechanical load step, we should solve an electrical (piezoresistive) problem considering the same element mesh and element numbering as the step I. As the crack elements numbers are known from the previous step, we can deactivate these elements to take into account the discontinuity in the electric field caused by the crack. In time step, the electric piezoresistive properties are updated from the mechanical strains computed in 

8 

_L. Rodríguez-Tembleque et al._ 

_Composite Structures 284 (2022) 115137_ 



<!-- Start of picture text -->
y<br>α<br>x<br>x<br><!-- End of picture text -->

# 分分分分分分分分 

**Fig. 9.** Mesh details for the stationary crack analysis using the XFEM. 



<!-- Start of picture text -->
K  /K(Theoretical) K , /K(Theoretical)<br>0.9 K/K (Theoretcal) 0.9 K/K( Theoretical)<br>0.8 K1/K (XFEM) 0. 8 K, /  K(XFEM)<br>K/K (XFEM) K/ K (XFEM)<br>0.7 0. 7<br>0.6 0. 6<br>0 . 5 - 0 .5<br>0 . 4 0. 4<br>/(009 = )<br>0.3 0. 3<br>0 . 2 0 .2<br>0.1 0.1<br>10 20 30 40 50 60 70 80 90 10³3 10^4<br>α (Degree) Number of elements<br>(a) (b)<br>crack orientation ( 𝛼 ) on the stress intensity factors: 𝐾𝐼𝐼 ∕ 𝐾𝑜𝑜 and 𝐾𝐼𝐼𝐼𝐼 ∕ 𝐾𝑜𝑜 , being 𝐾𝑜𝑜 = ̄ 𝜎𝑦𝑦𝑦𝑦 √ 𝜋𝑎 . (b) Convergence study on 𝐾𝐼 ( 𝛼 = 60 ◦ ) and 𝐾𝐼𝐼 ( 𝛼 = 60 ◦ ).<br><!-- End of picture text -->

**Fig. 10.** (a) Influence of the crack orientation ( _𝛼_ ) on the stress intensity factors: _𝐾𝐼𝐼_ ∕ _𝐾𝑜𝑜_ and _𝐾𝐼𝐼𝐼𝐼_ ∕ _𝐾𝑜𝑜_ , being _𝐾𝑜𝑜_ = _̄ 𝜎𝑦𝑦𝑦𝑦_ 



<!-- Start of picture text -->
1.5<br>-L/a=10 (Electrostatic)<br>1.45 (Piezoresistive)<br>L/a=5 (Electrostatic)<br>(Piezoresistive)<br>1.4 -L/a=2.5 (Electrostatic)<br>(Piezoresistive)<br>1.35 L/a=1.5 (Electroestatic)<br>(Piezoresistive)<br>1.3<br>1.25<br>1.2<br>1.15<br>1.1<br>1.05<br>0 10 20 30 40 50 60 70 80 90<br>α (Degree)<br><!-- End of picture text -->

**Fig. 11.** Influence of the size of the crack ( _𝐿_ ∕ _𝑎_ ) and the crack orientation ( _𝛼_ ) on the electric resistance changes for both: electrostatic and piezoresistive models. In this figure, _𝑅𝑜_ is the electric resistance of the undamage plate. 

each element at step I. Subsequently, the electric potential can be computed and the electric flux density in the electrodes can be stored for every load step in another output file. 

III. Finally, the electric resistance between the electrodes is computed for every load step according to (30) and (31). So the presence of the crack and its growth can be monitored via the electric resistance changes. 

For the sake of completeness, a flowchart scheme has been included in Appendix A. It illustrates the solution scheme with ANSYS. 

###### **4. Crack detection: numerical studies** 

###### _4.1. Stationary crack analysis_ 

The proposed virtual monitoring scheme presented in this work (see Fig. 7) is applied to detect damage in a cracked MWCNT/epoxy composite plate due to several inclined crack configurations. In the following studies, the electromechanical properties considered for the MWCNT/epoxy composite were presented in Table 2 for 0.5 _𝑤𝑡_ % of MWCNT. The theoretical predictions in this table have been obtained by inverse calibration of the micromechanics model previously presented in Section 2. To do so, the model parameters have been computed through gradient descent minimization of the mean squared 

9 

_L. Rodríguez-Tembleque et al._ 

_Composite Structures 284 (2022) 115137_ 



<!-- Start of picture text -->
NCDAL SCLUTION NODAL SCLUTION<br>STEP=1<br>SUB<br>TIME-1<br>(AVG) VOLT (AVG)<br>1.11111 3,33333 4.44444 5.55556 6.66667 7,777788.88889 1.11111 3.33333 4.44444 .55556 6.66667 7,77778<br>(a) (b)<br><!-- End of picture text -->

**Fig. 12.** Electric potential ( _𝜙_ ) [ _𝑉_ ] distribution for _𝐿_ ∕ _𝑎_ = 5, _𝜙𝑜_ = 0 _𝑉_ , _𝜙_ 1 = 10 _𝑉_ and the crack orientations: (a) _𝛼_ = 0<sup>◦</sup> and (b) _𝛼_ = 45<sup>◦</sup> . 

errors between experimental data and the theoretical predictions as reported in a previous work by the authors in Ref. [41]. For completeness, the comparison between the theoretical predictions of the piezoresistive coefficients of MWCNT/epoxy composites using the micromechanics approach presented in Section 2.3 and the experimental characterization results reported by Sanli et al. [67] is reported in Appendix B. 

Firstly, a stationary crack analysis using the XFEM under plane stress conditions is solved to show the accuracy of the finite element mesh adopted in Fig. 9 for _𝐿_ ∕ _𝑎_ = 10 and a crack angle _𝛼_ = 45<sup>◦</sup> . Fig. 10(a) shows the influence of the crack orientation angle ( _𝛼_ ) on the stress intensity factors _𝐾𝐼_ ∕ _𝐾𝑜_ and _𝐾𝐼𝐼_ ∕ _𝐾𝑜_ (being _𝐾𝑜_ = _̄ 𝜎𝑦𝑦_ ~~√~~ _𝜋𝑎_ ), by comparison with the theoretical solution [68]. The XFEM results show an excellent agreement with the analytical solution. The resulting mesh has been selected after conducting the corresponding convergence studies. For instance, Fig. 10(b) presents a convergence study on _𝐾𝐼_ ( _𝛼_ = 60<sup>◦</sup> ) and _𝐾𝐼𝐼_ ( _𝛼_ = 60<sup>◦</sup> ). 

###### _4.1.1. Resistance changes: influence of the crack size_ 

After the above validation, we next analyze the influence of the crack size on the electric resistance changes in the damaged plate. So, the electrical problem has been solved with the same mesh, under both permeable and impermeable crack-face electrical boundary conditions, to study the influence of the crack size parameter ( _𝐿_ ∕ _𝑎_ ) on the electric resistance. The prescribed electric potentials on the electrodes are: _𝜙𝑜_ = 0 V and _𝜙_ 1 = 10 V (see Fig. 7(b)). These results are presented in Fig. 11, taking into account several orientations ( _𝛼_ ) of the crack. Results were computed under both piezoresistive (dotted line) and nonpiezoresistive (continuous line) conditions. The electrical piezoresistive problem has been solved using the _ANSYS_ element _PLANE-223_ and the electrical (non-piezoresistive) problem has been solved using the element _PLANE-121_ [22]. 

We can see how the resistance ( _𝑅_ ) relative to the undamaged plate resistance ( _𝑅𝑜_ ) increases with the crack size ( _𝑎_ ), or in other words, with the decrease of the ratio _𝐿_ ∕ _𝑎_ (see Fig. 11), as expected . Moreover, the resistance ( _𝑅_ ) also increases for decreasing values of angle _𝛼_ (the orientation of the crack relative to the electrodes). So, it is clear that the electric field is affected by the crack size and the crack orientation. Fig. 12 illustrates the electric potential distributions for _𝐿_ ∕ _𝑎_ = 5 and two crack orientations: _𝛼_ = 0<sup>◦</sup> and _𝛼_ = 45<sup>◦</sup> . However, the influence of the piezoresistive behavior of the material on the electric resistance changes is not so significant, when compared with the changes caused by the presence of the damage, i.e., the crack. In Fig. 11, the dotted lines (piezoresistive analysis) are almost coincident with the continuous lines (non-piezoresistive analysis). 



<!-- Start of picture text -->
1.5<br>=0<br>1.45 =0.001<br>/κ=0.01<br>1.4 =0.1<br>=0.5<br>1.35<br>1.3<br>R/R0 1.25<br>1.2<br>1.15<br>1.1<br>1.05<br>10 20 30 40 50 60 70 80 90<br>α (Degree)<br><!-- End of picture text -->

**Fig. 13.** Influence of the crack permittivity conditions ( _𝜅𝑐_ ∕ _𝜅𝑚_ ) and the crack orientation ( _𝛼_ ) on the electric resistance changes. 

###### _4.1.2. Resistance changes: influence of the electric permittivity crack conditions_ 

It is also important to consider the crack-face electric permittivity conditions. Namely permeable, impermeable and semipermeable crack conditions are next considered. The crack permittivity is designated as _𝜅𝑐_ and its values oscillate between _𝜅𝑐_ ≈0 (i.e., impermeable crack conditions) and _𝜅𝑐_ ≈ _𝜅𝑚_ (i.e., perfectly permeable crack conditions), being _𝜅𝑚_ the electric conductivity of the undamaged and the unstrained plate. 

For the damaged plate with _𝐿_ ∕ _𝑎_ = 3, Fig. 13 shows the influence of the crack permittivity conditions ( _𝜅𝑐_ ∕ _𝜅𝑚_ ) and the crack orientation ( _𝛼_ ) on the electric resistance ratio ( _𝑅_ ∕ _𝑅𝑜_ ), being _𝑅𝑜_ the electric resistance of the undamaged plate. We can observe how the electric permeability of the crack is another parameter that determines the electric resistance of the plate. The more impermeable crack face conditions are, the greater is the electric resistance observed in the crack. This is easily observed in Fig. 14, where the electric potential distribution are presented for _𝐿_ ∕ _𝑎_ = 5, _𝛼_ = 45<sup>◦</sup> and the crack permittivity conditions: (a) _𝜅𝑐_ ∕ _𝜅𝑚_ = 0 _._ 0001 and (b) _𝜅𝑐_ ∕ _𝜅𝑚_ = 0 _._ 5. 

###### _4.1.3. Resistance changes: two cracks configurations_ 

To conclude the stationary crack analysis, we next analyze whether the present methodology could identify more than one defect, i.e., could 

10 

_L. Rodríguez-Tembleque et al._ 

_Composite Structures 284 (2022) 115137_ 



<!-- Start of picture text -->
NODAL SCLUTION NODAL SCLUTION<br>STEP=1 STEP=1<br>SUB<br>(AVG) (AVG)<br>SM=10<br>2.222223.333334.444445.,555566.666677,777788.88889 1.11111 2.22222 3.33333 4.44444 5.55556 6.66667 7.,777788.88889<br>(a) (b)<br><!-- End of picture text -->

**Fig. 14.** Electric potential ( _𝜙_ ) [ _𝑉_ ] distribution for _𝐿_ ∕ _𝑎_ = 5, _𝜙𝑜_ = 0 _𝑉_ , _𝜙_ 1 = 10 _𝑉_ and _𝛼_ = 45<sup>◦</sup> crack permittivity conditions: (a) _𝜅𝑐_ ∕ _𝜅𝑚_ = 0 _._ 0001 and (b) _𝜅𝑐_ ∕ _𝜅𝑚_ = 0 _._ 5. 



<!-- Start of picture text -->
Electrode electric potential: Φ1<br>y Jn = 0 L<br>y<br>Jn = 0<br>δy/2<br>x y δy/2<br>x L<br>δx/2 δx/2 2a2<br>Electrode eletric potential: Φ0<br>L L m<br><!-- End of picture text -->

**Fig. 15.** Location of two cracks in a MWCNT/epoxy composite plate. 



<!-- Start of picture text -->
2=0.05<br>0.99<br>/a=0.5<br>0.98 =1<br>=2<br>1-cracks0.97<br>0.96<br>0.95<br>0.94<br>0.93<br>-1 -0.5 0 0.5<br><!-- End of picture text -->

**Fig. 16.** Influence of the relative positions ( _𝛿𝑥_ , _𝛿𝑦_ ) of the two cracks on the electric resistance. 

distinguish between a single horizontal crack and two horizontal cracks. For this purpose, the two horizontal cracks configuration sketched in Fig. 15 is considered. Both cracks have the same semilength ( _𝑎_ 2) and their location is defined by _𝛿𝑥_ , i.e., the horizontal distance between the crack tips, and _𝛿𝑦_ , i.e., the vertical distance between them. In this case, impermeable crack-face electric permittivity conditions are considered: _𝜅𝑐_ = 0 and the value of both cracks size parameter is: _𝐿_ ∕ _𝑎_ 2 = 5. The same material properties as in the previous examples are adopted for the plate. Only electrical behavior is considered in this example, while the piezoresistive behavior of the material is not modeled in this case, once checked its low influence on the results for stationary crack configuration (as Section 4.1.1 illustrates) 

Influence of the relative position between both cracks (i.e., _𝛿𝑥_ and _𝛿𝑦_ ) on the electric resistance ( _𝑅_ 2 _𝑐𝑟𝑎𝑐𝑘𝑠_ ) is studied. In order to see the difference between the electric resistance with one single cracked domain, the electric resistance ratio _𝑅_ 2 _𝑐𝑟𝑎𝑐𝑘𝑠_ ∕ _𝑅_ 1 _𝑐𝑟𝑎𝑐𝑘_ is presented in Fig. 16, where _𝑅_ 1 _𝑐𝑟𝑎𝑐𝑘_ is the electric resistance computed for a single cracked domain whose crack semilength is _𝑎_ 1 = 2 _𝑎_ 2. 

We can observe in Fig. 16 how the electric resistance ratio ( _𝑅_ 2 _𝑐𝑟𝑎𝑐𝑘𝑠_ ∕ _𝑅_ 1 _𝑐𝑟𝑎𝑐𝑘_ ) is equal to one, when _𝛿𝑥_ = 0 and _𝛿𝑦_ = 0. However, important differences are observed when | _𝛿𝑥_ | _>_ 0 and/or | _𝛿𝑦_ | _>_ 0. For instance, let us observe the two cases showed in Fig. 17, where the electric potential ( _𝜙_ ) distribution as a function of _𝛿𝑦_ ∕ _𝑎_ 2 = {0 _,_ 0 _._ 5 _,_ 2} is presented for _𝛿𝑥_ = 0 in Fig. 17(a) and _𝛿𝑥_ ∕ _𝑎_ 2 = 0 _._ 5 in Fig. 17(b). 

When _𝛿𝑥_ = 0, the greater _𝛿𝑦_ is, the lower is the electric resistance observed. The same behavior is observed for | _𝛿𝑥_ | _>_ 0. However, different resistances are observed between | _𝛿𝑥_ | _>_ 0 and | _𝛿𝑥_ | _<_ 0. This could allow us to correlate the crack configurations with the recorded electric resistance changes. 

###### _4.2. Crack-growth monitoring_ 

This section presents two examples where the virtual crack-growth monitoring is developed. The first example considers a plate with an interior crack, under imposed vertical displacements. The second examples studies a three-point bending problem with an initial tractionfree crack at the middle of the bottom edge of the specimen. Both analyses consider the same material, a MWCNT/epoxy composite with a 0.5% weight content of MWCNTs (see Table 2). 

###### _4.2.1. Cracked plate_ 

The crack-growth analysis is applied on a MWCNT/epoxy composite square (2 _𝐿_ × 2 _𝐿_ ) plate with an interior inclined crack (see Fig. 18(a)). The value of the plate length is _𝐿_ = 0 _._ 1 _𝑚_ , the initial semilength of the crack is _𝑎𝑜_ = 0 _._ 01 m and two angles are considered: _𝛼_ = 0<sup>◦</sup> and _𝛼_ = 45<sup>◦</sup> . The specimen is subjected to imposed vertical displacements ( _̄𝑢𝑦_ ) on the upper edge of the domain. For the electrical problem, the 

11 

_L. Rodríguez-Tembleque et al._ 

_Composite Structures 284 (2022) 115137_ 



**Fig. 17.** Electric potential ( _𝜙_ ) [ _𝑉_ ] distribution as a function of _𝛿𝑦_ ∕ _𝑎_ 2 = {0 _,_ 0 _._ 5 _,_ 2} for: (a) _𝛿𝑥_ ∕ _𝑎_ 2 = 0 and (b) _𝛿𝑥_ ∕ _𝑎_ 2 = 0 _._ 5. 

electrodes position in the plate presents the same configuration as it was described in Fig. 7(b), with _𝜙𝑜_ = 0 V and _𝜙_ 1 = 10. 

The numerical simulations are performed under plane stress and electrical impermeable crack permittivity conditions, considering the very fine mesh presented in Fig. 18(b). The election of the mesh has been done taking into account the convergence study presented on Fig. 19, where the plate response diagrams are presented. Fig. 19(a) shows the resultant reaction force ( _𝐹_ ∕ _𝐹𝑜_ ) on the lower face of the plate ( _𝑦_ = − _𝐿_ ) versus the vertical displacement on the upper face of the plate (i.e., _𝑢𝑦_ ∕ _𝑢𝑜_ at _𝑦_ = _𝐿_ ). 19(b) shows the crack extension ( _𝑎_ ∕ _𝐿_ ) versus the vertical displacement _𝑢𝑦_ ∕ _𝑢𝑜_ at _𝑦_ = _𝐿_ . The displacement is presented relative to the imposed vertical displacement,i.e., _𝑢𝑜_ = _̄ 𝑢𝑦_ , and the 

reaction force ( _𝐹_ ) is presented divided by the theoretical reaction on the undamaged plate: _𝐹𝑜_ = _𝐸𝐴𝑢𝑜_ ∕2 _𝐿_ . 

The coordinate of the crack tip and the electric potential distributions are computed for every load step. The evolution of the vertical displacements ( _𝑢𝑦_ ) and the electric potential ( _𝜙_ ) distributions are presented in Fig. 20(a) and Fig. 20(b), respectively, caused by an inclined ( _𝛼_ = 45<sup>◦</sup> ) crack growth. 

Additionally, the electrical resistance between the electrodes is computed, according to Eqs. (30) and (31), for every load step. Consequently, the crack tip coordinates and the electric resistance are known for every load step. Therefore, the electric resistance changes caused by the crack growth can be analyzed. Fig. 21 presents the electric 

12 

_L. Rodríguez-Tembleque et al._ 

_Composite Structures 284 (2022) 115137_ 



<!-- Start of picture text -->
个个个个个个个uy<br>y L<br>α<br>x<br>L<br>L L<br>(a) (b)<br>Fig. 18. (a) Cracked plate under imposed vertical displacements ( ̄𝑢𝑦𝑦 ). (b) Mesh details for the crack-growth analysis using the XFEM.<br>1<br>N. elements = 7279 N. elements = 7279<br>0.9 …N. elements = 10202 0.9 …N. elements = 10202<br>N. elements = 15762 - N. elements = 15762<br>0.8 N. elements = 21915 0.8 -N. elements = 21915<br>N. elements = 43036 N. elements = 43036<br>0.7 0.7<br>0.6 0.6<br>0.5 0.5<br>F a<br>0.4 0.4<br>0.3 0.3<br>0.2 0.2<br>0.1 0.1<br>0 0.2 0.4 0.6 0.8 00 0.2 0.4 0.6 0.8<br>(a) (b)<br><!-- End of picture text -->

**Fig. 18.** (a) Cracked plate under imposed vertical displacements ( _̄𝑢𝑦𝑦_ ). (b) Mesh details for the crack-growth analysis using the XFEM. 

**Fig. 19.** Convergence study on the plate response diagrams: (a) the resultant reaction force on the lower face of the plate ( _𝐹_ ∕ _𝐹𝑜_ ) versus the vertical displacement on the upper face of the plate (i.e., _𝑢𝑦_ ∕ _𝑢𝑜_ at _𝑦_ = _𝐿_ ), (b) the crack extension ( _𝑎_ ∕ _𝐿_ ) versus the vertical displacement _𝑢𝑦_ ∕ _𝑢𝑜_ at _𝑦_ = _𝐿_ . 

resistance changes caused by a horizontal crack growth (blue lines) and an inclined crack growth (black lines). The evolution of the electric resistance ( _𝑅_ ) with the crack length ( _𝑎_ ) is showed in Fig. 24, where the electric resistance is presented relative to the electric resistance of the undamaged plate ( _𝑅𝑜_ ), i.e., when _𝑎𝑜_ = 0. The crack length is presented relative to the initial crack length ( _𝑎𝑜_ ). Results have been computed under piezoresistive (dotted line) and non-piezoresistive (continuous line) conditions. We can observe the same behavior as the one observed in Section 4.1 for the stationary crack case, i.e., the influence of the piezoresistive behavior on the electric resistance changes is not so significant when compared with the changes induced into the electric field by the presence of the crack. 

###### _4.2.2. Three-point flexural test_ 

This last numerical example solves the three-point bending problem with an initial traction-free crack at the middle of the bottom edge of the MWCNT/epoxy composite specimen presented in Fig. 22(a). The length of the beam is _𝐿_ = 0 _._ 1 m, the height of the beam is _𝑊_ = 0 _._ 03 m and the initial crack length in _𝑎𝑜_ = 0 _._ 005 m. This beam is subjected to a prescribed displacement ( _̄𝑢𝑦_ ) boundary condition which 

is applied at the center of the top edge of the beam. Regarding the electrical boundary conditions on the specimen, Fig. 22(b) shows the electrical boundary conditions, being the electrodes located at both ends of the beam. Moreover, impermeable crack permittivity conditions are considered not only in the initial crack, but also during the crack growth. 

The very fine mesh presented in Fig. 22(c) has been considered to solve both, the crack growth mechanical problem and the electrical problem, according to Section 3. Similarly to previous numerical studies, the electrical problem is solved including the piezoresistive behavior ( _PLANE-223 ANSYS_ element) and the electrical (non-piezoresistive) behavior ( _PLANE_ -121 _ANSYS_ element). Fig. 23 presents the convergence study developed on the beam response diagrams to select the proper mesh for the studies. Fig. 23(a) shows the load deflection-curve, i.e., vertical reaction force ( _𝐹_ ∕ _𝐹𝑜_ ) versus the vertical displacement ( _𝑢𝑦_ ∕ _𝑢𝑜_ ) at _𝑥_ = _𝐿_ ∕2 and Fig. 23(b) presents the crack extension ( _𝑎_ ∕ _𝑊_ ) versus the maximum deflection of the beam (i.e., _𝑢𝑦_ ∕ _𝑢𝑜_ at _𝑥_ = _𝐿_ ∕2). The deflection is presented relative to the imposed vertical displacement,i.e., _𝑢𝑜_ = _̄ 𝑢𝑦_ , and the reaction force ( _𝐹_ ) is presented divided by _𝐹𝑜_ = 48 _𝐸𝐼𝑜𝑢𝑜_ ∕ _𝐿_<sup>3</sup> , where _𝐼𝑜_ is the damage cross-section moment 

13 

_L. Rodríguez-Tembleque et al._ 

_Composite Structures 284 (2022) 115137_ 



<!-- Start of picture text -->
001613<br><!-- End of picture text -->

**Fig. 20.** Influence of an inclined ( _𝛼_ = 45<sup>◦</sup> ) crack growth evolution on: (a) the vertical displacements ( _𝑢𝑦_ ) [ _𝑚_ ] distribution and (b) the electric potential ( _𝜙_ ) [ _𝑉_ ] distribution. 

of inertia: _𝐼𝑜_ = ( _𝑊_ − _𝑎𝑜_ )<sup>3</sup> ∕12. The convergence analysis reveals the importance of selecting a fine mesh for the studies. 

The evolution of the electric resistance ( _𝑅_ ) with the crack length ( _𝑎_ ) is showed in Fig. 24, where the electric resistance is presented relative to the electric resistance of the undamaged beam ( _𝑅𝑜_ ), i.e., when _𝑎𝑜_ = 0, and crack length, relative to the height of the beam ( _𝑊_ ). We can observe the same behavior as it was obtained in previous examples, i.e., the electric resistance increases with the crack length. Moreover, the influence of the piezoresistive behavior on the electric resistance changes is negligible when compared with the changes caused by the crack. 

Finally, Fig. 25 presents the evolution of the electric resistance ( _𝑅_ ) with the maximum vertical displacement ( _𝑢𝑦_ ) at point _𝐴_ , until the objective value _̄ 𝑢𝑦_ is reached. Similarly to Fig. 24, the electric resistance is presented relative to the electric resistance of the undamaged beam ( _𝑅𝑜_ ). The observed electric resistance evolution in the figure reveals that the crack does not grow monotonously with the deflection of the beam. The constant values for the electric resistance (i.e., the flat regions of the curve) indicates a crack growth arrest zone, whereas the increments on the electric resistance is indicative of a crack growth, so 

that crack growth can be correlated with the changes in the electrical resistance of the structure. 

###### **5. Summary and conclusions** 

Previous studies illustrate the potential of carbon nanotubes (CNT) as doping nano-additives that can be employed to improve both the mechanical and electrical properties of polymeric materials. In this manner, the mechanical properties (tensile strength, elastic modulus and fracture toughness) of the resulting CNT reinforced composite (CNTRC) may be significantly increased by adding low contents of CNT. Furthermore, the addition of well dispersed CNT to a certain amount, induces electrical conductivity characteristics in the otherwise nonconductive polymeric matrix. This later property has been exploited to develop self-sensing CNTRC that have the ability to correlate changes in electrical resistivity with modifications in mechanical strain. 

In this context, developing numerical tools that assist in estimating the electro-mechanical behavior of these novel materials under the existence of crack-type damage becomes crucial. This paper has presented an XFEM-based numerical framework to simulate how crack-growth 

14 

_L. Rodríguez-Tembleque et al._ 

_Composite Structures 284 (2022) 115137_ 



<!-- Start of picture text -->
α = 00(Electrostatic)<br>α = 00 (Piezoresistive)<br>6 α = 45° (Piezoresistive)α = 45° (Electrostatic)<br>5<br>X<br>R/R。 4<br>ε<br>2<br>H<br>1.5 2 2.5 3<br><!-- End of picture text -->

**Fig. 21.** Electric resistance changes caused by a horizontal crack growth (blue lines) and an inclined crack growth (black lines), under piezoresistive (dotted line) and non-piezoresistive (continuous line) conditions. 



<!-- Start of picture text -->
ūy<br>A<br>W<br>y<br>B a� C<br>分 x 分<br>L/2 L/2<br>(a)<br>Jn = 0<br>Electrode electric<br>potential: φ1<br>Electrode electric<br>y potential: φo<br>a�<br>x<br>m<br>Jn = 0<br>(b)<br>uy<br>(c)<br><!-- End of picture text -->

**Fig. 22.** (a) Three-point flexural test. (b) Electrodes position in the beam. (c) Mesh details. 

15 

_L. Rodríguez-Tembleque et al._ 

_Composite Structures 284 (2022) 115137_ 



<!-- Start of picture text -->
N. elem. = 2714 N. elem. = 2714<br>0.9 …N. elem. = 6980 0.9 ……N. elem. = 6980<br>N. elem. = 16226 N. elem. = 16226<br>0.8 -N. elem. = 21896 0.8 N. elem. = 21896<br>·N. elem. = 36506 ·N. elem. = 36506<br>0.7 N. elem. = 75960 0.7 N. elem. = 75960<br>0.6 0.6<br>F 0.5 M/0.5<br>F a<br>0.4 0.4<br>0.3 0.3<br>0.2 0.2<br>0.1 0.1<br>00 0.2 0.4 0.6 0.8 00 0.2 0.4 0.6 0.8 1<br>uy /u。<br>(a) (b)<br><!-- End of picture text -->

**Fig. 23.** Convergence study on the beam response diagrams: (a) load deflection-curve (i.e., vertical reaction force _𝐹_ ∕ _𝐹𝑜_ versus the vertical displacement _𝑢𝑦_ ∕ _𝑢𝑜_ at _𝑥_ = _𝐿_ ∕2), (b) crack extension _𝑎_ ∕ _𝑊_ versus the maximum deflection of the beam (i.e., _𝑢𝑦_ ∕ _𝑢𝑜_ at _𝑥_ = _𝐿_ ∕2). 



<!-- Start of picture text -->
1.7 1.7<br>1.6 1.6<br>1.5<br>1.5<br>1.4<br>1.4<br>1.3<br>1.3<br>1.2<br>1.2<br>Electrostatic<br>1.1<br>Piezoresistive<br>…Undamaged beam 1.1 00000<br>1<br>0 0.2 0.4 0.6 0.8 1<br>0.9<br>0 0.2 0.4 0.6 0.8 1<br>a/W<br><!-- End of picture text -->

**Fig. 24.** Evolution of the electric resistance ( _𝑅_ ) with the crack length ( _𝑎_ ). The electric resistance is presented relative to the electric resistance of the undamaged beam ( _𝑅𝑜_ ) and crack length is presented relative to the height of the beam ( _𝑊_ ). 

**Fig. 25.** Evolution of the electric resistance ( _𝑅_ ) with the vertical displacement ( _𝑢𝑦_ ) relative to _̄ 𝑢𝑦_ . The electric resistance is presented relative to the electric resistance of the undamaged beam ( _𝑅𝑜_ ), whereas the vertical displacement is presented relative to the vertical displacement imposed at the center of the top edge of the beam ( _̄𝑢𝑦_ ). 

affects both the mechanical and electrical behavior of CNTRC materials, that is, how damage affects not only the structural integrity of the component but its self-sensing capability as well. 

To this end, the micromechanics model of the electromechanical properties of MWCNT/epoxy nanocomposites, as previously presented by some of the authors in [36], has been first employed to obtain the equivalent (elastic and piezoresistive) properties of the CNTRC. Subsequently, the commercial finite element software ANSYS has been utilized to analyze crack growth by following a two-step scheme: 

- (1) In a first step, the mechanical problem is solved by the XFEM – as implemented in ANSYS – so that the strain state in the cracked domain is computed at each element. 

- (2) The second step implies updating the piezoresistive properties of the elements in terms of the computed strain field (step 1). 

This results into the definition of a non-homogeneous electrical conductivity problem that, thereafter, is solved using the coupled-field elements available in the ANSYS software. 

The proposed numerical scheme has been successfully applied in the paper to analyze several stationary crack and crack-growth configurations. In particular, to characterize how the presence of cracking affects the electric potential field measured in the plates under the electrodes configuration presented in Fig. 7(b) or Fig. 22(b). Various parameters have been considered in the analysis, like the electric permeability of the crack, the crack orientation or the severity of the damage, i.e., the crack size. The obtained results reveal that: 

- the lower the crack permittivity is, the better sensor efficiency is observed; 

- under electrically impermeable crack-face conditions, the influence of the piezoresistive effect is negligible. This means that the discontinuity induced in the electric field by the presence of 

16 

_L. Rodríguez-Tembleque et al._ 

_Composite Structures 284 (2022) 115137_ 



<!-- Start of picture text -->
Mechanical Problem Start<br>Mechanical problem<br>Input Data<br>Generate the XFE-model<br>of the cracked plate<br>No<br>Crack GrowthProblem? Solve the StationaryCrack Analysis<br>Yes<br>Store the Mesh and<br>Solve the Crack Growth the crack elementsID numbers<br>Analysis<br>End<br>Store the Mesh, the initial<br>crack elements iDs and, for<br>every load step (k = 1, .,Ns),<br>the crack tip coordinates<br>ud<br>Electrical Problem<br>Start Start<br>2 Electrical (Piezoresistive) Electrical (Piezoresistive)<br>Problem Input Data Problem Input Data<br>For the load step 'k', generate the FE- Generate the FE-model, taking<br>model taking into account the permeabilityconditions of the crack elements conditions of the crack elementsinto account the permeability<br>Solve the Electrical problem Solve the Electrical problem<br>Store electric flux density Store electric flux density<br>on the electrodes elements on the electrodes elements<br>Compute Electric Current and electric Compute Electric Current<br>resistance of the cracked plate, for and electric resistance of<br>the load step 'k' the cracked plate<br>No<br>k = N{? End<br>k = k + 1<br>Yes<br>End<br><!-- End of picture text -->

**Fig. 26.** Flowchart scheme with ANSYS. 

the crack surpasses the effect of the change in piezoresistivity provoked by the modification of the strain field due to the crack; – electric resistance measurements are clearly sensitive to changes in the size and/or the orientation of the crack. 

In summary, cracking does not only compromise the mechanical integrity of CNTRC components, but it does also modify their strain selfsensing capabilities. Virtual crack growth monitoring can effectively be conducted by employing the proposed numerical XFEM scheme, in order to further correlate the presence and severity of cracks with the electric resistance measurements in CNTRC plates. 

###### **CRediT authorship contribution statement** 

**L. Rodríguez-Tembleque:** Conceptualization, Methodology, Software, Writing – original draft, Writing – review & editing, Supervision. **J. Vargas:** Software, Validation. **E. García-Macías:** Software, Validation, Writing – review & editing. **F.C. Buroni:** Investigation, Validation, 

Writing – review & editing. **A. Sáez:** Conceptualization, Investigation, Writing – original draft, Writing – review & editing. 

###### **Declaration of competing interest** 

The authors declare that they have no known competing financial interests or personal relationships that could have appeared to influence the work reported in this paper. 

###### **Acknowledgments** 

This work was supported by the _Ministerio de Economía y Competitividad_ (Spain) through the research project DPI2017-89162-R and by the _Consejería de Transformación Económica, Conocimiento, Empresas y Universidades de la Junta de Andalucía_ (Spain) through the research project P18-RT-3128. Both projects were co-funded by the European Regional Development Fund (ERDF). J. Vargas was also supported by 

17 

_L. Rodríguez-Tembleque et al._ 

_Composite Structures 284 (2022) 115137_ 



<!-- Start of picture text -->
45<br>40 Percolation □ Sanli et al.<br>threshold λ,, Present work<br>35 30 25 20 15 λ12 Present work<br>10<br>5<br>Piezore si tvity coe fi cents<br>0.1 0.2 0.3 0.4 0.5 0.6 0.7 0.8 0.9 1.0 1.1<br>CNT filler weight content [%]<br><!-- End of picture text -->

**Fig. 27.** Experimental validation of the adopted micromechanics approach to predict the piezoresistivity coefficients of MWCNT/epoxy composites. 

a contract-fellowship from the Fondo Social Europeo: Empleo Joven Convocatoria 3/2019, Junta de Andalucía, Ref. EJ3-77. 

###### **Appendix A. Flowchart scheme** 

The flowchart scheme of the ANSYS implementation is presented in Fig. 26. It should be noted that the three solution steps mentioned in Section 3.3 are underlined in the figure. 

###### **Appendix B. Experimental validation of the piezoresistive modeling** 

In order to demonstrate the accuracy of the micromechanics approach previously introduced in Section 2.3, the theoretical predictions of the piezoresistivity coefficients of MWCNT/epoxy composites are benchmarked against the experimental results reported by Sanli et al. [67] in Fig. 27. Those authors characterized the strain self-sensing properties of dog-bone shaped samples under laterally unconstrained uni-axial stretching ( _𝜀_ 1, _𝜀_ 2 = _𝜀_ 3 = − _𝜈𝜀_ 1). To do so, the piezoresistivity coefficients were identified as the slope of the linear fitting of the relative variation of the electrical resistance of samples doped with five different CNT contents under quasi-static tensile loading. The electrodes where located perpendicular to the direction of the load, thereby the reported gauge factors correspond to _𝜆_ 11 in Eq. (21). In Fig. 27, both the longitudinal _𝜆_ 11 and transverse _𝜆_ 12 theoretical piezoresistivity coefficients are presented. The model parameters are the same as those used in Section 4. The close agreements between the theoretical and the experimental results for _𝜆_ 11 confirm the accuracy of the adopted micromechanics approach. It is observed in this figure that the piezoresistivity coefficients achieve maximum values at filler contents around the percolation threshold (≈0 _._ 27%). Additionally, it is noted that the transverse piezoresistivity coefficient _𝜆_ 12 exhibits slightly higher values than the longitudinal one _𝜆_ 11 all along the whole range of filler concentrations. 

###### **References** 

- [1] De Volder MFL, Tawfick SH, Baughman RH, Hart AJ. Carbon nanotubes: Present and future commercial applications. Science 2013;339:535–9. 

- [2] Mittal G, Dhand V, Rhee KY, Park S-J, Lee WR. A review on carbon nanotubes and graphene as fillers in reinforced polymer nanocomposites. J Ind Eng Chem 2015;21:11–25. 

- [3] Rathinavel S, Priyadharshini K, Panda D. A review on carbon nanotube: An overview of synthesis, properties, functionalization, characterization and the application. Mater Sci Eng B: Solid-State Mater Adv Technol 2021;268:115095. 

- [4] Meena KV, Sankar A Ravi. Biomedical catheters with integrated miniature piezoresistive pressure sensors: A review. IEEE Sens J 2021;21:10241–90. 

- [5] Iqbal A, Saeed A, Ul-Hamid A. A review featuring the fundamentals and advancements of polymer/cnt nanocomposite application in aerospace industry. Polym Bull 2021;78:539–57. 

- [6] Gojny FH, Wichmann MHG, Fiedler B, Schulte K. Influence of different carbon nanotubes on the mechanical properties of epoxy matrix composites – a comparative study. Compos Sci Technol 2005;65:2300–13. 

- [7] Hsieh TH, Kinloch AJ, Taylor AC, Kinloch IA. The effect of carbon nanotubes on the fracture toughness and fatigue performance of a thermosetting epoxy polymer. J Mater Sci 2011;46:7525–35. 

- [8] Domun N, Hadavinia H, Zhang T, Sainsbury T, Liaghat GH, Vahid S. Improving the fracture toughness and the strength of epoxy using nanomaterials-a review of the current status. Nanoscale 2015;7:10294–329. 

- [9] Gojny FH, Wichmann MHG, Fiedler B, Bauhofer W, Schulte K. Influence of nano-modification on the mechanical and electrical properties of conventional fibre-reinforced composites. Composites A 2005;36:1525–35. 

- [10] Bauhofer W, Kovacs JZ. A review and analysis of electrical percolation in carbon nanotube polymer composites. Compos Sci Technol 2009;69:1486–98. 

- [11] Thostenson ET, Chou T-W. Real-time in situ sensing of damage evolution in advanced fiber composites using carbon nanotube networks. Nanotechnology 2008;19:215713. 

- [12] Yu X, Kwon E. A carbon nanotube/cement composite with piezoresistive properties. Smart Mater Struct 2009;18:055010. 

- [13] Sebastian J, Schehl N, Bouchard M, Boehle M, Li L, Lagounov A, et al. Health monitoring of structural composites with embedded carbon nanotube coated glass fiber sensors. Carbon 2014;66:191–200. 

- [14] Luo S, Obitayo W, Liu T. SWCNT-thin-film-enabled fiber sensors for lifelong structural health monitoring of polymeric composites - from manufacturing to utilization to failure. Carbon 2014;76:321–9. 

- [15] Vertuccio L, Guadagno L, Spinelli G, Lamberti P, Tucci V, Russo S. Piezoresistive properties of resin reinforced with carbon nanotubes for health-monitoring of aircraft primary structures. Composites B 2016;107:192–202. 

- [16] D’Alessandro A, Rallini M, Ubertini F, Materazzi AL, Kenny JM. Investigations on scalable fabrication procedures for self-sensing carbon nanotube cement-matrix composites for SHM applications. Cem Concr Compos 2016;65:200–13. 

- [17] García-Macías E, Rodríguez-Tembleque L, Sáez A, Ubertini F. Crack detection and localization in RC beams through smart MWCNT/epoxy strip-like strain sensor. Smart Mater Struct 2018;27(11):115022. 

- [18] Esmaeili A, Sbarufatti C, Ma D, Manes A, Jiménez-Suárez A, Ureña A, et al. Strain and crack growth sensing capability of SWCNT reinforced epoxy in tensile and mode I fracture tests. Compos Sci Technol 2020;186:107918. 

- [19] Belytschko T, Black T. Elastic crack growth in finite elements with minimal remeshing. Internat J Numer Methods Engrg 1999;46:601–20. 

- [20] Möes N, Dolbow J, Belytschko T. A finite element method for crack growth without remeshing. Internat J Numer Methods Engrg 1999;46:131–50. 

- [21] Sukumar N, Chopp D, Moes N, Belytschko T. Modeling holes and inclusions by level sets in the extended finite-element method. Comput Methods Appl Mech Engrg 2001;190:6183–200. 

- [22] Fracture Analysis Guide, Release 2019 R1. Cannonsburg, PA: ANSYS, Inc.; 2019. 

- [23] Joshi UA, Sharma SC, Harsha SP. Analysis of fracture in carbon nanotube based composites using extended finite element method. J Comput Theor Nanosci 2012;9:872–8. 

- [24] Eftekhari M, Ardakani S Hatefi, Mohammadi S. An XFEM multiscale approach for fracture analysis of carbon nanotube reinforced concrete. Theor Appl Fract Mech 2014;72:64–75. 

- [25] Sahoo AK, Singh IV, Mishra BK. XFEM for the evaluation of elastic properties of CNT-based 3-D full five-directional braided composites. Adv Compos Mater 2014;23:351–73. 

- [26] Negi A, Bhardwaj G, Saini JS, Grover N. Crack growth analysis of carbon nanotube reinforced polymer nanocomposite using extended finite element method. Proc Inst Mech Eng, Part C: J Mech Eng Sci 2019;223:1750–70. 

- [27] Negi A, Bhardwaj G, Saini JS, Khanna K, Godara RK. Analysis of CNT reinforced polymer nanocomposite plate in the presence of discontinuities using XFEM. Theor Appl Fract Mech 2019;103:102292. 

- [28] Liu ZY, Ma K, Fan GH, Zhao K, Zhang JF, Xiao BL, et al. Enhancement of the strength-ductility relationship for carbon nanotube/Al–Cu–Mg nanocomposites by material parameter optimisation. Carbon 2020;157:602–13. 

- [29] Ebrahimi SH. Singularity analysis of cracks in hybrid CNT reinforced carbon fiber composites using finite element asymptotic expansion and XFE. Int J Solids Struct 2021;214–215:1–17. 

- [30] Rodríguez-Tembleque L, García-Sánchez F, García-Macías E, Buroni FC, Sáez A. Crack-induced electrical resistivity changes in cracked CNT-reinforced composites. Theor Appl Fract Mech 2020;106:102470. 

- [31] Kuronuma Y, Shindo Y, Takeda T, Narita F. Fracture behaviour of cracked carbon nanotube-based polymer composites: Experiments and finite element simulations. Fatigue Fract Eng Mater Struct 2010;33:87–93. 

- [32] Kuronuma Y, Shindo Y, Takeda T, Narita F. Crack growth characteristics of carbon nanotube-based polymer composites subjected to cyclic loading. Eng Fract Mech 2011;78:3102–10. 

- [33] Shindo Y, Kuronuma Y, Takeda T, Narita F, Fu S-Y. Electrical resistance change and crack behavior in carbon nanotube/polymer composites under tensile loading. Composites B 2012;43:39–43. 

- [34] Takeda T, Shindo Y, Naraoka F, Kuronuma Y, Narita F. Crack and electrical resistance behaviors of carbon nanotube-based polymer composites under mixed-mode I/II loading. Mater Trans 2013;54:1105–9. 

18 

_L. Rodríguez-Tembleque et al._ 

_Composite Structures 284 (2022) 115137_ 

- [35] Yadav A, Godara RK, Bhardwaj G, Patil RU, Singh SK, Khanna K. A review on fracture analysis of CNT/Graphene reinforced composites for structural application. Arch Comput Methods Eng 2021;54:1105–9. 

- [36] García-Macías E, Castro-Triguero R, Sáez A, Ubertini F. 3D mixed micromechanics-FEM modeling of piezoresistive carbon nanotube smart concrete. Comput Methods Appl Mech Engrg 2018;340:396–423. 

- [37] Buroni FC, García-Macías E. Closed-form solutions for the piezoresistivity properties of short-fiber reinforced composites with percolation-type behavior. Carbon 2021;184:923–40. 

- [38] Xu Wenxiang, Wu Fan, Jiao Yang, Liu Mingjun. A general micromechanical framework of effective moduli for the design of nonspherical nano-and micro-particle reinforced composites with interface properties. Mater Des 2017;127:162–72. 

- [39] García-Macías Enrique, Castro-Triguero Rafael, Ubertini Filippo. Two-step hierarchical micromechanics model of partially saturated porous composites doped with ellipsoidal particles with interface effects. Composites B 2018;148:49–60. 

- [40] Hori Muneo, Nemat-Nasser Sia. Double-inclusion model and overall moduli of multi-phase composites. Mech Mater 1993;14(3):189–206. 

- [41] García-Macías E, Rodríguez L, Sáez A. MWCNT/epoxy Strip-like sensors for buckling detection in beam-like structures. Thin-Walled Struct 2018;133:27–41. 

- [42] Xu Wenxiang, Ma Huaifa, Ji Shunying, Chen Huisu. Analytical effective elastic properties of particulate composites with soft interfaces around anisotropic particles. Compos Sci Technol 2016;129:10–8. 

- [43] Mura Toshio. Micromechanics of Defects in Solids, Vol. 3. Springer Science & Business Media; 1987. 

- [44] Feng Chuang, Jiang Liying. Micromechanics modeling of the electrical conductivity of carbon nanotube (CNT)–polymer nanocomposites. Composites A 2013;47:143–9. 

- [45] García-Macías Enrique, D’Alessandro Antonella, Castro-Triguero Rafael, PérezMira Domingo, Ubertini Filippo. Micromechanics modeling of the electrical conductivity of carbon nanotube cement-matrix composites. Composites B 2017;108:451–69. 

- [46] Simmons John G. Generalized formula for the electric tunnel effect between similar electrodes separated by a thin insulating film. J Appl Phys 1963;34(6):1793–803. 

- [47] Seidel Gary D, Lagoudas Dimitris C. A micromechanics model for the electrical conductivity of nanotube-polymer nanocomposites. J Compos Mater 2009;43(9):917–41. 

- [48] Yan KY, Xue QZ, Zheng QB, Hao LZ. The interface effect of the effective electrical conductivity of carbon nanotube composites. Nanotechnology 2007;18(25):255705. 

- [49] Odegard G M, Gates T S. Constitutive modeling of nanotube/polymer composites with various nanotube orientation. In: 2002 SEM annual conference on experimental and applied mechanincs, 2002. 

- [50] Deng Fei, Zheng QS. An analytical model of effective electrical conductivity of carbon nanotube composites. Appl Phys Lett 2008;92(7):071902. 

- [51] Taya Minoru. Electronic Composites: Modeling, Characterization, Processing, and MEMS Applications. Cambridge University Press; 2005. 

- [52] Feng C, Jiang LY. Investigation of uniaxial stretching effects on the electrical conductivity of CNT-polymer nanocomposites. J Phys D: Appl Phys 2014;47(40):405103. 

- [53] Komori Takashi, Makishima Kunio. Numbers of fiber-to-fiber contacts in general fiber assemblies. Text Res J 1977;47(1):13–7. 

- [54] Sobha AP, Narayanankutty Sunil K. Improved strain sensing property of functionalised multiwalled carbon nanotube/polyaniline composites in TPU matrix. Sensors Actuators A 2015;233:98–107. 

- [55] Erdogan F, Sih GC. On the crack extension in plates under plane loading and transverse shear. ASME J Basic Eng 1963;85:519–27. 

- [56] Ortiz M, Pandolfi A. Finite-deformation irreversible cohesive elements for three-dimensional crack-propagation analysis. Internat J Numer Methods Engrg 1999;44:1267–82. 

- [57] Möes N, Belytschko T. Extended finite element method for cohesive crack growth. Eng Fract Mech 2002;69:813–33. 

- [58] Sukumar N, Prévost J. Modeling quasi-static crack growth with the extended finite element method part I: computer implementation. Int J Solids Struct 2003;40:7513–37. 

- [59] Fries T-P, Belytschko T. The extended/generalized finite element method: An overview of the method and its applications. Internat J Numer Methods Engrg 2010;84:253–304. 

- [60] Béchet E, Scherzer M, Kuna M. Application of the X-FEM to the fracture of piezoelectric materials. Internat J Numer Methods Engrg 2009;77:1535–65. 

- [61] Hattori G, Rojas-Díaz R, Sáez A, Sukumar N, García-Sánchez F. New anisotropic crack-tip enrichment functions for the extended finite element method. Comput Mech 2012;50:591–601. 

- [62] Rojas-Díaz R, Sukumar N, Sáez A, García-Sánchez F. Fracture in magnetoelectroelastic materials using the extended finite element method. Internat J Numer Methods Engrg 2011;88:1238–59. 

- [63] Song JH, Areias PMA, Belytschko T. A method for dynamic crack and shear band propagation with phantom nodes. Internat J Numer Methods Engrg 2006;67:868–93. 

- [64] Duan Q, Song JH, Menouillard T, Belytschko T. Element-local level-set method for three-dimensional dynamic crack growth. Internat J Numer Methods Engrg 2009;80:1520–43. 

- [65] Hansbo A, Hansbo P. A finite element method for the simulation of strong and weak discontinuities in elasticity. Comput Methods Appl Mech Engrg 2004;191:3523–40. 

- [66] Mergheim J, Kuhl E, Steinmann P. A finite element method for the computational modeling of cohesive cracks. Internat J Numer Methods Engrg 2005;63:276–89. 

- [67] Sanli Abdulkadir, Müller Christian, Kanoun Olfa, Elibol Cagatay, Wagner Martin FX. Piezoresistive characterization of multi-walled carbon nanotube-epoxy based flexible strain sensitive films by impedance spectroscopy. Compos Sci Technol 2016;122:18–26. 

- [68] Tada H, Paris PC, Irwin GR. The Stress Analysis of Cracks Handbook. 3rd ed.. New York: ASME Press; 2000. 

19 

