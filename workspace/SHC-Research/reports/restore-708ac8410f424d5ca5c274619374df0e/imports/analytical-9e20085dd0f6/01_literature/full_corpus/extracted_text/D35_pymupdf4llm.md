Engineering Fracture Mechanics 163 (2016) 1–22 



Contents lists available at ScienceDirect 

# Engineering Fracture Mechanics 

journal homepage: www.elsevier.com/locate/engfracmech 



## Finite element implementation and application of a cohesive zone damage-healing model for self-healing materials 



Ammar A. Alsheghri, Rashid K. Abu Al-Rub<sup>⇑</sup> 

Institute Center for Energy, Mechanical and Materials Engineering Department, Masdar Institute of Science and Technology, Abu Dhabi, United Arab Emirates 

### a r t i c l e i n f o 

### a b s t r a c t 

Article history: Received 5 March 2016 Received in revised form 13 June 2016 Accepted 15 June 2016 Available online 2 July 2016 

Keywords: Cohesive zone Self-healing materials Damage mechanics Traction-separation Resting time Crack closure effect 

Self-healing polymers have attracted intensive research interests during the last two decades for being high-potential sustainable materials for civil, military and aerospace applications. To better understand the self-healing phenomena, there is a need to model the time-and-temperature-dependent intrinsic self-healing mechanism at the micro scale and demonstrate crack initiation, propagation, closure and healing. This manuscript presents the numerical implementation of a phenomenological cohesive zone damagehealing model (CZDHM) for self-healing polymeric materials. The effects of temperature, pressure, resting time, instantaneous healing, history of healing and damage, and level of damage on the healing behavior of the material are incorporated in the model and investigated through parametric studies and numerical examples. Model predictions for healing experiments on a self-healing polymeric material are provided to show the capability of the CZDHM to capture self-healing. The proposed model promises a good starting basis for understanding the self-healing phenomena in self-healing materials. 

� 2016 Elsevier Ltd. All rights reserved. 

#### 1. Introduction 

Self-healing materials have attracted intensive research interests during the last decade because of their ability to sense and respond to damage and recover partially or completely the material properties. The development and understanding of such self-healing properties is of great potential for providing safer, cheaper, more sustainable and durable materials which can be utilized in the aerospace, defense and electronic industries. 

Crack healing reverses the cracking process and recovers partially or completely the material properties. In order to demonstrate crack healing, Fig. 1 shows the healing process of the thermoplastic polymer DurusWhite RGD430 which is a polypropylene-like material with a glass transition temperature of 35–37 �C. The sample is shown in Fig. 1(a) with a total volume of 2 cm<sup>3</sup> . The healing ability of this polymer was witnessed under scanning electron microscope (SEM) by observing the closure of microcracks. The sample polymer was produced using a 3D printer. Cracks were created in the sample using a razor blade as shown in Fig. 1(b). Then the sample was clamped and placed inside an oven to heal at 70 �C for 12 h. The experimental procedure is further explained in the Appendix. Fig. 1(c) and (e) displays pictures of cracks before healing whereas Fig. 1(d) and (f) shows that these cracks are partially healed after resting, heating and applying pressure. 

There exists a huge body of literature on self-healing materials. Wu et al. reviewed various self-healing mechanisms such as welding, patching, thermoplastic additives, photo induced healing, microencapsulation, and self-healing by nanoparticles 

> ⇑ Corresponding author. 

> E-mail addresses: rabualrub@masdar.ac.ae, rashedkamel@yahoo.com (R.K. Abu Al-Rub). 

> http://dx.doi.org/10.1016/j.engfracmech.2016.06.010 0013-7944/� 2016 Elsevier Ltd. All rights reserved. 

A.A. Alsheghri, R.K. Abu Al-Rub / Engineering Fracture Mechanics 163 (2016) 1–22 

2 

|Nomenclature||
|---|---|
|Ho|fracture energy<br>|
|n|normal to the interface|
|d, dN, dT|total, normal, and tangential displacement jumps across the interface|
|t, tN, tT<br>**f**i**f**i**f**i**f**i**f**i**f**|the total, normal, and tangential conjugate tractions|
|tT ¼<br>f**f**i f**f**i f**f**i f**f**i f**f**i f**f**<br>tT �tT<br>p<br>|the effective tangential traction|
|W<sup>B </sup>and W<sup>I</sup>|the bulk and interfacial free energy densities|
|U|the cohesive free energy per unit surface area of the fault|
|/, DN, and DT<br>|the bulk, tensile, and shear damage densities|
|C<sup>e </sup>and E<sup>e</sup>|the right Cauchy-Green elastic strain tensor and the Lagrange elastic strain tensor|
|F<sup>e</sup>|the elastic part of the deformation gradient|
|S|the elastic stress tensor|
|Y, YN and YT|the bulk, tensile, and shear damage forces|
|P<br>|the rate of energy dissipation due to damage growth, decohesion, and friction|
|P<sup>B</sup>|the rate of energy dissipation due to bulk damage growth|
|G andj|the shear and bulk elastic moduli|
|KN >0 and KT >|0 the normal and tangential elastic moduli of the interface|
|d<sup>o</sup><br>N <sup>and do</sup><br>T<br><br>|the normal and tangential separations at which interfacial damage starts|
|d <sup>f</sup><br>N <sup>and d f</sup><br>T<br>h|the normal and tangential separations at which full decohesion occurs<br>the hardening/softening modulus of the interface|



[1]. Yet, self-healing materials with intrinsic self-healing behavior received intensive research interests during the last two decades. One example is self-healing through thermally stimulated molecular interdiffusion which involves heating a thermoplastic polymer to above its glass transition temperature and healing occurs with the aid of applied pressure. Fig. 1 explains healing in a thermoplastic polymer through thermally stimulated molecular interdiffusion. This healing mechanism was first reported by Jud and Kausch [2]. They demonstrated the crack healing behavior of Poly-methyl methacrylate (PMMA) by heating fractured specimens to about 5–15 �C above their glass transition temperature Tg. During molecular interdiffusion, two polymer surfaces experience both wetting and diffusion [3–5]. Wetting is a short term healing step controlled by the surface energy where partial healing occurs because the crack surfaces contact and wet each other. Diffusion is a long term healing step that is a function of time, temperature, chemical structure, size of the molecules, and pressure. The thermal interdiffusion healing method proved to be the most sustainable for thermoplastic materials such that in these materials repeated healing of a crack can be achieved [3]. However, in the prescribed method, only non-covalent interactions can be established and no new covalent bonds are formed [6]. Chen et al. developed a thermally reversible covalent crosslinking self-healing material through the Diels-Alder (DA) reaction [6]. A cycloaddition of a multi-diene (multi-furan, F) and multi-dienophile (multi-maleimide, M) was used to prepare a highly cross-linked polymeric self-healing material. When the fractured sample is heated, thermal reversibility is accomplished through the DA reaction where the furan and maleimide moieties reconnect and the fractures mend [6,7]. Chen at al. reported that the exothermic polymerization-cross-linking process of the DA adduct is much faster at higher temperatures, reaching ‘‘completion” (95%) in just 3 h at 75 �C [6]. Various studies were conducted to experimentally validate the self-healing ability of DA-based materials [8–11]. 

The focus of this manuscript is to model self-healing materials that exhibit self-healing capabilities with a focus on identifying the factors which control and contribute to the self-healing behavior in such materials. So far many strides have been made to model the self-healing mechanism in various engineering materials at the continuum level [e.g., 12,13–19]. See Hager et al. [20] for a comprehensive review. The focus of this manuscript is on modeling intrinsic self-healing mechanisms. Multiple attempts have been made to model the intrinsic self-healing phenomenon for different materials. These attempts have mainly focused on extending the continuum damage mechanics framework to a continuum damage-healing mechanics framework [14–16,19]. Initially, Abu Al-Rub et al. extended the classical continuum damage mechanics framework by introducing the zero stress time-dependent natural healing configuration, and proposed a time-dependent micro-damage healing model to describe self-healing [15]. The aforementioned studies treated healing as the reduction of the damaged area and damage density regardless of the crack propagation or healing mechanisms. In order to better understand the self-healing behavior, there is a need to model the intrinsic self-healing mechanism at micro-scale and demonstrate crack initiation, propagation, and closure upon healing. This should be coupled with all factors that affect the self-healing ability of the material such as temperature, pressure, time, and history of damage and healing in the material. To achieve this, we adopt a cohesive zone healing approach. Recently, a simple phenomenological cohesive zone damage-healing model (CZDHM) for selfhealing materials has been developed based on the principle of virtual power and the laws of thermodynamics [21,22]. The model incorporated the influence of the intrinsic material properties as well as the external effects such as loading, 

A.A. Alsheghri, R.K. Abu Al-Rub / Engineering Fracture Mechanics 163 (2016) 1–22 

3 



<!-- Start of picture text -->
(a)  (b)<br>2<br>:52:50 PM 3.00 kV<br>(c)   (d)<br>1<br>黎 2/26/2015<br>(e) (f)<br><!-- End of picture text -->

Fig. 1. Demonstration of self-healing for a thermoplastic polymer via SEM: (a) DurusWhite RGD430 sample produced using a 3D printer and coated with silver paint on the sides; (b) cracks perpendicular to printing lines created in the sample using a razor blade; (c) and (e) cracks before healing; (d) and (f) cracks after healing. 

temperature, and time on both damage and healing evolution within the material. The well-known nominal, healing and effective configurations of classical continuum damage-healing mechanics were extended to represent cohesive zone configurations in self-healing materials. A new physically-based internal crack healing state variable was proposed for describing healing evolution within the crack cohesive zone. In fact, the cohesive zone approach bridges the length scale between the atomistic level and the continuum level. In addition, the cohesive zone modeling eliminates the singularity of stress and involves a physical approach for predicting the creation of new free surfaces which provides an advantage when compared to fracture mechanics. 

The cohesive zone formulations were first introduced by Barenblatt [23] who investigated the formation of equilibrium cracks during brittle fracture and Dugdale [24] who postulated the cohesive zone concept to plastic yielding of steel. Both 

A.A. Alsheghri, R.K. Abu Al-Rub / Engineering Fracture Mechanics 163 (2016) 1–22 

4 

Barenblatt and Dugdale considered two regimes; the first is a fracture or plastic zone while the other is modeled as linear elastic. After that, several cohesive zone/surface constitutive models were proposed to describe fracture of various types of materials (see Hillerborg et al. [25], Needleman [26], Tvergaard [27], Xu and Needleman [28], Ortiz and Pandolfi [29], Elices et al. [30], Chaboche [31], Hui et al. [32], de Borst et al. [33], Abu Al-Rub and Palazotto [34] and Park and Paulino [35] for reviews of the cohesive zone models and their implementations). However, to the authors’ best knowledge, the first cohesive zone/surface model developed using thermodynamics for modeling crack healing was proposed by Alsheghri and Abu Al-Rub [21]. Therefore, the focus of the current paper is on the development, numerical implementation, and experimental validation of an improved CZDHM as compared to that by Alsheghri and Abu Al-Rub [21]. 

This paper is organized in five sections ranging from introduction and literature review to the CZDHM description, numerical implementation of the CZDHM, results and discussions concerned with parametric studies, numerical examples, and model predictions for PMMA to show the novel aspects of the proposed CZDHM, and conclusions. 

Notation. Hereafter, first-order tensors are represented in small bold letters while higher order tensors are denoted by capital bold letters, ð:Þ and ð:Þ indicate tensor contraction (i.e. a:b ¼ aibi and A : B ¼ AijBij), and superimposed dot (<sup>.</sup> ) stands for differentiation with respect to time t. 

#### 2. Cohesive zone damage-healing model (CZDHM) 

The CZDHM framework is characterized by two constitutive laws; the first is a volumetric law that relates stress and strain in the bulk material whereas the second is a traction-separation relation across a prescribed cohesive zone. The whole crack region can be divided into two parts; the first is where the crack surfaces are free of tractions whereas the second part is where a distribution of cohesive tractions exists such that this distribution is a function of the separation that is driven by damage and healing internal state variables. Based on this assumption, the damage and healing configurations of a single crack are illustrated in Fig. 2. This is based on the continuum natural configuration that was introduced in Abu Al-Rub et al. [15] and elaborated on by Darabi et al. [14]. Upon resting and/or heating, healing initiates at the crack tips where the bonding strength rb due to the high atomistic potential causes the two crack surfaces to merge within the cohesive zone length k as argued by Schapery [36]. The apparent healing configuration shown in Fig. 2(b), which is obtained through resting/heating the damaged configuration in Fig. 2(a), involves a cohesive zone where healing occurs, crack surfaces where the bonding stress is zero, and an intact (undamaged) material. As the normal and tangential separations dN and dT decrease towards the crack tips, the conjugate tractions (tN and tT) within the cohesive zone increase due to the gain in bond strength rb and surface energy by the healing mechanism (Fig. 2(d) and (e)). Upon excluding both the damaged and healed zones from the healing configuration a fictitious effective configuration, Fig. 2(c), is reached which only contains the intact material and has an effective area less than Fig. 2(a) or (b). 

The laws of thermodynamics along with the principle of virtual power were used to derive a phenomenological cohesive zone healing model CZDHM [21]. In this CZDHM, the local static/dynamic macroforce balance, the boundary traction, the 



<!-- Start of picture text -->
Damaged Configuration  Healing Configuration  Fictitious Effective<br>Configuration<br>Resting/Heat  Remove Crack Zone<br>(c)<br>(a) (b)<br>T<br>N<br>n<br>(d) b<br>(e)<br><!-- End of picture text -->

Fig. 2. Cohesive damage-healing configurations: (a) damaged configuration obtained initially or during the loading process; (b) crack healing configuration obtained by subjecting the damaged configuration to a resting time and/or heating; (c) effective (undamaged) configuration including only intact material surrounding the crack surfaces and healed zones; (d) crack separations; and (e) bond strength along the healed zone. 

A.A. Alsheghri, R.K. Abu Al-Rub / Engineering Fracture Mechanics 163 (2016) 1–22 

5 

damage microforce balance, and the healing microforce balance were derived based on the principle of virtual power to incorporate healing in a cohesive zone model. Next, the damage and healing thermodynamic forces were decomposed into energetic and dissipative components along the same lines of Abu Al-Rub and Darabi [5]. In other words, the healing process is modeled as a combination of energetic and dissipative processes. Helmholtz free energy was used to derive the energetic components whereas the maximum rate of energy dissipation principle was used to obtain the dissipative counterparts. Then, the cohesive traction-separation constitutive equations and the damage and healing evolution laws were derived based on assuming analytical expressions for Helmholtz free energy and the rate of energy dissipation. In what follows, we present a summary of CZDHM and reader is advised to refer to [21] for details related to the derivation of the model. 

In a cohesive zone model d denotes the displacement jump vector across the cohesive zone (i.e. separation) and t denotes the conjugate traction vector in the apparent configuration that is shown in Fig. 2(b). One can decompose d and t into normal and tangential components as demonstrated by Fig. 2(d) such that: 





where n indicates the normal to the surface of the crack, and subscripts ‘‘N” and ‘‘T” indicate the normal and tangential components, respectively. The apparent traction t is expressed in terms of the effective traction<sup>��</sup> t of the fictitious effective configuration, shown in Fig. 2(c), such that: 



The non-dimensional parameter b is defined as: 



where HðxÞ denotes the Heaviside step function such that H ¼ 1 for x P 0 and H ¼ 0 for x < 0; DN and DT are the effective damage variables defined as: 



The internal state variables DN and DT are degradation variables of the normal and tangential bonding strengths, respectively. They are non-dimensional damage variables representing the damaged fraction of the cohesive bonds and ranging between 0 and 1 such that D<sup>_</sup> P 0. Additionally, D ¼ 0 indicates no damage and D ¼ 1 represents complete damage of the cohesive bonds, i.e. complete debonding. On the other hand, the internal state variables hN and hT are healing variables of the normal and tangential bonding strengths, respectively, such that h<sup>_</sup> P 0. These non-dimensional healing variables represent the healed fraction of the damaged cohesive bonds and range from 0 to 1 with h ¼ 0 indicating no healing and h ¼ 1 representing complete healing of the damaged cohesive bonds, i.e. rebonding. The effective damage variable D is defined along the same lines of Abu Al-Rub et al. [15] to represent the damage and healing phenomena in a single term; such that D ¼ 0 indicates no damage and occurs when D ¼ 0 or h ¼ 1 whereas D ¼ 1 indicates complete damage and occurs when D ¼ 1 and h ¼ 0. Hence, the evolution of damage and healing can be monitored by investigating the evolution of D with time. On the contrary to D and h, D could increase with time indicating damage or decrease with time indicating healing. In other words, D<sup>~~_~~</sup> could be >0 or <0. The Heaviside step function is introduced in Eq. (4) to indicate that interfacial damage does not occur during pure compression. Therefore, interfacial damage occurs when the interface is under tension and/or shear. However, that does not also mean that healing does not occur under pure compression as will be emphasized later. Note that, in this work, the possibility of negative separation is numerically allowed such that dN ¼ 0 represents an equilibrium separation state and dN < 0 represents a compression state. The effective normal and tangential traction components are related to the separations according to the following traction-separation relationship: 



such that K is the undamaged elastic stiffness of the interface and d<sup>L</sup> is the constitutive thickness of the cohesive element. The normal and tangential traction components in the apparent configuration can now be obtained by substituting Eq. (6) into Eq. (3) such that: 



The behavior under normal tension (i.e. when dN > 0) reduces Eq. (7) to: 



But for compression (i.e. when dN < 0) Eq. (7) reduces to: 

A.A. Alsheghri, R.K. Abu Al-Rub / Engineering Fracture Mechanics 163 (2016) 1–22 

6 

ð9Þ 



The evolution equations for damage and healing are both time-dependent. In addition, these evolution equations are equivalent for both normal and tangential components. Hence, subscript i is used to denote either normal or tangential. The rate of damage is defined as: 



where C<sup>d</sup> i<sup>is the damage fluidity parameter that determines how fast the material damages; Yth</sup> i<sup>is the damage threshold force</sup> and Y i is the thermodynamic damage driving force such that: 



where d<sup>th</sup> i<sup>is the threshold separation after which damage initiates. Fig. 3 demonstrates a graphical representation of the pre-</sup> scribed thermodynamics damage forces. The material parameters q and n control the energy dissipation during damage; q defines the contribution of the damage driving force to energy dissipation whereas n describes the relation between energy dissipation during damage and the history of damage. 

The cohesive healing variable in the normal and tangential directions is postulated as: 



where hi;int represents the instantaneous healing term, i.e. wetting, whereas h<sup>_</sup> i represents the time-dependent term, i.e. diffusion, such that: 



where C<sup>h</sup> i<sup>is the healing fluidity parameter that determines how fast the material heals; m1, m2, and m3are material param-</sup> eters that control energy dissipation during healing. The parameters m1, m2, and m3 represent the effect of history of healing, history of damage, and crack-closure upon compression on energy dissipation during healing, respectively. These parameters could be identified by conducting careful micro-deformation experiments on self-healing materials and establishing traction-separation curves. Alternatively, atomistic simulations of the damage/healing processes at the cohesive zone interface could be useful in finding these parameters. The term ð1 � sNÞ<sup>m3</sup> represents the crack closure effect such that the variable sN is defined as: 



where hi is the Macaulay brackets. The crack-closure effect is incorporated to indicate that compression aids healing. Note that Eqs. (10) and (13) incorporate the effective damage variable instead of the damage variable which is an improvement on the assumption used previously by Alsheghri and Abu Al-Rub [21]. The damage and healing fluidity parameters are functions of temperature T and could be defined as Arrhenius-type temperature dependence along the same lines of Abu Al-Rub et al. [15], such that: 



Fig. 3. Graphical representation of threshold and driving damage forces. 

A.A. Alsheghri, R.K. Abu Al-Rub / Engineering Fracture Mechanics 163 (2016) 1–22 

7 

ð15Þ 



where C<sup>d</sup> 0<sup>and Ch</sup> 0<sup>are the damage and healing fluidity parameters at the reference temperature T0, respectively. The constants</sup> c1 and c2 are the damage and healing temperature coupling model parameters, respectively. The parameter C<sup>h</sup> 0<sup>can be defined</sup> in terms of fundamental material properties along the same lines of Schapery [36] such that: 



where D0, D1 and a are the transient creep compliance parameters for the undamaged material; G is the surface energy; m is Poisson’s ratio; k is a material constant defined in terms of a. Eq. (13) describes the evolution of the normal and tangential healing variables. It states that the healing variable h during the diffusion step is a function of time (i.e. resting period), temperature, applied stress (i.e. crack-closure effect), level of damage, material properties (i.e., surface energy) and the history of healing. The term ð1 � hiÞm1 indicates the dependence of the healing rate on the history of healing. For example, by assuming 0 < m1 6 1, the healing rate increases as healing increases. Also, the term ð1 � DiÞm2 entails the dependence of the healing rate on the history of the effective damage. For instance, assuming m2 P 1 the healing rate decreases as the effective damage increases which sounds intuitively logical. Note that m1 and m2 cannot be negative to avoid divergence upon complete damage, i.e. D ¼ 1, or complete healing, i.e. h ¼ 1. The incorporation of the crack-closure term,ð1 � sNÞ<sup>m3</sup> , in Eq. (13) suggests that pressure enhances healing. For instance, upon compression dN is negative. Assuming m3 ¼ �1, greater compression intensifies the term ð1 � sNÞ<sup>m3</sup> and increases the healing rate. 

Needleman highlighted the strengths and weaknesses of several cohesive surface models and discussed various methods to develop the existing models [37]. He highlighted the important effect of adding viscosity to the cohesive formulations on the solution stability and convergence of quasi-static problems. Note that viscosity is incorporated in the evolution of both damage and healing. Yet, the term fluidity is used instead to reflect the diffusion and cross-linking that occur upon healing. Most of the proposed self-healing concepts describe healing in a single step either by in-situ curing of a new phase or a permanent resealing of newly exposed surfaces [1]. In contrast to the aforementioned mechanisms, healing in biological systems proceed via a multi-step mechanism. For example, the healing mechanism of a cut in the skin relies on fast forming patches to seal and protect the damaged skin followed by a slow regeneration of the final repair tissue [1]. Therefore, the introduction of multi-step healing mechanisms will enhance the performance of newly developed self-healing materials. Eq. (12) incorporates a multi-step healing mechanism composed of an instantaneous healing process characterized by hi;int and a time-dependent healing process described by the material derivative with respect to time h<sup>_</sup> i. This is also an improvement on the initial model proposed by Alsheghri and Abu Al-Rub where only the time-dependent component was considered [21]. 

It is worth mentioning that a very recent model based on the rate of chemical reactions was proposed by Sia NematNasser and coworkers to describe the conversion behavior of a thermally reversible Diels-Alder cross-linking polymer [38,39]. In the prescribed model the reaction rate evolves the same way as Eq. (13) without the effect of pressure which indicates the capability of the proposed CZDHM in modeling thermally reversible cross-linking self-healing materials. The proposed CZDHM would also be able to predict stress whitening due to micro-cracks in mineral filled acrylics that was studied and quantified by Gunel and Basaran [40]. The healing of these micro-cracks could also be modeled by our proposed model. 

One way to elucidate the effect of temperature on healing, as proposed by the phenomenological CZDHM, is through the Diels-Alder based healable materials. These materials have the capability to undergo the Diels-Alder (DA) cycloaddition reaction which allows for thermally reversible cross-linking to occur [41]. DA reaction is initiated by a thermal stimulus. One may intuitively argue that cross-linking reaction kinetics could be accelerated as temperature rises which increases the healing efficiency. Oehlenschlaeger et al. performed temperature dependent rheology experiments on a recently developed novel polymer with intrinsic cross-linked character [42]. They demonstrated a successful cross-linking of the material and an extremely fast reaction kinetics upon increasing temperature. 

#### 3. Numerical implementation of the CZDHM 

As alluded earlier, our framework assumes that the material can be decomposed into two regions. The first region is a cohesive zone where the proposed CZDHM is to be implemented whereas the second part is the bulk region where elastic, viscoelastic, or viscoelastic/viscoplastic properties are implemented. This framework is implemented in the commercial finite element code Abaqus via the user material subroutine UMAT [43]. Strain-controlled testing was considered in Abaqus environment. The strain increments are provided to UMAT by Abaqus. Using the material properties such as stiffness, the effective tractions are obtained. Next, the damage and healing internal state variables defined in Eqs. (10) and (13) are calculated as follows: 



ð17Þ 

A.A. Alsheghri, R.K. Abu Al-Rub / Engineering Fracture Mechanics 163 (2016) 1–22 

8 

where Dt is the time increment. The Newton-Raphson technique is used to calculate the damage increment at the current time, i.e. DD<sup>tþDt</sup> , as follows: 



where 





Note that damage does not evolve until the separation exceeds a threshold value; i.e. d<sup>th</sup> i > di. A similar procedure can be applied to calculate the healing variable: 



where 





After updating the damage and healing variables, the effective damage variable D is calculated as described by Eq. (5) and used to update the tractions at the current increment. The numerical implementation flow chart is given in Fig. 4. 



<!-- Start of picture text -->
Known tractions t t , separations δ t , and state variables  t t , Dt , ht , & Dt<br>Given   Δδ t +Δ t  and thus δ t +Δ t Get material properties<br>Update effective tractions  t t +Δ t<br>Calculate damage increment  Δ D t +Δ t  using Newton-Raphson<br>Update damage variable  D t +Δ t<br>Calculate healing increment  Δ ht +Δ t  using Newton-Raphson<br>Update healing variable  ht +Δ t<br>Update effective damage variable  Dt +Δ t<br>Update tractions t t +Δ t  and state variables  t t +Δ t , D t +Δ t , ht +Δ t , & Dt +Δ t<br><!-- End of picture text -->

Fig. 4. Flow chart of numerical implementation of CZDHM. 

A.A. Alsheghri, R.K. Abu Al-Rub / Engineering Fracture Mechanics 163 (2016) 1–22 

9 

Eqs. (10) and (13) suggest that the model is able to capture damage and healing simultaneously. However, our focus is to model self-healing in materials for which the time scale for healing is relatively much greater compared to damage time scale, i.e. C<sup>h</sup> � C<sup>D</sup> . 

Therefore, simultaneous healing and damage do not occur at the same time for all examples presented in this manuscript. Eq. (10) applies when d > d<sup>th</sup> which triggers damage evolution whereas Eq. (13) applies when d 6 d<sup>th</sup> which activates the healing mechanism of the degraded bonds. Hence, healing does not evolve during damage and vice versa. In addition, once the healing variable reaches unity (i.e., complete healing), the damage and healing state dependent variables are reset to zero and damage evolution becomes possible upon reloading. Note that the resetting condition is based on the assumption that upon complete healing the material fully recovers its original properties. In addition, healed zones are susceptible to damage upon reloading. Therefore, the healing variable is reset to zero upon reloading and the damage variable is reset to equal the effective damage variable. This assumption is justified by the fact that the material experiences a new natural state upon intrinsic healing. In other words, intrinsic healing returns the damaged material to a state with less damage. The numerical examples provided in the following section will further illustrate the various features of the CZDHM, the model parameters, and the numerical implementation. 

#### 4. Numerical results and examples 

This section demonstrates the various features of the current CZDHM. First of all, a parametric study is conducted on a single 2D cohesive element COH2D4 with dimensions of 1 mm � 1 mm to understand the influence of the different model parameters on healing. After that, the cohesive zone is incorporated into a compact tension (CT) problem to carry out model predictions on self-healing of PMMA. The effects of the damage model parameters on traction-separation curves during mode I fracture were highlighted in [21,22]. It was concluded that parameters U<sup>d</sup> , K, dth and q affect the magnitude of the tractions in terms of the peak traction and the fracture energy whereas parameter n influences the softening response of the traction-separation curve. 

#### 4.1. Example 1: Parametric study on healing parameters 

The objective of this section is to provide a physical insight into the healing model parameters. All examples presented in this section demonstrate healing of mode I fracture. The loading history is shown in Fig. 5(a). The element is loaded with a constant strain rate of 0.001/s until it is partially damaged. Then, the load is removed with the same strain rate until strain reaches zero. After that, the material remains in rest in order to partially heal. It should be noted here that an instantaneous healing is considered with 10% recovery in the value of the healing variable h at the beginning of the resting period, i.e. hi = 10%. Finally, the material is reloaded with the same initial strain rate. Fig. 5(b) demonstrates the evolution of the damage variable, healing variable, and effective damage variable with time. The effective damage variable D evolves during the first loading-unloading steps. Fig. 5(b) shows that no healing occurs during the loading step (i.e. 0 < t < 200 s), therefore the damage variable coincides with the effective damage variable because the healing variable is zero. Note that damage evolves faster during loading as compared to unloading. In fact, the proposed model predicts a nonlinear response of traction during unloading because damage could also evolve during unloading as illustrated in Fig. 5(b). The healing variable evolves during the resting time (i.e. 200 < t < 1000 s). Note that there is a jump in the value of the healing variable from 0 to 0.1 just before t = 200 s. This is due to instantaneous healing which happens due to the wetting phenomena when the crack surfaces are brought together into contact. Fig. 5(b) shows that the effective damage variable D decreases during the resting period due to the increase in the value of h whereas the damage variable D remains constant indicating no further damage during this period. Note that healing is triggered just before the separation reaches zero, when d 6 d<sup>th</sup> , during the unloading step. This is also demonstrated in Fig. 5(c) where the material recovers part of its stiffness at the unloading-loading point particularly at greater U<sup>h</sup> values. The response of the healing variable with time is linear in Fig. 5(b) because the exponents of the terms ð1 � hÞ and ð1 � DÞ are unity as shown in Table 1 and the resting period is not long enough to trigger nonlinearity. At the point of unloading/reloading the healing variable is reset to zero and the damage variable is reset to equal the effective damage variable. This is because we assume that the material returns to a previous natural state with less damage due to healing. 

A parametric study on the effect of healing fluidity parameter U<sup>h</sup> on traction-separation curves, traction-time response, damage variable, healing variable, and effective damage variable is presented in Fig. 5(c)–(g), respectively. The value of U<sup>h</sup> is varied while all other material parameters are kept constant as tabulated in Table 1. Because no healing occurs during the first loading-unloading steps, the initial loading-unloading cycle is independent of U<sup>h</sup> as evident in Fig. 5(c) and (d). However, after resting and during the reloading step, the response of traction-separation curve depends on the value of U<sup>h</sup> . Fig. 5 (c) and (d) demonstrates that stiffness and strength recovery during reloading becomes greater as the healing fluidity parameter increases. In addition, the figures show that complete healing occurs when U<sup>h</sup> = 0.01/s whereas partial healing is achieved at the other two smaller values. 

Fig. 5(e) shows the evolution of damage variable with time. Note that the damage variable is reset at t = 1000 s, due to healing, to equal the value of the effective damage variable. Since complete healing occurs when U<sup>h</sup> = 0.01/s, the damage 

A.A. Alsheghri, R.K. Abu Al-Rub / Engineering Fracture Mechanics 163 (2016) 1–22 

10 



<!-- Start of picture text -->
20 1<br>- Healing Variable<br>0.8 --Effective Damage Variable<br>15<br>...-Damage Variable<br>0.6<br>10<br>0.4<br>Strain (%)<br>5<br>0.2<br>0<br>0 200 400 600 800 1000 1200 0 200 400 600 800 1000 1200<br>Time (sec) Time (sec)<br>(a) (b)<br>- · ΓH=0.01/sec<br>-·ΓH=0.01/sec<br>30 --TH=0.001/sec 30<br>5/00000=I…. --ΓH=0.001/sec<br>.-Γ=0.0001/sec<br>20 20<br>Traction (MPa) 10 Traction (MPa)10<br>0.04 0.08 0.12 0.16 0.2 0 200 400 600 800 1000 1200<br>Separation (mm) Time (sec)<br>(c) (d)<br>1 1<br>-·Γu=0.01/sec<br>0.8 --TH=0.001/sec 0.8 -·ΓH=0.01/sec<br>.…ΓH=0.0001/sec --Γ=0.001/sec<br>0.6 0.6 .……ΓH=0.0001/sec<br>0.4 0.4<br>Damage Variable0.2 Healing Variable0.2<br>0 0<br>0 200 400 600 800 1000 1200 0 200 400 600 800 1000 1200<br>Time (sec) Time (sec)<br>(e) (f)<br>1<br>-Γu=0.01/sec<br>80 --Γ=0.001/sec<br>….=0.0001/sec<br>0.6<br>C--------<br>0.4<br>0.2<br>E f ective Damage Variable<br>0<br>0 200 400 600 800 1000 1200<br>Time (sec)<br>(g)<br><!-- End of picture text -->

Fig. 5. (a) Loading history; effect of healing fluidity parameter U<sup>h</sup> on (c) traction-separation curves; (d) traction-time curves; (e) damage variable; (f) healing variable; and (g) effective damage variable. 

A.A. Alsheghri, R.K. Abu Al-Rub / Engineering Fracture Mechanics 163 (2016) 1–22 

11 

Table 1 

Input values for studies performed on healing model (examples 1–3). 

||Fig. 5|Fig. 6|Fig. 7|Fig. 8|Fig. 9|Fig. 10|Fig. 11|
|---|---|---|---|---|---|---|---|
|U<sup>d</sup>|0.001/s|0.001/s|0.001/s|0.001/s|0.001/s|0.001/s|0.001/s|
|K|1000 MPa|1000 MPa|1000 MPa|1000 MPa|1000 MPa|1000 MPa|1000 MPa|
|d<sup>L</sup>|1 mm|1 mm|1 mm|1 mm|1 mm|1 mm|1 mm|
|n|1|1|1|1|1|1|2|
|q|0.5|0.5|0.5|0.5|0.5|0.5|0.5|
|dth|10lm|10lm|10lm|10lm|10lm|10lm|1lm|
|U<sup>h</sup>|Variable|0.001/s|0.001/s|0.0001/s|0.001/s|0.001/s|0.01/s|
|m1|1|Variable|1|1|1|1|0.5|
|m2|1|1|Variable|1|1|1|1|
|m3|1|1|1|1|1|Variable|1|
|tr|800 s|800 s|800 s|Variable|800 s|1000 s|0|
|hi|0.1|0.1|0.1|0.1|Variable|0.1|0.1|



variable was automatically reset to 0. Fig. 5(f) and (g) shows the evolution of the healing variable and the effective damage variable with time, respectively. One may observe that the healing variable evolves faster as the healing fluidity parameter increases. Note that the nonlinearity of the healing variable response becomes apparent as the healing fluidity parameter increases. Also, note from Fig. 5(g) that the final value of D differs for different U<sup>h</sup> indicating that increasing U<sup>h</sup> mitigates final crack nucleation. 

The next study investigates the influence of healing history parameter m1 on healing. This parameter controls the contribution of the healing history of the material on the healing behavior at the current step, i.e. h<sup>_</sup> / ð1 hÞm1 . It is observed from Fig. 6 that healing is improved as m1 decreases. Note that one should distinguish between the following two cases: (1) m1 P 1 which physically results in a decreasing rate of the healing variable at the current step and (2) m1 < 1 which yields an increasing rate of the healing variable at the current step. Fig. 6(a) and (b) depicts the response of the traction versus separation and time, respectively. Both figures display a recovery of the material stiffness and strength during the reloading process due to healing. Fig. 6(c) illustrates that the healing rate is faster as m1 decreases. This is reflected in Fig. 6(d) where a 



<!-- Start of picture text -->
�  m1 = 0.5 �· m1 = 0.5<br>30 30<br>-m1=1 �m1=1<br>�-m1 = 2  m1 = 2<br>20 20<br>Traction (MPa)10 Traction (MPa)10<br>0 0<br>0.05 0.1 0.15 0.2 0 200 400 600 800 1000 1200<br>Separation (mm) Time (sec)<br>(a) (b)<br>0.5<br>�  m1 = 0.5 �· m1 = 0.5<br>0.4 —m₁=1 0.8 m1=1<br>�-m1= 2 �-m₁=2<br>0.3 0.6<br>0.2 0.4<br>Healing Variable0.1 0.2<br>0 E f ective Damage Variable<br>0 200 400 600 800 1000 1200 200 400 600 800 1000 1200<br>Time (sec) Time (sec)<br>(c) (d)<br><!-- End of picture text -->

Fig. 6. Effect of healing history exponent m1 on (a) traction-separation curve; (b) traction-time response; (c) healing variable; and (d) effective damage variable. 

A.A. Alsheghri, R.K. Abu Al-Rub / Engineering Fracture Mechanics 163 (2016) 1–22 

12 



<!-- Start of picture text -->
0.8<br>� m2 = 0.1<br>30 �-m2=1 �· m2 = 0.1<br>…m2 = 2 0.6 �-m2=1<br>…m2 = 2<br>(MPa)20 Variable<br>Traction  0.4<br>10 0.2<br>Healing<br>0<br>0004 80'0 0.12 0.16 0.2 00 200 400 600 800 1000 1200<br>Separation (mm) Time (sec)<br>(a) (b)<br>�  m2 = 0.1<br>0.8 �-m2 = 1<br>Variable<br>m2 = 2<br>0.6<br>0.4<br>Damage<br>E f ectiveI 0.2<br>200 400 600 800 1000 1200<br>Time (sec)<br>(c)<br>Fig. 7. Effect of damage history exponent m22 on (a) traction-separation curves; (b) healing variable; and (c) effective damage variable.<br>greater drop in the value of the effective damage variable is observed as m1 m11 decreases. However, note from Fig. 6 Fig. 6(d) that the<br>of D does not differ for different m11 indicating that increasing m11 does not mitigate final crack nucleation.<br>Following, the effect of damage history exponent m2 m22 on healing is investigated in Fig. 7. The value of the damage history Fig. 7. The value of the damage history. The value of the damage history<br>is varied while all other material parameters are kept constant as provided by Table 1.. Fig. 7(a)(a) shows<br>in stiffness and strength during reloading is better at lower values of m2.2.. Fig. 7(b)(b) shows that the healing<br> increases during the resting period which leads to a reduction in the effective damage variable D as evident in Fig. 7 as evident in Fig. 7 Fig. 7(c). The<br>variable response is linear in all cases of this example because the resting time is relatively small. Note<br>in the effective damage variable becomes more significant as the damage history exponent decreases.<br>values of m22 contribute better to the healing behavior and yield a higher increase in the value of h.. In other<br>heals faster as it becomes less dependent on the damage history. Also, note from Fig. 7(c)(c) that the<br>slightly differs for different m22 values indicating that decreasing m22 slightly mitigates final crack nucleation.<br>0.7<br>0.6<br>0.8 � tr = 1000 sec<br>0.5<br>� -tr = 10000 sec<br>0.4 Variable0.6 —tr = 100000 sec<br>0.3 � tr = 1000 sec 0.4<br>0.2 � -tr = 10000 sec<br>—tr = 100000 sec Healing0.2<br>0.1<br>E f ective Damage Variable 0<br>0.2 0.4 0.6 0.8 1 0 0.2 0.4 0.6 0.8<br>Normalized time (t/tr) Normalized time (t/tr)<br>(a) (b)<br><!-- End of picture text -->

Fig. 7. Effect of damage history exponent m22 on (a) traction-separation curves; (b) healing variable; and (c) effective damage variable. 

greater drop in the value of the effective damage variable is observed as m1 m11 decreases. However, note from Fig. 6 Fig. 6(d) that the final value of D does not differ for different m11 indicating that increasing m11 does not mitigate final crack nucleation. 

Following, the effect of damage history exponent m2 m22 on healing is investigated in Fig. 7. The value of the damage history Fig. 7. The value of the damage history. The value of the damage history exponent is varied while all other material parameters are kept constant as provided by Table 1.. Fig. 7(a)(a) shows that the recovery in stiffness and strength during reloading is better at lower values of m2.2.. Fig. 7(b)(b) shows that the healing variable h increases during the resting period which leads to a reduction in the effective damage variable D as evident in Fig. 7 as evident in Fig. 7 Fig. 7(c). The healing variable response is linear in all cases of this example because the resting time is relatively small. Note that the decline in the effective damage variable becomes more significant as the damage history exponent decreases. Therefore, lower values of m22 contribute better to the healing behavior and yield a higher increase in the value of h.. In other words, the material heals faster as it becomes less dependent on the damage history. Also, note from Fig. 7(c)(c) that the final value of D slightly differs for different m22 values indicating that decreasing m22 slightly mitigates final crack nucleation. 

Fig. 8. Effect of resting time tr on (a) effective damage variable and (b) healing variable. 

A.A. Alsheghri, R.K. Abu Al-Rub / Engineering Fracture Mechanics 163 (2016) 1–22 

13 

Fig. 8 demonstrates the influence of resting time tr on healing. The values of the model input parameters are given in Table 1. Fig. 8(a) and (b) shows the evolution of the effective damage variable D and the healing variable h during a normalized resting period, respectively. It is observed from Fig. 8(a) that D drops significantly at longer rest periods due to the substantial increase in the healing variable as evident in Fig. 8(b). Fig. 8 also shows that the response of damage and healing internal state variables becomes nonlinear at longer resting periods. 

The last study in this example investigates the influence of instantaneous healing hi on the traction-separation curves and the effective damage variable response. The value of hi was varied in Fig. 9 whereas all other material properties were kept constant as shown in Table 1. Increasing hi enhances the strength and stiffness recovery as shown in Fig. 9(a) and leads to further decrease in the effective damage variable as demonstrated by Fig. 9(b). 

The previous parametric studies revealed that decreasing m1 and m2 enhances self-healing. It was also demonstrated that increasing the temperature-dependent variable (C<sup>h</sup> ), resting time (tr), and instantaneous healing or wetting hi improves selfhealing. 

#### 4.2. Example 2: The crack-closure effect 

Next, the effect of applied pressure on healing is demonstrated in Fig. 10. The applied pressure is characterized by the crack-closure term ð1 sNÞ<sup>m3</sup> in Eq. (13). The loading history of this example is presented in Fig. 10(a). This example is conducted to evaluate the influence of pressure or compression in enhancing healing. After the first loading/unloading cycle, the element is compressed at a strain rate of 0.001/s and left under compression for a period of time to heal. Then, the compressive loading is released and the element is reloaded in tension. The effect of crack-closure is investigated by varying the material parameter m3 while keeping all other parameters constant as shown in Table 1. Fig. 10(b) shows tractionseparation curves. It is inferred from this figure that lower values of m3 yield better recovery in the material strength and stiffness. Fig. 10(c) and (d) displays the evolution of the healing variable h and the effective damage variable D versus time after the resting period is over, respectively. The decline of D and the increase in h are greater at lower values of m3, i.e. 2. One could conclude from this study that the applied pressure improves healing. Wool and O’Connor argued that the applied pressure is necessary to establish the contact and facilitate wetting of the crack surfaces, however, the effect of pressure is less significant during the diffusion process [3]. 

#### 4.3. Example 3: Unloading/reloading relations 

This example discusses the unloading/reloading relations. The same cohesive element is considered again. The loading history is displayed in Fig. 11 where three cycles of loading/unloading are carried out. The input parameters for this examples are provided in Table 1. 

First, the response of the model without considering healing is evaluated. Fig. 12(a) displays the loading/unloading cycles with traction-separation curves whereas Fig. 12(b) shows the evolution of the effective damage variable D with time. Fig. 12 (a) shows that the slope of the traction-separation curve during loading decreases after each loading/unloading cycle which indicates a reduction in the stiffness of the material due to the damage evolution. It is also observed from Fig. 12(b) that damage evolves during unloading but at a slower rate. 

The same case is simulated again but with consideration of healing. As mentioned earlier, healing is triggered when d 6 d<sup>th</sup> . Fig. 13(a) illustrates that the material recovers portion of its stiffness at the unloading/reloading points which is attributed to instantaneous healing. Also, Fig. 13(b) demonstrates the decrease in the effective damage variable D at the proximity of these points. 



<!-- Start of picture text -->
- h=0.01 �h=0.01<br>30 �-h=0.1 --h=0.1<br>0.8<br>.…hj=0.3 .…h=0.3<br>0.6<br>20<br>- 0.4<br>Traction (MPa)<br>10<br>0.2<br>E f ective Damage Variable<br>0.04 0.08 0.12 0.16 0.2 200 400 600 800 1000 1200<br>Separation (mm) Time (sec)<br>(a) (b)<br><!-- End of picture text -->

Fig. 9. Effect of instantaneous healing on (a) traction-separation curves and (b) effective damage variable. 

A.A. Alsheghri, R.K. Abu Al-Rub / Engineering Fracture Mechanics 163 (2016) 1–22 

14 



<!-- Start of picture text -->
10<br>�m3 = 1<br>30<br>�-m₃=-1<br>5 m3 = -2<br>20<br>0<br>200 400 600 800 1000 12001400 1600<br>Strain (%) Traction (MPa)10<br>-5<br>0.02 0.04 0.06 0.08 0.1<br>-10<br>Time (sec) Separation (mm)<br>(a) (b)<br>0.8<br>�m3= 1 � m3 = 1<br>0.6 �-m3 =-1 �-m3 = -1<br>m3 = -2 0.6<br>m₃ = -2<br>0.4<br>0.4<br>Damage Variable<br>0.2<br>Healing Variable 0.2<br>E f ective I<br>0<br>0 200 400 600 800 1000 1200 1400 1600 200 400 600 800 1000 1200 1400 1600<br>Time (sec) Time (sec)<br>(c) (d)<br>Fig. 10. (a) Loading history of example 3; effect of crack-closure on (b) traction-separation curve; (c) effective damage variable; and (d) healing variable.<br>10<br>8<br>6<br>4<br>Strain (%)<br>2<br>0 100 200 300 400 500 600<br>Time (sec)<br>Fig. 11. Loading history of example 4.<br><!-- End of picture text -->

#### 5. Comparison with experimental results 

The current CZDHM could be calibrated to any type of self-healing polymeric materials by tuning the model parameters to match experimental results. However, due to the lack of experimental data on advanced cross-linking self-healing materials such as the DA materials, we provide the model predictions for the compact tension test (CT) of poly-methyl methacrylate (PMMA) which showed self-healing capability [2,44]. Several studies on the fracture of compact tension specimens were reported in literature [45–49]. These studies focused on molding damage but not healing. Fig. 14 displays the geometry and dimensions of the compact tension specimen considered in this study. The dimensions were selected to match the specimen used by Jun and Kausch [2]. The specimen is composed of three parts: two upper and lower parts representing the bulk of the material and a middle thin layer characterizing the cohesive zone where the proposed CZDHM is to be implemented. The specimen dimensions are 26 × 26 × 3 mm<sup>3</sup> . An initial crack, of size 7 mm in length and 0.5 mm in width, is introduced at the center of the specimen to motivate crack propagation through the cohesive zone along the central axis of symmetry. The two upper and lower holes are loading holes where cylindrical pins are inserted to pull the specimen. A similar set- 

A.A. Alsheghri, R.K. Abu Al-Rub / Engineering Fracture Mechanics 163 (2016) 

15 



<!-- Start of picture text -->
A.A. Alsheghri, R.K. Abu Al-Rub / Engineering Fracture Mechanics 163 (2016) 1–22 15<br>35 1<br>30<br>0.8<br>25<br>20 0.6<br>15 0.4<br>Traction (MPa) 10<br>0.2<br>5<br>0 E f ective Damage Variable<br>0 0.02 0004 0.06 0.08 0.1 0 100 200 300 400 500 600<br>Separation (mm) Time (sec)<br>(a) (b)<br>Fig. 12. Loading-unloading relation without healing.<br>35 1<br>30<br>0.8<br>25<br>20 0.6<br>15 0.4<br>Traction (MPa)10<br>0.2<br>5<br>E f ective Damage Variable<br>0 0.02 00.04 0.06 0.08 0.1 0 100 200 300 400 500 600<br>Separation (mm) Time (sec)<br>(a) (b)<br><!-- End of picture text -->

Fig. 13. Loading-unloading relations with instantaneous healing. 



<!-- Start of picture text -->
26<br>5<br>5 Cohesive Region<br>14<br>Initial Crack 0.50<br>12.75<br>∅5<br><!-- End of picture text -->



<!-- Start of picture text -->
Fig. 14. Compact tension (CT) specimen geometry and dimensions.<br><!-- End of picture text -->

up was adopted by Paulino and coworkers to simulate mode I fracture in asphalt concrete [50]. However, a disk-shaped compact tension specimen was employed and a bilinear cohesive model was adopted to represent the cohesive zone. 

Fig. 15 shows the finite element mesh of the CT specimen generated by Abaqus. The two upper and lower bulk parts are to be assigned properties representing the behavior of a particular material (i.e. elastic, viscoelastic, etc.). An isotropic linear elastic material model was implemented for the bulk. However, it will be interesting to investigate the viscoelastic behavior 

A.A. Alsheghri, R.K. Abu Al-Rub / Engineering Fracture Mechanics 163 (2016) 1–22 

16 



Fig. 15. Mesh of compact tension (CT) specimen generated by Abaqus. 

of the bulk on the healing response. The bulk was modeled with 2D 3-noded plane stress elements of type CPS3. Since the depth of the specimen is 3 mm, plane stress was considered for modeling. The cohesive layer in the center of the specimen was modeled with 2D 4-noded cohesive elements of the type COH2D4 which is composed of 4 integration points. The mesh was refined near the cohesive zone. The cohesive elements were featured to allow for element removal upon crack initiation and propagation. The total number of elements is 2652 elements composed of 2624 CPS3 elements for the bulk and 28 COH2D4 elements for the cohesive zone. 

The loading holes were modeled as rigid elements tied to the central points to represent the rigid loading pins. The loads are applied at the central points of the loading holes as illustrated in Fig. 15. The loading history is shown in Fig. 16. The specimen is loaded in tension with a strain rate of 0.5 mm/min until it is partially damaged. The load is released and the specimen is left to rest for a period of tr. Then it is reloaded with the same strain rate. 

A mesh sensitivity analysis shown in Fig. 17 was performed by refining the mesh in both the bulk region and the cohesive layer and comparing the load-displacement responses for the different cases. Fig. 17(a) shows the mesh sensitivity for the bulk elements. The number of cohesive elements was fixed to 28 COH2D4 while the number of bulk elements was varied. Fig. 17(a) shows that the bulk is mesh insensitive. Second, the number of bulk elements was fixed to 2624 whereas the number of cohesive elements was varied as shown in Fig. 17(b). The load-displacement response was not altered upon increasing the number of cohesive elements which reveals that the cohesive zone is mesh insensitive for mode I fracture. 



Fig. 16. Loading history of CT test of [2]. 

A.A. Alsheghri, R.K. Abu Al-Rub / Engineering Fracture Mechanics 163 (2016) 1–22 

17 



<!-- Start of picture text -->
3 3<br>- -2624 CPS3 Elements - -28 COH2D4 Elements<br>2.5 2.5<br>—5204 CPS3 Elements —56 COH2D4 Elements<br>2 2<br>1.5 1.5<br> ()  ()<br>0.5 0.5<br>1 2 3 4 5 2 3 4 5<br>Displacement (mm) Displacement (mm)<br>(a) (b)<br><!-- End of picture text -->

Fig. 17. Mesh sensitivity analysis for CT specimen considering (a) bulk elements with 28 COH2D4 elements and (b) cohesive elements with 2624 CPS3 elements. 

The healing efficiency is decided by the ratios of initial stress intensity factor of the polymer before and after healing. First, the value of the peak load Pmax is recorded and used to calculate the initial stress intensity factor as shown in the equation below which refers to the point of initiation of crack propagation: 

#### **f f** KIi ¼ YPmaxpa0=Wd ð23Þ 

where a0 is the initial crack length, W is the width of the specimen taken to be 26 mm, d is the depth of the specimen considered to be 3 mm, and Y is the K-calibration factor which is a function of the specimen width and crack length. The value of Y ranges between 11 and 16 for the CT specimen [2]. A value of 12 was considered for Y in this work. The test is repeated several times with varying the resting period tr to investigate the effect of resting time on recovering the material properties of the specimen. 

The load-displacement curves are displayed in Fig. 18 for various resting times. The loads reach a maximum during the first loading step and then return to zero upon unloading. The load-displacement curves show a nonlinear increase and decrease in the reaction forces during the loading and unloading, respectively. After that the material is healed during the resting period. Then, the material is reloaded and the effect of the resting time on the recovery of the mechanical properties such as the stiffness and strength is investigated. Fig. 18 demonstrates an increase in the stiffness upon reloading attributed to healing during the resting period. The figure also displays that the recovery in both the stiffness and the strength is enhanced as the resting period increases. As the displacement increases during reloading the reaction forces start to decrease due to further damage as well as degradation of the healed bonds. 

In Fig. 19, the initial stress intensity factor KIi is calculated from Eq. (23) based on the maximum load of each resting period and plotted against the resting time. In addition to that, the CZDHM predictions are compared to the experimental data provided for self-healing of PMMA at 380 K [2]. It is important to highlight that in order to promote healing, the crack surfaces within the sample should be brought to a temperature above the glass transition temperature. The glass transition temperature of the PMMA samples used in the experiments by Jud and Kausch [2] was in the range of 375–577 K. Therefore, Jud and Kausch carried out self-healing experiments at 380 K. 

The experimental values were extrapolated as a straight line after a time of 12,000 s in order to estimate the time required for complete healing. First the model was calibrated at the time of complete healing. The time for complete healing is defined as the resting time required for KIi of the healed sample to reach KIi of the original sample. This time was found to be 22,200 s when heating the sample at 380 K while resting. The CZDHM was calibrated at this point to match the experimental data. Next, model predictions for other resting periods were carried out and KIi values were plotted against the resting periods as shown in Fig. 19. The material parameters are listed in Table 2. 

Parametric studies were carried out to better estimate the trend of the experimental results reported in Jud and Kausch [2]. We found that the healing model parameters m2 and m3 did not change the results significantly for the compact tension example. Whereas, the healing parameters m1 and U<sup>h</sup> had the most significant effect on the healing response for this example. The effect of healing parameters m1 and U<sup>h</sup> on the healing response of CT specimen was investigated and reported in our previous study [21]. Additional parametric studies were carried out to calibrate the model at the time of complete healing and find the value of U<sup>h</sup> that corresponds to that time. 

Note that the trend of the CZDHM predictions are in a good agreement with the experimental data m between 1000 and 6000 s. However, after 6000 s, the discrepancy between the experiment and model predictions increases but remains in an acceptable range. After sufficiently long resting period, i.e. 22,200 s, the specimen completely heals and the experimental date coincides with the model predictions. This is because the model was calibrated to completely heal for a resting period of tr = 22,220 s. At complete healing KIi and Pmax reach the original values as evident in Figs. 18 and 19, respectively. Any further increase beyond this resting time will not lead to further healing. However, the experimental data reported by 

A.A. Alsheghri, R.K. Abu Al-Rub / Engineering Fracture Mechanics 163 (2016) 1–22 

18 



<!-- Start of picture text -->
3<br>Resting Time = 15 min<br>- Resting Time = 25 min<br>-Resting Time = 35 min<br>--Resting Time = 50 min<br>Resting Time = 100 min<br>2 -Resting Time = 150 min<br>Resting Time = 250 min<br>-Resting Time = 300 min<br>-Resting Time = 370 min<br>Load (N) Resting Time = 400 min<br>2 4 5<br>Displacement (mm)<br><!-- End of picture text -->

Fig. 18. Load-displacement curves of CZDHM predictions. 

|||**1.2**|**~~Original KIi~~**|||
|---|---|---|---|---|---|
|||**0.0**<br>**0.3**<br>**0.6**<br>**0.9**<br><br>**Stress Intensity Factor KIi (MPa.**<br>**mm)**|**CZDHM predictions with no instantaneous recovery in h**<br>**~~Experimental (Jud and Kausch, 1979)~~**|||
|ble 2<br>ut values for|Figs. 18 and 19.||**0**<br>**3000**<br>**6000**<br>**9000**<br>**12000**<br>**15000**<br>**18000**<br>**21000**<br>**24000**<br>**Time (sec)**<br>Fig. 19. CZDHM predictions versus experimental data of [2].|||
|Parameter|U<sup>d </sup>(/min)|K (MPa)|dth (lm)<br>n<br>q<br>U<sup>h </sup>(/min)<br>m1<br>m2<br>m3|E (MPa)|m<br>hi|
|Value|0.06|1.5|10<br>2<br>0.5<br>0.0075<br>0.5<br>0.5<br>1|5000|0.3<br>0|



Table 2 

Input values for Figs. 18 and 19. 

Jud and Kausch showed monotonically increasing values for KIi with increasing the contact time [2]. The authors attributed that to the formation of new physical cross-links that led to increasing the strength of the interface. 

Next we investigate the effect of instantaneous healing, i.e. wetting, on the CZDHM predictions for healing of the CT specimen. Fig. 20 shows that introducing instantaneous healing of 1%, i.e. hi = 0.01, enhances the model predictions in the region between 3000 and 6000 s. However, by imposing instantaneous healing of 10% or 30% the CZDHM predictions deviate from the experimental trend particularly at shorter resting periods. 

Next we demonstrate the crack propagation and healing by investigating the contours of the effective damage variable D. The strain rate was kept the same, 0.5 mm/min, and the considered resting time is 370 min. All other input parameters of Figs. 21 and 22 are provided in Table 2, but with U<sup>h</sup> = 0.0073/min and hi = 10%. Fig. 21(a)–(c) shows the evolution of the effective damage variable and the crack propagation during the loading step whereas Fig. 21(d) demonstrates that the crack continues to propagate during the unloading step. Fig. 21(e)–(h) illustrates the healing process upon subjecting the specimen to a resting period. These subfigures show crack closure as well as a reduction in the effective damage variable D as time progresses. The reduction in D comes as a result of the evolution of the healing variable h according to the equation D ¼ Dð1 hÞ. 

A.A. Alsheghri, R.K. Abu Al-Rub / Engineering Fracture Mechanics 163 (2016) 1–22 

19 



<!-- Start of picture text -->
1.2<br>Original KIi<br>0.9<br>0.6<br>CZDHM with hi = 0<br>CZDHM with hi = 0.01<br>0.3<br>CZDHM with hi = 0.1<br>CZDHM with hi = 0.3<br>Experimental (Jud and Kausch, 1979)<br>0.0<br>0 3000 6000 9000 12000 15000 18000 21000 24000<br>Time (sec)<br>mm)<br>Stress Intensity Factor KIi (MPa.<br><!-- End of picture text -->

Fig. 20. Effect of instantaneous healing (wetting) on CZDHM predictions for healing of CT specimen [2]. 



<!-- Start of picture text -->
(a) Loading: t = 0 (b) Loading: 1 min (c) Loading: t = 3 min<br>SDV11<br>(d) Unloading: t = 4 min (e) Resting: 0 min (f) Resting: t = 30 min<br>SDV11<br>(g) Resting: 60 min (h) Resting: t = 300 min<br><!-- End of picture text -->

Fig. 21. Contours of effective damage variable. Subfigures (a)–(d) show crack propagation during loading/unloading; subfigures (e)–(h) demonstrate crack closure and healing during resting time. 

Next, the stress contours are demonstrated during loading, unloading and resting time. Mises stresses are considered as shown in Fig. 22. Fig. 22(a)–(g) shows the contours of von Mises stresses during the loading/unloading steps. It is observed from figure (b) that the highest value for the stresses is obtained at the crack tip. As the crack propagates, the stresses are 

A.A. Alsheghri, R.K. Abu Al-Rub / Engineering Fracture Mechanics 163 (2016) 1–22 

20 



<!-- Start of picture text -->
(a) Loading: t = 0 min (b) Loading: 0 .2min (c) Loading: t = 0.5 min<br>H<br>(d) Loading: t = 1 min (e) Loading: 2 min (f) Loading: t = 3 min<br>(g) Unloading: t = 4 min (h) Resting: 0 min (i) Resting: t = 100 min<br><!-- End of picture text -->

Fig. 22. Contours of von Mises stresses. Subfigures (a)–(g) show stress contours and crack propagation during loading/unloading; subfigures (h)–(i) demonstrate the stress contours during resting. 

reduced and the maximum value of the stress is obtained towards the end of the cohesive zone. Fig. 22(h)–(i) demonstrates the von Mises stress contours during the resting period. 

#### 6. Conclusions 

A phenomenological cohesive zone damage-healing model (CZDHM) for self-healing materials is presented. Parametric studies were conducted to illustrate the effect of the various model parameters on healing. In addition, the effects of temperature, resting time, history of healing and damage, crack-closure, wetting and level of damage on the healing behavior of the material are demonstrated through numerical examples. The results suggest that increasing the temperature, resting time, and applied pressure contribute to healing which agrees well with reported analytical and experimental work in the literature. The capability of the proposed CZDHM to simulate realistic examples such as the compact tension test was presented as well. 

It is worth noting that several constraints were imposed on the damage and healing variables during the numerical implementation of the CZDHM to obtain the expected response. Hence, to relieve some of these constraints, it might be more efficient to represent both the healing and damage processes using a single internal state variable that has its own evolution equation and can increase upon damage and decrease upon healing. 

The proposed CZDHM was used to provide predictions for PMMA to show the capability of the model to capture healing in polymeric self-healing materials. However, the core purpose and motivation of the proposed CZDHM is to simulate healing in advanced cross-linking materials such as the DA materials and dynamic urea bond based self-healing materials. The model validation and calibration for such materials will be accomplished given available experimental work on advanced selfhealing materials which will be the subject of future work. 

A.A. Alsheghri, R.K. Abu Al-Rub / Engineering Fracture Mechanics 163 (2016) 1–22 

21 

#### Acknowledgement 

The authors acknowledge the financial support provided by Masdar Institute of Science and Technology – United Arab Emirates. 

#### Appendix A. Experimental procedure 

The experimental procedure involved producing the desired sample using a 3D printer (object 260 Connex). DurusWhite RGD430 is a polypropylene-like material with a glass transition temperature of 35–37 �C, an elastic modulus of 1000– 2000 MPa and a tensile strength of 20–30 MPa. Then cracks were created using razor blade in the polymer DurusWhite RGD430 in the direction perpendicular to the printing lines. After that, the sample was clamped and placed in an oven to allow the material to rest and the cracks to heal. The sample was placed for 12 h at 70 �C which is about 30 �C above the glass transition temperature of DurusWhite RGD430. This temperature should be able to excite the cross-linking of molecular chains which aids in healing the cracks. The role of pressure is to bring the crack surfaces close enough to allow them to communicate and wet each other. After that, cross-linking occurs between the crack surfaces which physically heals the cracks. After the heating period, the clamp was removed and the sample was left to cool down at room temperature for about 4 h. Finally, the sample was investigated again under SEM to examine whether or not the cracks are healed. Because the prescribed material is a polymer, charging effect did not allow for clear imaging of the sample inside the SEM. Therefore, coating was applied on the sample’s surface to reduce the charging effect. A gold-palladium layer of 10 nm in thickness was deposited on the surface of the polymers as shown in Fig. 1. Additionally, silver paint was applied on the sides. Note that the purpose of the aforementioned experiment is not to validate the proposed model but rather visually explain and sense selfhealing of polymers. 

#### References 

- [1] Wu DY, Meure S, Solomon D. Self-healing polymeric materials: a review of recent developments. Prog Polym Sci 2008;33:479–522. 

- [2] Jud K, Kausch HH. Load transfer through chain molecules after interpenetration at interfaces. Polym Bull 1979;1:697–707. 

- [3] Wool RP, O’Connor KM. A theory of crack healing in polymers. J Appl Phys 1981;52:5953–63. 

- [4] Bhasin A, Bommavaram R, Greenfield M, Little D. Use of molecular dynamics to investigate self-healing mechanisms in asphalt binders. J Mater Civ Eng 2010;23:485–92. 

- [5] Abu Al-Rub RK, Darabi MK. A thermodynamic framework for constitutive modeling of time- and rate-dependent materials. Part I: theory. Int J Plast 2012;34:61–92. 

- [6] Chen X, Dam MA, Ono K, Mal A, Shen H, Nutt SR, et al. A thermally re-mendable cross-linked polymeric material. Science 2002;295:1698–702. 

- [7] Chen X, Wudl F, Mal AK, Shen H, Nutt SR. New thermally remendable highly cross-linked polymeric materials. Macromolecules 2003;36:1802–7. 

- [8] Plaisted TA, Nemat-Nasser S. Quantitative evaluation of fracture, healing and re-healing of a reversibly cross-linked polymer. Acta Mater 2007;55:5684–96. 

- [9] Weizman H, Nielsen C, Weizman OS, Nemat-Nasser S. Synthesis of a self-healing polymer based on reversible Diels-Alder reaction: an advanced undergraduate laboratory at the interface of organic chemistry and materials science. J Chem Educ 2011;88:1137–40. 

- [10] Ghezzo F, Starr T, Perram T, Darlington T, Starr A, Smith D. Development of self-healing composite materials: fabrication and micro-structural analyses. In: 17th International conference on composite materials, ICCM-17, Edinburgh, UK. 

- [11] Sosa ED, Darlington TK, Hanos BA, Rourke MJE. Multifunctional thermally remendable nanocomposites. J Compos 2014;1–12. 

- [12] Burton DS, Gao X, Brinson LC. Finite element simulation of a self-healing shape memory alloy composite. Mech Mater 2006;38:525–37. 

- [13] Jones AS, Dutta H. Fatigue life modeling of self-healing polymer systems. Mech Mater 2010;42:481–90. 

- [14] Darabi MK, Abu Al-Rub RK, Little DN. A continuum damage mechanics framework for modeling micro-damage healing. Int J Solids Struct 2012;49:492–513. 

- [15] Abu Al-Rub RK, Darabi MK, Little DN, Masad EA. A micro-damage healing model that improves prediction of fatigue life in asphalt mixes. Int J Eng Sci 2010;48:966–90. 

- [16] Voyiadjis GZ, Shojafi A, Li G, Kattan P. Continuum damage-healing mechanics with introduction to new healing variables. Int J Damage Mech 2011:1–24. 

- [17] Xu W, Sun X, Koeppel BJ, Zbib HM. A continuum thermo-inelastic model for damage and healing in self-healing glass materials. Int J Plast 2014. 

- [18] Mergheim J, Steinmann P. Phenomenological modelling of self-healing polymers based on integrated healing agents. Comput Mech 2013;52:681–92. 

- [19] Barbero EJ, Greco F, Lonetti P. Continuum damage-healing mechanics with application to self-healing composites. Int J Damage Mech 2005;14:51–81. 

- [20] Hager MD, Greil P, Leyens C, van der Zwaag S, Schubert US. Self-healing materials. Adv Mater 2010;22:5424–30. 

- [21] Alsheghri AA, Abu Al-Rub RK. Thermodynamics-based cohesive zone healing model for self-healing materials. Mech Res Commun 2015;70:102–13. 

- [22] Abu Al-Rub RK, Alsheghri AA. Cohesive zone damage-healing model for self-healing materials. Appl Mech Mater 2015;784:111–8. 

- [23] Barenblatt GI. The formation of equilibrium cracks during brittle fracture. General ideas and hypotheses. Axially-symmetric cracks. J Appl Math Mech 1959;23:622–36. 

- [24] Dugdale DS. Yielding of steel sheets containing slits. J Mech Phys Solids 1960;8:100–4. 

- [25] Hillerborg A, Modéer M, Petersson PE. Analysis of crack formation and crack growth in concrete by means of fracture mechanics and finite elements. Cem Concr Res 1976;6:773–81. 

- [26] Needleman A. A continuum model for void nucleation by inclusion debonding. J Appl Mech 1987;54:525–31. 

- [27] Tvergaard V. Material failure by void growth to coalescence. Adv Appl Mech 1990;27:83–151. 

- [28] Xu XP, Needleman A. Numerical simulations of fast crack growth in brittle solids. J Mech Phys Solids 1994;42:1397–434. 

- [29] Ortiz M, Pandolfi A. Finite-deformation irreversible cohesive elements for three-dimensional crack-propagation analysis. Int J Numer Meth Eng 1999;44:1267–82. 

- [30] Elices M, Guinea GV, Gómez J, Planas J. The cohesive zone model: advantages, limitations and challenges. Eng Fract Mech 2002;69:137–63. 

- [31] Chaboche JL. Damage mechanics. Compr Struct Integrity 2003;2:213–84. 

- [32] Hui CY, Ruina A, Long R, Jagota A. Cohesive zone models and fracture. J Adhes 2011;87:1–52. 

- [33] de Borst R, Remmers JJ, Needleman A. Mesh-independent discrete numerical representations of cohesive-zone models. Eng Fract Mech 2006;73:160–77. 

A.A. Alsheghri, R.K. Abu Al-Rub / Engineering Fracture Mechanics 163 (2016) 1–22 

22 

- [34] Abu Al-Rub RK, Palazotto AN. Micromechanical theoretical and computational modeling of energy dissipation due to nonlinear vibration of hard ceramic coatings with microstructural recursive faults. Int J Solids Struct 2010;47:2131–42. 

- [35] Park K, Paulino GH. Cohesive zone models: a critical review of traction–separation relationships across fracture surfaces. Appl Mech Rev 2013;64:1–20. 

- [36] Schapery Ra. On the mechanics of crack closing and bonding in linear viscoelastic media. Int J Fract 1989;39:163–89. 

- [37] Needleman A. Some issues in cohesive surface modeling. Procedia IUTAM 2014;10:221–46. 

- [38] Nielsen C, Weizman H, Nemat-Nasser S. Thermally reversible cross-links in a healable polymer: estimating the quantity, rate of formation, and effect on viscosity. Polymer 2014;55:632–41. 

- [39] Nielsen C, Nemat-Nasser S. Crack healing in cross-ply composites observed by dynamic mechanical analysis. J Mech Phys Solids 2015;76:193–207. 

- [40] Gunel EM, Basaran C. Stress whitening quantification of thermoformed mineral filled acrylics. J Eng Mater Technol 2010;132:031002. 

- [41] Murphy EB, Wudl F. The world of smart healable materials. Prog Polym Sci 2010;35:223–51. 

- [42] Oehlenschlaeger KK, Mueller JO, Brandt J, Hilf S, Lederer A, Wilhelm M, et al. Adaptable Hetero Diels-Alder networks for fast self-healing under mild conditions. Adv Mater 2014;26:3561–6. 

- [43] Abaqus, version 6.12. Dassault systems; 2012. 

- [44] Jud K, Kausch HH, Williams JG. Fracture mechanics studies of crack healing and welding of polymers. J Mater Sci 1981;16:204–10. 

- [45] Slepetz J, Carlson L. Fracture of composite compact tension specimens. Fract Mech Compos ASTM STP 1975;593:143–62. 

- [46] McClennan SA. Crack growth and damage modeling of fibre reinforced polymer composites. University of British Columbia; 2004. 

- [47] Li S, Thouless M, Waas A, Schroeder J, Zavattieri P. Use of a cohesive-zone model to analyze the fracture of a fiber-reinforced polymer–matrix composite. Compos Sci Technol 2005;65:537–49. 

- [48] Jiang H. Cohesive zone model for carbon nanotube adhesive simulation and fracture/fatigue crack growth. The University of Akron; 2010. 

- [49] Ural A, Krishnan VR, Papoulia KD. A cohesive zone model for fatigue crack growth allowing for crack retardation. Int J Solids Struct 2009;46:2453–62. 

- [50] Song SH, Paulino GH, Buttlar WG. A bilinear cohesive zone model tailored for fracture of asphalt concrete considering viscoelastic bulk material. Eng Fract Mech 2006;73:2829–48. 

