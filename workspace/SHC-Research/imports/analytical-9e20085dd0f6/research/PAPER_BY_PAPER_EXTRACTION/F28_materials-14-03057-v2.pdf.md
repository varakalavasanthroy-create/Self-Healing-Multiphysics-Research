**_materials_** 





_Article_ 

# **Factors of Stress Concentration around Spherical Cavity Embedded in Cylinder Subjected to Internal Pressure** 

**Mechri Abdelghani**<sup>**1,2**</sup> **, Ghomari Tewfik**<sup>**1,3**</sup> **, Maciej Witek**<sup>**4,**</sup> *** and Djouadi Djahida**<sup>**1,2**</sup> 

- 1 Mechanical Engineering Faculty, University of Sciences and Technology, Mohamed Boudiaf (USTOMB), BP 1505, El M’naouer, Oran 31000, Algeria; abdelghani.mechri@univ-usto.dz (M.A.); tewfikghomari@yahoo.com (G.T.); djahida.djouadi@univ-usto.dz (D.D.) 

- 2 Composite Structures and Innovative Materials Laboratory (LSCMI), University of Sciences and Technology, Mohamed Boudiaf (USTOMB), BP 1505, El M’naouer, Oran 31000, Algeria 

- 3 Aeronautics and Propulsive Systems Laboratory (LASP), University of Sciences and Technology, Mohamed Boudiaf (USTOMB), BP 1505, El M’naouer, Oran 31000, Algeria 

- 4 Gas Engineering Group, Warsaw University of Technology, 20 Nowowiejska St., 00-653 Warsaw, Poland ***** Correspondence: maciej.witek@pw.edu.pl 

### ��������� **�������** 

**Citation:** Abdelghani, M.; Tewfik, G.; Witek, M.; Djahida, D. Factors of Stress Concentration around Spherical Cavity Embedded in Cylinder Subjected to Internal Pressure. _Materials_ **2021** , _14_ , 3057. https://doi.org/10.3390/ma14113057 

**Abstract:** In this paper, an accurate distribution of stress as well as corresponding factors of stress concentration determination around a spherical cavity, which is considered as embedded in a cylinder exposed to the internal pressure only, is presented. This approach was applied at three main meridians of the porosity by combining the Eshelby’s equivalent inclusion method with Mura and Chang’s methodology employing the jump condition across the interface of the cavity and matrix, respectively. The distribution of stresses around the spherical flaw and their concentration factors were formulated in the form of newly formulated analytical relations involving the geometric ratio of the cylinder, such as external radius and thickness, the angle around the cavity, depth of the porosity, as well as the material Poisson ratio. Subsequently, a comparison of the analytical results and the numerical simulation results is applied to validate obtained results. The results show that the stress concentration factors (SCFs) are not constant for an incorporated flaw and vary with both the porosity depth and the Poisson ratio, regardless of whether the cylinder geometric ratio is thin or thick. 

**Keywords:** pressurized cylinder; spherical cavity; liner-elastic stress analysis; stress concentration factors; analytical solution; numerical simulation results 

Academic Editors: Andrey Belyakov and Anna Bodyakova 

Received: 25 April 2021 Accepted: 26 May 2021 Published: 3 June 2021 

**Publisher’s Note:** MDPI stays neutral with regard to jurisdictional claims in published maps and institutional affiliations. 



**Copyright:** © 2021 by the authors. Licensee MDPI, Basel, Switzerland. This article is an open access article distributed under the terms and conditions of the Creative Commons Attribution (CC BY) license (https:// creativecommons.org/licenses/by/ 4.0/). 

## **1. Introduction** 

Pressurized structures, such as pipelines and piping systems, are a reliable and inexpensive way to transport energy products in the oil and gas industry [1,2]. Commonly, the cylindrical shells are manufactured according to different specifications depending on the service conditions in which they are supposed to be used. Low alloy steel is the most frequently applied material, owing to the mechanical properties which satisfy the growing demand for high-strength pipes in the oil and gas industry [3–5]. Although the usage of pipelines is highly favored, they are sensitive due to several factors that often weaken their ability to withstand the internal pressure. Thus, the load carrying capacity often leads to the rupture of pipelines and systems of tubes, which results in serious environmental, social, and economic consequences for the countries. It is inevitable that the welded joints of metal structures contain imperfections during the construction phase. Therefore, welded cylinders tend to contain typical defects such as cracks, cavities, solid inclusions, and others, see Singh [6]. Therefore, to ensure safer operation of the cylindrical structures, the study of flaws has become an important factor for an adequate assessment of the latter. Unfortunately, volumetric defects, such as cavities and solid inclusions, are generally either rejected or accepted as a result of non-destructive testing based on the acceptability criteria of relevant codes, for example, British Standard BS 7910:2015 [7] 

_Materials_ **2021** , _14_ , 3057. https://doi.org/10.3390/ma14113057 

https://www.mdpi.com/journal/materials 

_Materials_ **2021** , _14_ , 3057 

2 of 16 

and American Petroleum Institute standard 579, see Anderson and Osage [8]. As a result, these codes require appropriate evaluation methods for assessing volumetric defects. Commonly, the defects embedded in the materials are called inclusions and are classified by Mura, R. & Ting, T.C.T [9] as homogeneous inclusions, inhomogeneous inclusions, and inhomogeneities. Thus, a homogeneous inclusion demonstrates the same mechanical characteristics as the matrix; however, it is characterized by an eigenstrain referring to thermal expansion or the material transformation phase. On the other hand, inhomogeneous inclusions present different mechanical properties and eigenstrain than the matrix. Inhomogeneity zone demonstrates also various mechanical properties compared to the matrix, however, is characterized by an eigenstrain. 

Since the 1930s, many theoretical studies have been conducted to elucidate the effect of the presence of one or more inclusions in an infinite isotropic-elastic medium subjected to an external stress field. Among the important works published earlier, the works by Eshelby, J.D. [10,11] are cited in the present paper. Eshelby, J.D. developed a method called the Equivalent Inclusion Method (EIM) in which inhomogeneity is reduced to a homogeneous inclusion leading to the resolution of the stress field inside and outside an ellipsoidal inclusion embedded in an infinite isotropic-elastic medium. Since its development, EIM has been used to determine the stress field in innumerable studies on inclusions of different shapes and properties. More details related to EIM are discussed by Christensen [12], Mura and Ting [9], Murakami [13], Nemat-Nasser and al. [14], Qu &Cherkaoui [15], and Li & Gao [16]. However, the assessment of defect micromechanics of a single inclusion has been extended to the interaction of two or more inclusions in an infinite medium, see Moschovidis& Mura [17], Fond, C and al. [18], Sabina, F.J and al. [19], Benedikt, and Lewis and Rangaswamy [20]. 



<!-- Start of picture text -->
As indicated in Figure 1, the above studies have shown that the interaction between<br>two adjacent inclusions of various radii becomes negligible if the inter-inclusions distance<br>d  exceeds the largest inclusion radius at least fivefold.<br>2ρ<br>不<br>Δ<br>d<br>ri rc Te<br><!-- End of picture text -->

**Figure 1.** Distance between two spherical inclusions of different radii embedded in an isotropicelastic material. 

Studies of inhomogeneous materials for a certain number of technological applications are focused on the behavior of inclusions when they are close to a half-space. The effect of a half-space on an inclusion is also clarified in numerous studies, among others, Ru [21], Sun and Peng [22], He and Li [23], Seo and Mura [24], and Mi and Kouris [25]. In these studies, the disturbance of the stress field around an inclusion is negligible at a distance determined by porosity depth ∆ exceeding the radius of the inclusion fivefold ∆ _≥_ 5 _ρ_ . Thus, an inclusion can be considered as isolated in a semi-infinite matrix if its location 

_Materials_ **2021** , _14_ , 3057 

3 of 16 

relative to the nearest inclusion or a half-plane is greater than 5 _ρ_ (Figure 1). The objective of the present study is to determine stress concentration factors (SCFs) around a spherical cavity embedded in a cylinder subjected to the internal pressure. Therefore, such a porosity is subjected to a triaxial stress field associated with the applied internal pressure. In order to resolve the stress discontinuity around the flaw/matrix interface, EIM method is used with the Mura and Cheng jump condition [26] using a linear-elastic constitutive law for an isotropic homogeneous material, assuming that the porosity is an inhomogeneity with negligible mechanical characteristics. In order to satisfy the matrix infinity condition, the location of the flaw is assumed to be at least 5 _ρ_ from the nearest internal or external surface of the cylinder. These hypotheses lead to the determination of the stress distribution and the stress concentration factors _Kt_ around the three main meridians of the spherical cavity. Subsequently, a finite element analysis (FEA) using ANSYS is carried out to validate the proposed approach. The contribution of the present paper is a useful analytical solution to evaluate an embedded welding defect such as cavity or porosity. This is the first time that Eshelby’s theory has been used to describe the stress field around inclusions and porosities in welded joints in a cylinder under internal pressure and it can be treated as novelty of the current paper. 

## **2. Theoretical Background** 

## _2.1. Eshelby’s Homogenization Principle_ 

Eshelby’s problem, as shown in Figure 2, is a case in which an elastic inclusion **_Ω_** _i_ with an elastic stiffness tensor **_C_**<sup>_i_</sup> _ijkl_<sup>is embedded inside an infinite and elastic matrix</sup><sup>**_Ω_**</sup><sup>_m_</sup> having a different elastic stiffness tensor **_C_** _ijkl_<sup>_m_.Then, the overall solid body (inclusion and</sup> matrix) is subjected to a uniform deformation **_ϵ_** _ij_<sup>0relatedtotheappliedstressfield</sup><sup>**_σ_**</sup> _ij_<sup>0.</sup> To resolve this issue, Eshelby introduced the concept of equivalent inclusion by replacing the heterogeneous inclusion with another homogeneous inclusion of the same form with the addition of an equivalent eigenstrain **_ϵ_** _ij_<sup>_∗_to achieve the same stress field and deformation</sup> as in the case of the heterogeneous inclusion (Figure 2). The added eigenstrain **_ϵ_** _ij_<sup>_∗_can be</sup> expressed as follows: 



In the case illustrated in Figure 2, the difference in the elastic stiffness tensor between the matrix and the inclusion disrupts the total stress and strain fields by the amounts of **_σ_** _ij_<sup>_d_(</sup><sup>_X_) and</sup><sup>**_ϵ_**</sup> _ij_<sup>_d_(</sup><sup>_X_).Taking into consideration the above statement, the distribution of the</sup> total stress and strain in solid **_V_** is described by the following equations: 





The stress **_σ_** _ij_ ( _X_ ) can be correlated with the stiffness tensor of the matrix **_C_** _ijkl_<sup>_m_and the</sup> inclusion **_C_**<sup>_i_</sup> _ijkl_<sup>using the following relations:</sup> 



In Equation (4), the stiffness moduli **_C_** _ijkl_<sup>_m_and</sup><sup>**_C_**</sup><sup>_i_</sup> _ijkl_<sup>are given by the following expression:</sup> 



_Materials_ **2021** , _14_ , 3057 

4 of 16 

where the first and the second Lame’s coefficients, _λ_ and _µ_ , are connected to the isotropicelastic modulus _E_ and Poisson’s ratio _ν_ , respectively, using the expressions 







<!-- Start of picture text -->
Ωm Cijkl(ekl + ∈kl � €kl) 7 Ωm<br>interface Ω<br>Ω Equivalent inclusion<br>Ω<br>oij( x)<br>σij(x)<br>Cijki(∈k1+ ∈ki)<br>Citjki(ekl + eki)<br>σijnj<br><!-- End of picture text -->

**Figure 2.** Eshelby’s equivalent inclusion method. 

By applying the Eshelby’s equivalent inclusion principle, it is possible to express the total stress field as 



The Eshelby’s tensor, **_S_** _ijkl_ ,which was defined in original studies by Eshelby, J.D. [10,11] and, in more detail, in Mura [9], connects deformation **_ϵ_** _ij_<sup>_d_in the inclusionwith the eigen-</sup> strain **_ϵ_** _ij_<sup>_∗_through</sup><sup>**_ϵ_**</sup> _ij_<sup>_d_(</sup><sup>_X_)=</sup><sup>**_S_**</sup><sup>_ijkl_</sup><sup>**_ϵ_**</sup> _kl_<sup>_∗_,</sup><sup>_∀X∈_</sup><sup>**_Ω_**</sup><sup>_i_;thus,theexpressionofthetotalstress</sup> field is 



Comparison of Equations (4) and (9) leads to the following fundamental relationship incorporating inhomogeneity into the matrix: 



From Formula (10), the eigenstrain field **_ϵ_** _ij_<sup>_∗_in</sup><sup>**_Ω_**</sup><sup>_i_can be solved if the stress field</sup><sup>**_σ_**</sup> _ij_<sup>0</sup> and deformation **_ϵ_** _ij_<sup>0are given.</sup> 

## _2.2. Jump Condition across Interface Ω_ 

It is worth noting that the stress field presents a discontinuity across the boundary of the inclusion. Having the eigenstrain **_ϵ_** _ij_<sup>_∗_known,Mura and Cheng [26] solved stress</sup> discontinuity across the interface **_Ω_** , by deducing the stress jump ∆ **_σ_** _ij_ ( _X_ ) through the interface **_Ω_** , with the following expression: 



where 



_Materials_ **2021** , _14_ , 3057 

5 of 16 

In Equation (12), **_n_** _k_ and **_n_** _p_ are the projections of the unit vector **_n_** on **_x_** _k_ and **_x_** _p_ axes, as indicated in Figure 3. **_δ_** _ij_ is Kronecker’s delta operator, _µm_ and _νm_ the shear modulus and Poisson’s ratio of the matrix **_Ω_** _m_ , respectively. 



<!-- Start of picture text -->
← σ33<br>x3<br>个<br>n3 n<br>M n2<br>Ωm → x2<br>↑~8x1<br><!-- End of picture text -->

**Figure 3.** Vector position of point M in plane **_x_** 1 = 0 ( **_n_** 1 = 0). 

For an eigenstrain field, **_ϵ_** _ij_<sup>_∗_, given in an embedded inclusion in an infinite isotropic</sup> medium, and subjected to a field stress **_σ_** _ij_<sup>0, Equation (11) can be used to solve the stress</sup> field **_σ_** _ij_ ( _X_ ) = **_σ_** _ij_<sup>_out_,</sup><sup>_∀X ∈_</sup><sup>**_Ω_**around the inclusion:</sup> 



## _2.3. Inhomogeneity in the Form of Spherical Cavity_ 

If inhomogeneity **_Ω_** _i_ is regarded as a spherical porosity of radius _ρ_ , its characteristics _νi_ , _µi_ , and _λi_ can be neglected and, according to Formula (5), the stiffness tensor of the cavity is **_C_**<sup>_i_</sup> _ijkl_<sup>= 0.Thus,</sup><sup>**_σ_**</sup> _ij_<sup>_in_= 0 and then Equations (10) and (11) can be reduced to</sup> 





where the fourth-ranked unit tensor **_I_** _klmn_ = ( **_δ_** _km_ **_δ_** _ln_ + **_δ_** _kn_ **_δ_** _lm_ )/3. 

## **3. Spherical Cavity Embedded in a Cylinder Wall** 

The long tube shown in Figure 4 is considered to be isotropic-elastic, and its inner and outer radii are _ri_ and _re_ , respectively. A cavity with radius _ρ_ can be considered as incorporated if its location _rc_ from the cylinder axis satisfies the following condition: 



When the cylindrical shell is subjected to the internal pressure P, the average components of the nominal stress in the circumferential, axial and radial directions, acting on the surfaces of the elementary volume containing the cavity (Figure 4b), can be expressed using the below Lame equations, see Timoshenko and Goodier [27]: 





_Materials_ **2021** , _14_ , 3057 

6 of 16 



**Figure 4.** Spherical cavity embedded in the weld of an isotropic-elastic long cylinder: ( **a** ) elementary solid volume surrounding the porosity and ( **b** ) components of the average stress acting on the faces of the elementary volume of the solid body. 

The corresponding average components of deformation in the circumferential, axial and radial directions are obtained by substitution of Equations (17)–(19) into the formula of the strain tensor **_ϵ_** _ij_<sup>0= (1 +</sup><sup>_νm_/</sup><sup>_Em_)</sup><sup>**_σ_**</sup> _ij_<sup>0</sup><sup>_−_(</sup><sup>_νm_/</sup><sup>_Em_)</sup><sup>**_σ_**</sup> _kk_<sup>0</sup><sup>**_δ_**</sup><sup>_ij_, as follows:</sup> 







By applying to Formula (14) the tensor’s summation rule, the explicit expressions of eigenstrain components **_ϵ_** _ij_<sup>_∗_are obtained in the inclusion and the equators</sup><sup>_x_1= 0,</sup><sup>_x_2= 0</sup> and _x_ 3 = 0: 







_Materials_ **2021** , _14_ , 3057 

7 of 16 

where the dimensionless constants _C_ 0 _−C_ 5 in Equations from (23) to (25) are defined by 



where the components of the Eshelby’s tensor **_S_** _ijkl_ for the spherical inclusion (as shown in Appendix A.1) are derived from the following expression: 



In order to express the eigenstrain in the spherical cavity in terms of the applied pressure _P_ , the mechanical characteristics and dimensions of the cylinder, Equations (20)–(22) are replaced in Equations (23)–(25) to provide 



As indicated in Appendix A.2, the successive substitution of the eigenstrain expression **_ϵ_** _ij_<sup>_∗_given by Equations (27)–(29) in Formula (15) leads to the determination of the stress</sup> components around the cavity in the equators _x_ 1 = 0, _x_ 2 = 0 and _x_ 3 = 0. The solution is provided in terms of _P_ , angle _θ_ , _νm_ and dimensions of the cylinder, as follows: 

- stress components in equator _x_ 1 = 0: 



stress components in equator _x_ 2 = 0: 



_Materials_ **2021** , _14_ , 3057 

8 of 16 

- stress components in equator _x_ 3 = 0: 



## **4. Factors of Stress Concentration around a Cavity within the Tube Wall** 

In order to deduce an explicit form for _Kt_ factors, position _rc_ can be decomposed into two parts _rc_ = _re −_ ∆, where ∆ is the depth of the porosity within the cylinder wall. Thus, if the geometric ratio is considered as _κ_ = _re_ / _t_ , _re_ / _rc_ ratio can be expressed as follows: 



By substituting Formula (39) into Equations (30)–(38), the stress components _σ_ 11, _σ_ 22, and _σ_ 33 within three meridians can be fully described in terms of _νm_ , the angle _θ_ , the dimensionless depth of the cavity (∆/ _t_ ), and the geometric ratio _κ_ of the cylinder. Therefore, 

- stress components in equator _x_ 1 = 0: 



stress components in equator _x_ 2 = 0: 

stress components in equator _x_ 3 = 0: 



_Materials_ **2021** , _14_ , 3057 

9 of 16 



## **5. Numerical Validation of the Presented Methodology** 

In order to validate the determination of stress components around the three main equators of a spherical cavity identified by Equations (40)–(48), linear-elastic stress analyses were performed using the ANSYS code. The proposed solutions are, thus, validated by means of a comparison with the results obtained by FEA. Figure 5 illustrates the geometry of the solid body used in the numerical analysis, in which the symmetry with respect to x, y, and z planes allowed reducing the numerical model to an eighth model. A fine and mapped mesh (using solid-186 elements) is applied around the porosity, and a relatively coarse mesh for the remaining parts of the cylinder mesh is used as a transition to connect both zones. The following boundary conditions are applied to the eighth model: the movements are constrained in the _x_ = 0, _y_ = 0, and _z_ = 0 planes. However, the model may only expand in the radial direction. The pressure of 14 MPa is applied to the entire inner surface of the numerical model. The material of the pipeline is carbon steel, whose elastic modulus _Em_ = 225 GPa and Poisson module _νm_ = 0.26. The radii of the tube are _re_ = 155 mm and _ri_ = 150 mm. The focus of this validation was specifically set on the determination of stresses around the main equators of a spherical cavity of radius _ρ_ = 0.5 mm. The location of the flaw is selected as a dimensionless depth ∆/t = 0.75 which is related to the highest multi-axial stress condition. 



<!-- Start of picture text -->
Ux1=0<br>(a)<br>Ux2=0<br>(b) 口<br>Ux3=071<br><!-- End of picture text -->

**Figure 5.** A typical mesh in the pipe containing a spherical cavity: ( **a** ) depth of the flaw on the thickness of the cylinder and ( **b** ) magnification of the area occupied by the spherical porosity. 

In order to achieve the results that are reliable when using the finite element method, a stress convergence study is carried out. The presented model is required to produce accurate stresses only at defect region; the role of all elements away from the defect region is only to represent the geometry and transmit the applied load. Therefore, local refinement at the defect region is studied and the stresses of interest do not affect the stresses elsewhere. Figure 6 shows the results of the mesh convergence study. Note that the stress asymptotes about a mesh density of around 6500 elements. In the present paper, a mesh density of 8000 elements is used, therefore it would be an appropriate element density to demonstrate the proposed numerical model. 

_Materials_ **2021** , _14_ , 3057 

10 of 16 



<!-- Start of picture text -->
440<br>420<br>400<br>380<br>360<br>[MPa] 340<br>320<br>Stress 300<br>280<br>260<br>240<br>220<br>200<br>0 1000 2000 3000 4000 5000 6000 7000 8000 9000<br>Elements number<br><!-- End of picture text -->

**Figure 6.** Convergence curve of principal stress _σ_ 11 at angle _θ_ = _π_ /2. 

Figure 7a–c compares the evolution of stress components _σ_ 11, _σ_ 22, and _σ_ 33, respectively, obtained with FEM, in equators _x_ 1 = 0, _x_ 2 = 0, and _x_ 3 = 0 with those obtained with Equations (40)–(48). The obtained results correspond to the internal pressure load of 14 MPa. Figure 8a–c shows the stress distribution and locations of the maximum values obtained. As it is shown below, the components of circumferential and axial stresses reached their maximum values at angles θ = π/2 and _−_ π/2, while the axial stress component reaches its maximum value at angles θ = 0 and π. However, a comparison of the analytical estimates and the numerical values indicates a satisfactory agreement with a maximum difference of +1.182%. Therefore, this comparison validates the determination of the stresses around the cavity incorporated in the cylinder. 



<!-- Start of picture text -->
600<br>FEA<br>(a)<br>O σ'Eq. (40)<br>500 □ σnEq. (41)<br>△ σ'Eq. (42)<br>400<br>300<br>200<br>Stre s  [MPa]<br>100<br>0<br>-100 T<br>1 2 3 4 5 6 7<br>θ [rad]<br><!-- End of picture text -->

**Figure 6.** _Cont_ . 

_Materials_ **2021** , _14_ , 3057 

11 of 16 



<!-- Start of picture text -->
500<br>(b) FEA<br>σnEq. (43)<br>400 σπEq. (44)<br>△ Eq. (45)<br>300<br>200<br>100<br>Stre s  [MPa]<br>0<br>-100<br>-200<br>0 1 2 3 4 5 6 7<br>θ [rad]<br>400<br>FEA<br>(c)<br>350 σ11 Eq. (46)<br>300 σ Eq.(47)<br>△ σ Eq. (48)<br>250<br>200<br>150<br>100<br>50<br>Stre s  [MPa]<br>0<br>-50<br>-100<br>-150<br>1 2 3 4 5 6 7<br>θ [rad]<br><!-- End of picture text -->

**Figure 7.** Variations of stress components around the spherical cavity: ( **a** ) equator _x_ 1 = 0, ( **b** ) equator _x_ 2 = 0, and ( **c** ) equator _x_ 3 = 0. Porosity radius _ρ_ = 0.5 mm, dimensionless geometric ratio of the cylinder _κ_ = 15.5, and dimensionless depth ∆/ _t_ = 0.75. 

As indicated above, π/2 and _−_ π/2 are angles at which circumferential and radial stress are concentrated and reach the maximum values. However, Equations (40) and (44) can be reduced to provide expressions of K _t_ 1 and K _t_ 2, respectively, in the following form: 





_Materials_ **2021** , _14_ , 3057 

12 of 16 



<!-- Start of picture text -->
277 7 = P0<br>aax = 357.056 MPa<br>ai1a = 432.822 MPa<br>αa = 219.088 MPa<br>aiax = 0.527 MPa<br>σax = 220.711 MPa<br>max = -135.98 MPa<br><!-- End of picture text -->

**Figure 8.** Repartition of the components of stress around the spherical cavity and the stress values at _θ_ = 0, _π_ /2, and _−π_ /2, ( **a** ) component of hoop stress _σ_ 11, ( **b** ) component of axial stress _σ_ 22, and ( **c** ) component of radial stress _σ_ 33. 

Similarly, the axial compressive stress reaches its maximum value at angles 0 and π. Thus, K _t3_ stress concentration factor can be derived from Formula (48) to obtain 



Tables 1 and 2 compare the results obtained from Equations (49)–(51) with the results of FEA for three materials with Poisson ratios _ν_ m = 0.25, 0.3, and 0.35. Two geometric ratios for _κ_ have been taken into account: _κ_ = 15.5 for a thin-walled cylinder and _κ_ = 3.1 for a 

_Materials_ **2021** , _14_ , 3057 

13 of 16 

thick tube. For each geometric ratio _κ_ , three various dimensionless porosity depths were examined ∆/t = 5 _ρ_ /t, ∆/t = 0.5, and ∆/t = 1 _−_ 5 _ρ_ /t. 

**Table 1.** Comparison of analytical and finite element analysis (FEA) results of stress concentration factors (SCFs) near the cavity of radius of 0.5 mm and κ = 15.5. 

|||**Pro**<br>**(Equ**|**posed Appro**<br>**ations (49)–**|**ach**<br>**(51))**||**FEA Results**||
|---|---|---|---|---|---|---|---|
|**SCF**|**∆/****_t_**|||||||
||||**_νm_**|||**_νm_**||
|||**0.35**|**0.3**|**0.25**|**0.35**|**0.3**|**0.25**|
||5_ρ_/_t_|2.190|2.124|2.063|2.181|2.116|2.056|
|_Kt_1|0.50|2.201|2.134|2.073|2.189|2.124|2.064|
||1_−_5_ρ_/_t_|2.212|2.144|2.082|2.217|2.149|2.087|
||5_ρ_/_t_|2.533|2.345|2.174|2.520|2.333|2.162|
|_Kt_2|0.50|2.568|2.374|2.196|2.550|2.358|2.182|
||1_−_5_ρ_/_t_|2.604|2.404|2.220|2.601|2.398|2.213|
||5_ρ_/_t_|43.913|39.855|36.149|43.155|39.165|35.516|
|_Kt_3|0.50|22.881|20.835|18.967|22.030|20.094|18.310|
||1_−_5_ρ_/_t_|15.872|14.496|13.241|15.661|14.307|13.066|



**Table 2.** Comparison of analytical and FEA results of SCFs near the porosity of radius of 0.5 mm and κ = 3.1. 

|||**Pre**<br>**(Equ**|**sented Solut**<br>**ations (49)–**|**ion**<br>**(51))**||**FEA Results**||
|---|---|---|---|---|---|---|---|
|**SCF**|**∆/****_t_**|||||||
||||**_νm_**|||**_νm_**||
|||**0.35**|**0.3**|**0.25**|**0.35**|**0.3**|**0.25**|
||5_ρ_/_t_|2.190|2.124|2.063|2.189|2.125|2.066|
|_Kt_1|0.50|2.297|2.220|2.151|2.304|2.228|2.158|
||1_−_5_ρ_/_t_|2.416|2.329|2.249|2.444|2.355|2.227|
||5_ρ_/_t_|2.533|2.345|2.174|2.492|2.305|2.134|
|_Kt_2|0.50|2.912|2.663|2.427|2.909|2.651|2.414|
||1_−_5_ρ_/_t_|3.579|3.201|2.857|3.615|3.232|2.834|
||5_ρ_/_t_|43.913|39.855|36.149|43.519|39.463|35.921|
|_Kt_3|0.50|6.076|5.638|5.238|5.980|5.549|5.154|
||1_−_5_ρ_/_t_|4.115|3.865|3.636|4.095|3.845|3.617|



The results reported in Tables 1 and 2 are for a spherical cavity of radius _ρ_ = 0.5 mm and the internal pressure of 10 MPa. The results show that the SCFs are not constant for an incorporated flaw and vary with both the porosity depth and the Poisson ratio, regardless of whether the cylinder geometric ratio is thin or thick. The variation of the SCF in the circumferential direction _Kt_ 1 remains slightly greater than 2, while in the axial direction, the _Kt_ 2 increases slightly with the depth and Poisson ratio _νm_ ; however, it is less than _Kt_ 3. With SCF in the radial direction _Kt_ 3 decreases rapidly with an increasing depth, and it can reach high levels from 43,913 to 36,149 when _νm_ is within a range from 0.35 to 0.25. A comparison of the numerical and analytical estimate showed that SCFs fluctuate around an average value ME = 100.4% with a coefficient of variation COV = 0.424%. The comparison showed that a better agreement is provided by Equations (49)–(51) for a spherical cavity subjected to the multiaxial stress field generated by the internal pressure. In addition, this methodology is reliable regardless of the porosity depth, cylinder size, and the material grade. 

## **6. Conclusions** 

Although construction codes may accept a single flaw or a cluster of pores in pressure vessels and pipe welds, these volumetric defects need to meet certain acceptability criteria 

_Materials_ **2021** , _14_ , 3057 

14 of 16 

first of all. These acceptance levels are commonly made only to help engineers make the decision to accept or reject quality of welds, solely based on two parameters: a cavity diameter and a thickness of the tube wall. However, these criteria are not supposed to assess the stress concentration generated by a porosity embedded into the weld of a cylinder. If a flaw in the weld more significant than the quality levels of non-destructive control, rejection is not necessarily automatic and the detailed assessment can be applied. In the present paper, a method allowing determination of exact stress and the corresponding SCFs with the usage of the main equators of the spherical cavity has been applied. The proposed approach allows evaluating the SCFs in terms of three variables: the cylinder geometric ratio, the cavity depth, and the Poisson ratio. Thus, this solution has been validated on two types of a tubes with different geometric ratios, several Poisson ratios and various flaw depths. The developed analytical methodology has provided the results that are in good agreement with the numerical ones. 

**Author Contributions:** M.A.: Conceptualization, Methodology, Software, Validation, Formal analysis, Writing—Original Draft, Writing—Review & Editing, Visualization; G.T.: Methodology, Software, Validation, Formal analysis, Resources, Supervision; M.W.: Writing—Review & Editing, Visualization, Supervision, Project management; D.D.: Software, Validation, Writing—Original Draft. All authors have read and agreed to the published version of the manuscript. 

**Funding:** This research was funded by the Warsaw University of Technology within the IDUB-Open Science Program. 

**Institutional Review Board Statement:** Not applicable. 

**Informed Consent Statement:** Not applicable. 

**Data Availability Statement:** All data generated or analyzed during this study are included in this published article. 

**Conflicts of Interest:** The authors declare no conflict of interest. 

## **Nomenclature** 

**_ϵ_** _ij_<sup>_∗_(</sup><sup>_X_)</sup> Eigenstrain **_Ω_** _m,_ **_Ω_** _i_ Domain occupied by the matrix and the inclusion, respectively **_C_** _ijkl_<sup>_m,_</sup><sup>**_C_**</sup><sup>_i_</sup> _ijkl_ Elastic stiffness of the matrix and the inclusion **_σ_** _ij_<sup>0</sup><sup>_,_</sup><sup>**_ϵ_**</sup> _ij_<sup>0</sup> Applied stress and the corresponding deformation **_σ_** _ij_<sup>_d_(</sup><sup>_X_)</sup><sup>_,_</sup><sup>**_ϵ_**</sup> _ij_<sup>_d_(</sup><sup>_X_)</sup> Total stress and the corresponding deformation **_σ_** _ij_ ( _X_ ) _,_ **_ϵ_** _ij_ ( _X_ ) Perturbation stress and the corresponding deformation **_S_** _klmn_ Fourth rank Elshby’s tensor ∆ **_σ_** _ij_ Stress jump across the interface _n_ Unit vector normal to the interface **_<u>σ</u>_**<sup>~~0~~</sup> _ij_<sup>_,_</sup> **_<u>ϵ</u>_**<sup>~~0~~</sup> _ij_ Average applied stress and corresponding deformation _σr_ Reference stress _P_ Applied internal pressure _ri,re_ Internal and external radius of the tube _rC_ Cavity position with respect to the cylinder axis _ρ_ Porosity radius _νm,Em,µm_ Poisson ratio, Young and shear modulus of the cylinder _νi,Ei,µi_ Poisson ratio, Young and shear modulus of the inclusion _Kt_ Stress concentration factor _κ_ Geometric ratio of the cylinder ∆ Cavity depth _d_ Distance between two inclusions _t_ Cylinder wall thickness 

_Materials_ **2021** , _14_ , 3057 

15 of 16 

## **Appendix A** 

_Appendix A.1. Expressions of the Coefficients C_ 0 _to C_ 5 

Using the Eshelby’s solution, the eigenstrain **_ϵ_**<sup>_∗_</sup> can be determined in terms of the components of the Eshelby’s tensor for a spherical cavity. However, the dimensionless constants _C_ 0 to _C_ 5, which appear in Equations (23)–(25), are found by solving and rearranging Formula (15) into the following form: 



where the components of the Eshelby’s tensor are given as follows: 



## _Appendix A.2. Components of Normal Constraint σ_ 11 _across a Spherical Porosity_ 

The stresses around the cavity are given in the main equators _x_ 11, _x_ 22, and _x_ 33 by Equation (15). Thus, the expression of the circumferential stress component in the equator _x_ 11 can be deducted with 

_σ_ 11 = **_C_** 1111<sup>_m_</sup> � _−_ ( **_C_** 11 _m mn_<sup>**_ϵ_**</sup> _mn_<sup>_∗M_</sup> 11<sup>_n_</sup> 1<sup>_n_</sup> 1<sup>+</sup><sup>**_C_**</sup> 22<sup>_m_</sup> _mn_<sup>**_ϵ_**</sup> _mn_<sup>_∗M_</sup> 12<sup>_n_</sup> 2<sup>_n_</sup> 1<sup>+</sup><sup>**_C_**</sup> 33<sup>_m_</sup> _mn_<sup>**_ϵ_**</sup> _mn_<sup>_∗M_</sup> 13<sup>_n_</sup> 3<sup>_n_</sup> 1<sup>) +</sup><sup>**_ϵ_**</sup> 11<sup>_∗_</sup> �+ **_C_** 1122<sup>_m_[</sup><sup>_−_(</sup><sup>**_C_**</sup> 11<sup>_m_</sup> _mn_<sup>**_ϵ_**</sup> _mn_<sup>_∗M_</sup> 21<sup>_n_</sup> 1<sup>_n_</sup> 2<sup>+</sup><sup>**_C_**</sup> 22<sup>_m_</sup> _mn_<sup>**_ϵ_**</sup> _mn_<sup>_∗M_</sup> 22<sup>_n_</sup> 2<sup>_n_</sup> 2<sup>+</sup><sup>**_C_**</sup> 33<sup>_m_</sup> _mn_<sup>**_ϵ_**</sup> _mn_<sup>_∗M_</sup> 23<sup>_n_</sup> 3<sup>_n_</sup> 2<sup>) +</sup><sup>**_ϵ_**</sup> 22<sup>_∗_]+</sup> **_C_** 1133<sup>_m_[</sup><sup>_−_(</sup><sup>**_C_**</sup> 11<sup>_m_</sup> _mn_<sup>**_ϵ_**</sup> _mn_<sup>_∗M_</sup> 31<sup>_n_</sup> 1<sup>_n_</sup> 3<sup>+</sup><sup>**_C_**</sup> 22<sup>_m_</sup> _mn_<sup>**_ϵ_**</sup> _mn_<sup>_∗M_</sup> 32<sup>_n_</sup> 2<sup>_n_</sup> 3<sup>+</sup><sup>**_C_**</sup> 33<sup>_m_</sup> _mn_<sup>**_ϵ_**</sup> _mn_<sup>_∗M_</sup> 33<sup>_n_</sup> 3<sup>_n_</sup> 3<sup>) +</sup><sup>**_ϵ_**</sup> 33<sup>_∗_]</sup> 

where _n_ 1 = 0, _n_ 2 = _cosθ_ , _n_ 3 = _sinθ_ , and the stiffness tensors **C** _ijkl_<sup>_m_areprovidedbythe</sup> Formula (5). Therefore, the previous equation has the following form: 



where the coefficients _M_ 22, _M_ 23, _M_ 32 and _M_ 33 can be obtained from Equation (12): 



## **References** 

1. Witek, M.; Uilhoorn, F. Influence of gas transmission network failure on security of supply. _J. Nat. Gas Sci. Eng._ **2021** , _90_ . [CrossRef] 

2. Yu, W.; Song, S.; Li, Y.; Min, Y.; Huang, W.; Wen, K.; Gong, J. Gas supply reliability assessment of natural gas transmission pipeline systems. _Energy_ **2018** , _126_ , 853–870. [CrossRef] 

3. Witek, M. Possibilities of using X80, X100, X120 high strength steels for onshore gas transmission pipelines. _J. Nat. Gas Sci. Eng._ **2015** , _27_ , 374–384. [CrossRef] 

4. Witek, M. Structural Integrity of Steel Pipeline with Clusters of Corrosion Defects. _Materials_ **2021** , _14_ , 852. [CrossRef] [PubMed] 5. Liu, X.; Xia, M.; Bolati, D.; Liu, J.; Zheng, Q.; Zhang, H. An ANN-based failure pressure prediction method for buried high-strength pipes with stray current corrosion defect. _Energy Sci. Eng._ **2019** , _8_ , 248–259. [CrossRef] 

6. Singh, R. Weld defects and inspection. In _Applied Welding Engineering: Processes, Codes, and Standards_ ; Elsevier Inc.: Amsterdam, The Netherlands, 2016; pp. 229–243. [CrossRef] 

7. _BS 7910 Guide to Methods for Assessing the Acceptability of Flaws in Metallic Structures_ ; BSI Standards Publication: London, UK, 2015. [CrossRef] 

_Materials_ **2021** , _14_ , 3057 

16 of 16 

8. Anderson, T.L.; Osage, D.A. API 579: A comprehensive fitness-for-service guide. _Int. J. Press. Vessel. Pip._ **2000** , _77_ , 953–963. [CrossRef] 

9. Mura, R.; Ting, T.C.T. Micromechanics of Defects in Solids (2nd rev. ed.). _J. Appl. Mech._ **1989** . [CrossRef] 

10. Eshelby, J.D. The determination of the elastic field of an ellipsoidal inclusion, and related problems. _Proc. R. Soc. A Math. Phys. Eng. Sci._ **1957** , _241_ , 376–396. [CrossRef] 

11. Eshelby, J.D. The elastic field outside an ellipsoidal inclusion. _Proc. R. Soc. A Math. Phys. Eng. Sci._ **1959** , _252_ , 561–569. [CrossRef] 

12. Christensen, R.M. _Mechanics of Composite Materials_ , 1st ed.; Wiley-Interscience: New York, NY, USA, 1980. [CrossRef] 

13. Murakami, Y. _Metal Fatigue—Effects of Small Defects and Nonmetallic Inclusions_ , 1st ed.; Elsevier Ltd.: Oxford, UK, 2002; p. 561. ISBN 0-08-044064. 

14. Nemat-Nasser, S.; Lori, M.; Datta, S.K. Micromechanics: Overall properties of heterogeneous materials. _J. Appl. Mech._ **1996** . [CrossRef] 

15. Qu, J.; Cherkaoui, M. Inclusions and inhomogeneities. In _Fundamentals of Micromechanics of Solids_ ; Wiley: Hoboken, NJ, USA, 2007; pp. 71–98. [CrossRef] 

16. Li, S.; Gao, X.L. Micromechanical homogenization theory. In _Introduction to Micromechanics and Nanomechanics_ ; World Scientific Publishing Co. Pte Ltd.: Singapore, 2013; pp. 77–141. [CrossRef] 

17. Moschovidis, Z.A.; Mura, T. Two-ellipsoidal inhomogeneities by the equivalent inclusion method. _J. Appl. Mech. Trans. ASME_ **1975** , _42_ , 847–852. [CrossRef] 

18. Fond, C.; Riccardi, A.; Schirrer, R.; Montheillet, F. Mechanical interaction between spherical inhomogeneities: An assessment of a method based on the equivalent inclusion. _Eur. J. Mech. A/Solids_ **2001** , _20_ , 59–75. [CrossRef] 

19. Sabina, F.J.; Bravo-Castillero, J.; Guinovart-Díaz, R.; Rodríguez-Ramos, R.; Valdiviezo-Mijangos, O.C. Overall behavior of two-dimensional periodic composites. _Int. J. Solids Struct._ **2001** . [CrossRef] 

20. Benedikt, B.; Lewis, M.; Rangaswamy, P. On elastic interactions between spherical inclusions by the equivalent inclusion method. _Comput. Mater. Sci._ **2006** , _37_ , 380–392. [CrossRef] 

21. Ru, C.Q. Eshelby inclusion of arbitrary shape in an anisotropic plane or half-plane. _Acta Mech._ **2003** , _160_ , 219–234. [CrossRef] 

22. Sun, Y.F.; Peng, Y.Z. Analytic solutions for the problems of an inclusion of arbitrary shape embedded in a half-plane. _Appl. Math. Comput._ **2003** , _140_ , 105–113. [CrossRef] 

23. He, L.H.; Li, Z.R. Impact of surface stress on stress concentration. _Int. J. Solids Struct._ **2006** , _43_ , 6208–6219. [CrossRef] 

24. Seo, K.; Mura, T. Elastic field in a half space due to ellipsoidal inclusions with uniform dilatational eigenstrains. _J. Appl. Mech._ **1979** , _46_ , 568–572. [CrossRef] 

25. Mi, C.; Kouris, D. Stress concentration around a nanovoid near the surface of an elastic half-space. _Int. J. Solids Struct._ **2013** , _50_ , 2737–2748. [CrossRef] 

26. Mura, T.; Cheng, P.C. The elastic field outside an ellipsoidal inclusion. _J. Appl. Mech._ **1977** , _44_ , 591–594. [CrossRef] 

27. Timoshenko, S.; Goodier, J.N. _Theory of Elasticity_ , 2nd ed.; McGraw-Hill: New York, NY, USA, 1951. 

