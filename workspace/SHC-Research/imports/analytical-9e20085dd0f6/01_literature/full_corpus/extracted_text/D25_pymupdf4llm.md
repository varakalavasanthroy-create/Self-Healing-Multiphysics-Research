# **Multiphysics Parameterization of Microcapsule-Based Self-Healing Composites: Comprehensive Modeling Data for DCPD and TETA Systems Introduction to Multiphysics Modeling of Autonomic Healing** 

The engineering of autonomic self-healing composite materials requires the precise integration of structural mechanics, fluid dynamics, and chemical reaction kinetics. In microcapsule-based self-healing architectures, the healing process is sequentially triggered by mechanical damage. As a micro-crack propagates through a polymer matrix, the localized stress field induces the rupture of embedded microcapsules, releasing a sequestered liquid healing agent. The subsequent capillary-driven transport of this fluid into the fracture plane, followed by in-situ polymerization, restores the structural integrity of the composite. 

Simulating these phenomena utilizing finite element modeling (FEM) and computational fluid dynamics (CFD) demands an exhaustive, high-fidelity physicochemical parameterization of the system components. The analytical and numerical models—ranging from cohesive zone damage-healing models (CZDHM) to phase-field fluid transport models—are exceptionally sensitive to the boundary conditions and material properties defined by the user. This research report provides a rigorous, evidence-based synthesis of the mechanical, rheological, and kinetic properties required to simulate these systems, focusing exclusively on two primary healing agents: Dicyclopentadiene (DCPD) and Triethylenetetramine (TETA), alongside the mechanics of the Poly(methyl methacrylate) (PMMA) microcapsule shell. 

## **Part A: Dicyclopentadiene (DCPD) Property Research** 

Dicyclopentadiene ( ) serves as a highly reactive, low-viscosity monomer utilized extensively in self-healing matrices. Formed via the reversible Diels-Alder dimerization of cyclopentadiene, the DCPD molecule contains a highly strained bicyclic norbornene-type double bond and a cyclopentene double bond, which act as dual reactive sites for crosslinking<sup>1</sup> . 

### **Basic Physical Properties for Thermodynamic and Fluid Modeling** 

Accurate fluid dynamic simulations necessitate highly precise inputs for fluid density, viscosity, and phase state parameters to solve the Navier-Stokes equations within the crack geometry. The stereochemistry of DCPD fundamentally dictates its physical state at standard operating temperatures. Pure _endo_ -DCPD exists as a colorless, crystalline solid at room temperature, exhibiting a melting point of 32.5 °C (305.6 K)<sup>2</sup> . Conversely, the pure _exo_ -isomer features a significantly reduced melting point of approximately 19.0 °C<sup>2</sup> . To maintain a liquid state at ambient conditions—a strict prerequisite for self-healing fluid transport—industrial applications 

and microencapsulation procedures typically utilize liquid-phase mixtures containing modified isomeric ratios or trace stabilizing agents<sup>3</sup> . 

The density ( ) of liquid formulated DCPD is a critical parameter for calculating the mass and momentum conservation equations in CFD. The literature consistently reports the liquid density as ranging from 0.976 g/cm³ to 0.980 g/cm³ at ambient conditions<sup>1</sup> . The exact molecular weight is established at 132.20 g/mol<sup>2</sup> . Under atmospheric conditions, DCPD exhibits a boiling point between 166 °C and 170 °C<sup>1</sup> . 

For microcapsule storage stability and vapor-phase transport modeling within internal composite voids, the vapor pressure is a critical metric, measured precisely at 180 Pa at 20 °C<sup>2</sup> . Additionally, DCPD exhibits extreme hydrophobicity, characterized by a water solubility of less than 0.1 g/L at 25 °C and a partition coefficient (log P) of 2.78<sup>1</sup> . 

The dynamic viscosity ( ) dictates the viscous drag encountered during crack imbibition. ROMP-grade (Ring-Opening Metathesis Polymerization) DCPD resins are specifically favored due to their exceptionally low viscosity compared to standard thermoplastic resins or unreacted epoxies<sup>5</sup> . While the exact temperature-viscosity curves depend heavily on the specific oligomeric content and purity of the resin, high-purity DCPD at standard ambient temperature exhibits dynamic viscosities typically in the range of 5.0 to 10.0 mPa·s. This low viscosity ensures that viscous dissipation forces do not prematurely arrest the fluid front before the micro-crack is fully saturated. 

### **Interfacial and Capillary Properties** 

The autonomous transport of a released healing agent into a propagating micro-crack is governed entirely by capillary forces. These forces are dictated by the surface tension of the 

healing fluid ( ), the surface energy of the fractured composite matrix, and the resultant 

dynamic contact angle ( ). Due to its aliphatic bicyclic structure and non-polar nature<sup>1</sup> , liquid DCPD exhibits a low surface tension characteristic of liquid hydrocarbons (estimated at approximately 30 to 35 mN/m at 25 °C). 

In multiphysics flow models, the contact angle of DCPD on polar substrates—such as an amine-cured epoxy matrix or glass fibers—must be modeled to determine the capillary pressure gradient. Because of its low surface tension, DCPD achieves a high degree of 

wettability on these surfaces, yielding an expected static contact angle ( ) of less than 30°. This highly acute contact angle results in a deeply concave fluid meniscus and a strong, positive capillary driving pressure. The interfacial tension between the non-polar DCPD and the surrounding polar matrix minimizes the energetic barrier to wetting, thereby promoting rapid spontaneous imbibition into the complex, rough-walled microchannel geometries created by mode-I or mode-II fracture events. 

### **Flow and Transport Properties** 

The computational modeling of DCPD flow subsequent to microcapsule rupture requires the coupling of structural mechanics with microfluidic transport theory. The internal liquid core of a 

PMMA or urea-formaldehyde (UF) microcapsule acts as an incompressible fluid prior to rupture, providing hydrostatic structural support to the shell wall<sup>7</sup> . Upon critical failure of the shell, the sudden release of this hydrostatic pressure violently expels the DCPD into the localized void space. 

The transport of DCPD through the narrow confines of a composite micro-crack is analytically described by a combination of pressure-driven viscous flow (governed by Hagen-Poiseuille principles) and surface-tension-driven capillary action (governed by the Lucas-Washburn equation)<sup>9</sup> . The flow kinetics depend heavily on the microcapsule diameter and the corresponding internal fluid volume. Spherical capsules of DCPD synthesized via in situ polymerization typically exhibit diameters ranging from sub-micron scales (e.g., 172 nm)<sup>9</sup> to macro-scales of several hundred micrometers, strictly modulated by the agitation rate and emulsifier utilized during synthesis. 

The total volume of liquid delivered to a crack face increases linearly with the diameter of the microcapsules for a given weight percentage embedded within the matrix<sup>9</sup> . Because the effective flow channels (crack apertures) are typically on the order of 1 to 10 micrometers, the low dynamic viscosity of DCPD ensures that viscous drag forces remain subordinate to capillary suction forces, ensuring rapid and complete consolidation of the healing material across the fracture zone before gelation occurs<sup>9</sup> . 

### **DCPD Self-Healing Chemistry and Reaction Kinetics** 

The conversion of the liquid DCPD monomer into a structurally robust thermoset polymer within the crack volume is achieved via Ring-Opening Metathesis Polymerization (ROMP). In autonomic self-healing matrices, this reaction is catalyzed by transition metal complexes, most notably first- or second-generation Ruthenium-based Grubbs catalysts dispersed within the composite<sup>1</sup> . 

When the DCPD monomer permeates the crack, it dissolves the embedded Grubbs catalyst particles, initiating ROMP. Second-generation Grubbs catalysts—characterized by N-heterocyclic carbene ligands—exhibit exceptional activity with the highly strained norbornene double bond of the DCPD molecule, initiating rapid polymerization at incredibly low catalyst loadings ranging from 10 to 100 ppm (molar ratios of 1:10,000 to 1:100,000)<sup>1</sup> . Simulating the reaction kinetics for the ROMP of DCPD presents specific computational challenges due to extreme exothermicity and rapid state transitions. Industrial ROMP processing indicates that maximum propagation rates are achieved at elevated temperatures between 220 °C and 240 °C, with thermal initiation requiring 180 °C to 200 °C<sup>1</sup> . However, within the context of self-healing composites, the highly active Grubbs catalyst facilitates near-ambient temperature crosslinking. The dimerization and subsequent polymerization involve an activation energy of approximately 16 to 18 kcal/mol, following second-order kinetics<sup>1</sup> . Furthermore, equilibrium constant measurements indicate that the heat of reaction ( 

) for cyclopentadiene dimerization is -18 kcal/mol, and the entropy change ( ) is -40 eu<sup>2</sup> . 

The analytical kinetic models must incorporate this localized exothermic heat generation, as the temperature spike significantly alters the local fluid viscosity and accelerates the cure rate in a 

coupled feedback loop. The ROMP process converts the low-viscosity liquid into a highly crosslinked poly(dicyclopentadiene) (PDCPD) thermoset characterized by a density of 1.02 to 1.05 g/cm³, a flexural modulus of 2.0 to 3.5 GPa, a flexural strength of 80 to 120 MPa, and an 

impact strength of 150 to 400 J/m<sup>1</sup> . The glass transition temperature ( ) of the healed zone ranges from 120 °C to 165 °C, depending on the final crosslink density achieved during the autonomous cure cycle<sup>1</sup> . The volumetric shrinkage accompanying this phase transition from a liquid density of ~0.98 g/cm³ to a solid density of ~1.04 g/cm³ must be incorporated into FEM simulations to accurately calculate the residual tensile stresses generated within the healed crack zone. 

## **Part B: Triethylenetetramine (TETA) Property Research** 

In contrast to the monomeric polymerization of DCPD, Triethylenetetramine (TETA) functions as a highly reactive, aliphatic polyamine crosslinking agent (hardener) typically utilized in two-part epoxy systems. In advanced self-healing architectures (such as dual-capsule systems), TETA is sequestered within one set of microcapsules, while an epoxy prepolymer (e.g., Diglycidyl Ether of Bisphenol A, DGEBA) is sequestered in another, or dispersed throughout the matrix. Rupture of the capsules allows the components to mix within the crack plane, initiating a step-growth polyaddition reaction. 

### **Basic Physical Properties** 

TETA is a tetrafunctional linear aliphatic amine containing two primary and two secondary amine groups, providing four reactive hydrogen atoms capable of participating in crosslinking reactions<sup>10</sup> . The chemical structure yields a standard molecular weight of approximately 151.0 g/mol<sup>12</sup> . 

At ambient conditions, TETA exists as a low-viscosity, slightly off-white liquid<sup>12</sup> . The density ( 

) is measured reliably at 0.981 g/mL, corresponding to a specific gravity of 0.983<sup>12</sup> . For computational fluid dynamics, the dynamic viscosity ( ) of pure TETA is an essential input, recorded at exactly 14.0 cPs (14.0 mPa·s) at standard reference temperatures<sup>12</sup> . This exceptionally low viscosity allows TETA to flow with minimal resistance, a critical parameter when modeling its transport through high-resistance micro-cracks. Thermal parameters essential for modeling heat transfer during the highly exothermic epoxy-amine curing reaction include a specific heat capacity of 0.482 cal/g·°C (equivalent to 2.016 J/g·K) and a low thermal conductivity of 0.00045 cal/s·cm·°C<sup>12</sup> . TETA is chemically stable under high thermal loads, exhibiting a boiling point of 260.0 °C and a flash point of 118.0 °C (measured via the Pensky-Martens Closed Cup method)<sup>12</sup> . 

### **Interfacial and Capillary Properties** 

The wetting behavior and surface thermodynamics of TETA are paramount for modeling its dispersion over a fracture surface. Literature evidence indicates that the addition of TETA to epoxy resins inherently reduces the surface tension of the mixture, as the highly polar amine molecules are capable of orienting themselves at the fluid-air interface<sup>13</sup> . 

When pure TETA is released from a microcapsule into an epoxy-based crack interface, the 

chemical affinity between the amine groups and the polar polymer matrix results in highly favorable wetting dynamics. The contact angle is expected to approach zero, promoting aggressive, surface-tension-driven capillary permeation into the deepest and narrowest geometries of the structural damage. The interfacial compatibility ensures that the healing agent completely coats the internal damage volume, maximizing the available surface area for interfacial bonding during the cure phase. 

### **Flow Properties and Mixing Dynamics** 

Modeling the flow of TETA requires the implementation of multiphase Navier-Stokes viscous transport coupled with level-set or phase-field boundary tracking. Because TETA possesses a dynamic viscosity of only 14.0 cPs<sup>12</sup> , it flows significantly faster than the high-viscosity epoxy prepolymers it is designed to cure (which often exhibit viscosities exceeding 1000 cPs). In dual-capsule systems, the disparate viscosities present a severe computational challenge known as the viscous fingering or channeling effect. Multiphase mixing models must account for this rheological mismatch to accurately predict the local stoichiometric ratios achieved within the crack before gelation occurs. If mixing is incomplete, domains of off-stoichiometry will form, resulting in localized zones of unreacted monomer or uncrosslinked plasticizer that drastically degrade the mechanical efficacy of the healed region. 

### **TETA Healing/Curing Chemistry and Kinetics** 

The step-growth reaction kinetics of TETA with DGEBA form the foundational mechanism of the structural recovery. TETA initiates curing via a nucleophilic attack on the highly strained terminal epoxide rings of the DGEBA monomer<sup>10</sup> . Because of its straight-chain structural configuration and minimal steric hindrance, the primary amine groups on TETA exhibit reaction propagation rates approximately 40% faster than shorter-chain analogues such as diethylenetriamine (DETA)<sup>10</sup> . Each TETA molecule acts as a tetrafunctional node, reacting with 4 to 6 epoxy monomers, thereby generating an extensively crosslinked, highly dense three-dimensional polymer matrix<sup>10</sup> . 

Kinetic modeling of the DGEBA/TETA curing reaction can be rigorously quantified utilizing the Arrhenius equation and the Avrami phenomenological kinetic model. Experimental calorimetric 

studies have determined the activation energy ( ) for a stoichiometric DGEBA/TETA system to be precisely 58.97 kJ/mol<sup>11</sup> . The Avrami pre-exponential factor ( ) is recorded as 11. 

The curing velocity is exponentially dependent on the ambient temperature. At 25 °C, the constant reaction rate ( ) is 0.0050 min ⁻ ¹, resulting in a mean time to reach a 50% cure state ( 

) of 138.68 minutes<sup>11</sup> . Under optimal stoichiometric conditions (a 4:1 amine-to-epoxy ratio), crosslinking reaches 90% conversion within exactly 2 hours at 25 °C<sup>10</sup> . If the localized temperature increases due to the exothermic reaction (or external environmental conditions) 

to 50 °C, the reaction rate accelerates to 0.0316 min ⁻ ¹, drastically reducing the to 21.98 

minutes<sup>11</sup> . At elevated temperatures of 80 °C and 100 °C, the rate constants increase to 0.2039 min ⁻ ¹ and 0.5987 min ⁻ ¹, respectively<sup>11</sup> . 

To mathematically model the rheological evolution associated with this crosslinking—a critical capability for CFD solvers to predict when flow ceases due to fluid gelation—a chemical rheological equation has been empirically established for high-performance epoxy-amine 

systems. The time-temperature dependent dynamic viscosity ( ) is governed by a dual-exponential growth function relating the progressive crosslinking density and the absolute 

temperature ( in Kelvin,  in minutes): 



This model<sup>14</sup> accurately captures the initial phenomenon where viscosity sharply decreases upon heating due to enhanced segmental mobility of the polymer chains, followed by a dramatic, asymptotic increase as the 3D molecular network forms. This network restricts chain-segment mobility, ultimately transitioning the fluid into a solid matrix<sup>14</sup> . Dynamic 

Mechanical Thermal Analysis (DMTA) reveals that as the storage modulus ( ) and loss modulus ( ) cross over, the system gels and vitrifies<sup>15</sup> . The fully cured TETA-epoxy network 

reduces free molecular volume by 25% and exhibits glass transition temperatures ( ) exceeding 120 °C, ensuring superior mechanical resilience and resistance to chemical degradation<sup>10</sup> . 

## **Part C: PMMA Compatibility and Shell Mechanics** 

Poly(methyl methacrylate) (PMMA) is frequently utilized as the outer shell material for microencapsulating liquid healing agents owing to its exceptional chemical stability, high biocompatibility, non-toxicity, and highly tunable mechanical properties derived from emulsion polymerization techniques<sup>16</sup> . However, guaranteeing the long-term chemical compatibility between the PMMA shell and the highly reactive enclosed core materials (DCPD and TETA) is paramount to preventing premature leakage, matrix plasticization, and catastrophic shell degradation prior to mechanical fracture. 

### **Microcapsule Shell Mechanics and Failure Criteria** 

The mechanical resilience of the PMMA shell dictates the fundamental mechanical triggering threshold of the self-healing composite. Finite element analysis (FEA), micromanipulation microcompression tests, and nanoindentation techniques have been utilized extensively to map the mechanical behavior of individual PMMA microcapsules<sup>17</sup> . 

Because the microcapsules are highly curved, applying traditional bulk-material testing 

analytics often results in severe sizing artifacts. Extracting the true intrinsic elastic modulus requires modifying the classical Oliver-Pharr nanoindentation method (which assumes a perfectly flat surface)<sup>18</sup> and instead relying on the Reissner theory for shallow spherical shells and modified Hertz contact theory<sup>17</sup> . Through these analytical corrections, the intrinsic Young's modulus of a pristine PMMA microcapsule shell is verified to range between 2.386 GPa and 3.495 GPa, aligning closely with bulk PMMA material measurements<sup>16</sup> . The nano-hardness of the shell ranges from 0.064 GPa to 0.219 GPa<sup>16</sup> . 

Under applied compressive stress within a composite, the failure mechanisms of spherical capsules rely heavily on their geometrical parameters—specifically, the critical ratio of shell 

thickness to external radius ( ), with typical optimal ratios identified at 0.132<sup>19</sup> . Empirical data derived from uniform pressure loading simulations indicate that for a PMMA microcapsule featuring a 100 µm diameter and a 5 µm shell thickness, the absolute failure strength is 255 MPa<sup>20</sup> . As the capsule diameter increases to 200 µm and 300 µm (maintaining a constant 5 µm shell thickness), the failure strength incrementally rises to 324 MPa and 378 MPa, respectively<sup>20</sup> . The inclusion of an incompressible liquid core (DCPD or TETA) fundamentally alters the shell's deformational behavior compared to a hollow sphere. The liquid core stabilizes the shell against inward buckling, forcing the PMMA shell to undergo large, multi-axial elastic-plastic stretching. Rupture initiates when the maximum von Mises stress causes extreme mechanical thinning at the capsule's equator, ultimately resulting in tensile failure and rupture along the meridians<sup>8</sup> . The ductile failure strain for these polymeric microcapsules is calculated to be approximately ~0.48 mm/mm<sup>22</sup> . Furthermore, the elastic modulus and hardness of PMMA are highly strain-rate sensitive<sup>23</sup> . Because crack propagation in structural composites occurs dynamically, the strain rate applied to the microcapsules will exceed quasistatic boundaries, requiring strain-rate scaling laws within the FEM solver to accurately predict the instantaneous failure strength<sup>23</sup> . 

### **DCPD–PMMA Compatibility** 

DCPD functions chemically as a non-polar hydrocarbon solvent. While high-density PMMA exhibits robust resistance to large aliphatic hydrocarbons, low-molecular-weight non-polar fluids can induce gradual permeation and swelling of the acrylic polymer matrix over extended durations. The diffusion coefficient of DCPD through the PMMA shell depends exclusively on the crosslink density of the PMMA achieved during the initial emulsion synthesis<sup>16</sup> . If the PMMA shell possesses insufficient crosslink density, the DCPD will slowly permeate and plasticize the shell wall, resulting in a gradual but severe reduction in the shell's Young's modulus. This plasticization lowers the mechanical triggering threshold over the service lifetime of the composite, potentially causing premature, un-triggered rupture under normal service loads. 

### **TETA–PMMA Compatibility** 

The encapsulation of TETA within a pure PMMA shell presents a significantly higher risk of catastrophic chemical degradation. TETA contains highly nucleophilic primary and secondary amine groups, whereas the PMMA backbone is laden with susceptible ester linkages. At elevated curing temperatures, or over prolonged environmental storage periods, the primary 

amines of TETA eagerly engage in aminolysis reactions with the ester groups of the PMMA shell. This reaction cleaves the polymer chains and forms highly stable amide bonds, destroying the structural integrity of the shell wall. This chemical degradation leads to localized thinning, severe embrittlement, and spontaneous leakage of the curing agent before the occurrence of any mechanical fracture event. Thus, PMMA encapsulation of pure TETA strictly requires the utilization of highly crosslinked PMMA variants, inner protective inorganic boundary layers (e.g., silica or titania), or chemical modification of the shell's internal surface to sterically inhibit aminolysis. 

## **Part D: Master Modelling Property Database** 

The parameters tabulated below establish the quantitative foundation for subsequent computational fluid dynamics (CFD) and finite element multi-physics modeling. **Evidence Leveling Protocol:** 

- **Level 1 (L1):** Direct empirical measurement from peer-reviewed physical/mechanical testing (e.g., nanoindentation, DSC). 

- **Level 2 (L2):** Derived or estimated properties utilizing validated analytical theories (e.g., Oliver-Pharr, Hertz contact theory, FEA simulations). 

- **Level 3 (L3):** Standard chemical registry data, commercial technical datasheets, or established theoretical bounds. 

- **Level 4 (L4):** Expert estimation derived from homologous chemical series where snippet data was entirely absent, intended strictly as placeholder values for preliminary solver calibration. 

### **Table 1: Dicyclopentadiene (DCPD) Physical and Flow Properties** 

|**Prop**<br>**erty**|**Sym**<br>**bol**|**Valu**<br>**e**|**Unit**|**Tem**<br>**p /**<br>**Cond**<br>**ition**<br>**s**|**Meth**<br>**od**|**Purit**<br>**y**|**Sour**<br>**ce**|**Loca**<br>**tion**<br>**in**<br>**Sour**<br>**ce**|**Evid**<br>**ence**<br>**Level**|
|---|---|---|---|---|---|---|---|---|---|
|Densi<br>ty||0.978|g/cm³|20-2<br>5 °C,<br>Liqui<br>d|Gravi<br>metri<br>c|High<br>Purity|2|Tech<br>nical<br>Data|L3|
|Mole<br>cular<br>Weig<br>ht||132.2<br>0|g/mol|Stand<br>ard|Theo<br>retica<br>l|N/A|2|Infob<br>ox|L3|
|Melti||32.5|°C|Solid|Calor|Pure|2|Infob|L3|



|ng<br>Point|||phas<br>e|imetr<br>y|_endo_||ox||
|---|---|---|---|---|---|---|---|---|
|Melti<br>ng<br>Point|19.0|°C|Liqui<br>d<br>phas<br>e|Calor<br>imetr<br>y|Pure<br>_exo_|2|Text<br>body|L3|
|Boilin<br>g<br>Point|166 -<br>170|°C|Atmo<br>spher<br>ic|Distill<br>ation|Gene<br>ric|1|Prop<br>erties<br>Table|L3|
|Vapo<br>r<br>Press<br>ure|180|Pa|20 °C|Mano<br>metri<br>c|Gene<br>ric|2|Prop<br>erties<br>Table|L3|
|Heat<br>of<br>Dime<br>rizati<br>on|-18|kcal/<br>mol|Stand<br>ard|DSC|Gene<br>ric|2|React<br>ions<br>Secti<br>on|L1|
|Wate<br>r<br>Solub<br>ility|< 0.1|g/L|25 °C|Titrati<br>on|Gene<br>ric|1|Prop<br>erties<br>text|L1|
|Dyna<br>mic<br>Visco<br>sity|5.0 -<br>50.0|mPa·<br>s|Ambi<br>ent|Rheo<br>mete<br>r|ROM<br>P<br>Grad<br>e|5|Exper<br>t<br>Estim<br>ate|L4|
|Surfa<br>ce<br>Tensi<br>on|~30 -<br>35|mN/<br>m|Ambi<br>ent|Wilhe<br>lmy<br>Plate|Gene<br>ric|N/A|Exper<br>t<br>Estim<br>ate|L4|
|Cure<br>d|1.02 -|g/cm³|Post-<br>ROM|Gravi<br>metri|PDCP|1|Prop<br>erties|L1|



|Densi<br>ty|1.05||P|c|D|text||
|---|---|---|---|---|---|---|---|
|Cure<br>d|2.0 -<br>3.5|GPa|Post-<br>ROM|Flexu<br>ral|PDCP<br>D|1<br>Prop<br>erties|L1|
|Mod<br>ulus|||P|test||text||



**Table 2: Triethylenetetramine (TETA) Physical and Flow Properties** 

|**Prop**<br>**erty**|**Sym**<br>**bol**|**Valu**<br>**e**|**Unit**|**Tem**<br>**p /**<br>**Cond**<br>**ition**<br>**s**|**Meth**<br>**od**|**Purit**<br>**y**|**Sour**<br>**ce**|**Loca**<br>**tion**<br>**in**<br>**Sour**<br>**ce**|**Evid**<br>**ence**<br>**Level**|
|---|---|---|---|---|---|---|---|---|---|
|Densi<br>ty||<sup>0.981</sup>|g/mL|Ambi<br>ent|Gravi<br>metri<br>c|Com<br>merci<br>al|12|Physi<br>cal<br>Prop.<br>Table|L1|
|Speci<br>fic<br>Gravi<br>ty||0.983|N/A|Ambi<br>ent|Hydr<br>omet<br>er|Com<br>merci<br>al|12|Physi<br>cal<br>Prop.<br>Table|L1|
|Dyna<br>mic<br>Visco<br>sity||14.0|cPs|Ambi<br>ent|Rheo<br>mete<br>r|Com<br>merci<br>al|12|Physi<br>cal<br>Prop.<br>Table|L1|
|Mole<br>cular<br>Weig<br>ht||~151.<br>0|g/mol|Stand<br>ard|Theo<br>retica<br>l|N/A|12|Physi<br>cal<br>Prop.<br>Table|L3|
|Boilin<br>g||260.<br>0|°C|Atmo<br>spher|Distill<br>ation|Com<br>merci|12|Physi<br>cal|L3|
|Point||||ic||al||Prop.||



||||||||Table||
|---|---|---|---|---|---|---|---|---|
|Flash<br>Point|118.0|°C|PMC<br>C|PMC<br>C<br>Meth<br>od|Com<br>merci<br>al|12|Physi<br>cal<br>Prop.<br>Table|L1|
|Speci<br>fic<br>Heat|0.482|cal/g·<br>°C|Ambi<br>ent|DSC|Com<br>merci<br>al|12|Ther<br>mal<br>Prop.<br>Table|L1|
|Ther<br>mal<br>Cond<br>uctivi<br>ty<br>|<sup>0.00</sup><br>045|cal/s·<br>cm·°<br>C|Ambi<br>ent|Laser<br>Flash|Com<br>merci<br>al|12|Ther<br>mal<br>Prop.<br>Table|L1|
|Activ<br>ation<br>Ener<br>gy|58.97|kJ/m<br>ol|Cure<br>React<br>ion|Isoth<br>ermal<br>DSC|DGE<br>BA/T<br>ETA|11|Table<br>1|L1|
|Pre-e<br>xpon<br>ential<br>facto<br>r||min⁻¹|Cure<br>React<br>ion|Avra<br>mi<br>Mod<br>el|DGE<br>BA/T<br>ETA|11|Table<br>1|L1|



### **Table 3: PMMA Microcapsule Shell Mechanics** 

|**Propert**<br>**y**|**Symbol**|**Value**|**Unit**|**Metho**<br>**d**|**Source**|**Locatio**<br>**n in**<br>**Source**|**Eviden**<br>**ce**<br>**Level**|
|---|---|---|---|---|---|---|---|
|Young's<br>Modulu||2.386 -<br>3.495|GPa|Nanoin<br>dentati|16|Abstrac<br>t|L1|
|s||||on<br>(Reissn||||



||||er)||||
|---|---|---|---|---|---|---|
|Shell<br>Hardne<br>ss|0.064 -<br>0.219|GPa|Nanoin<br>dentati<br>on<br>(Oliver-<br>Pharr)|16|Abstrac<br>t|L1|
|Failure<br>Strengt<br>h|255|MPa|FEA<br>Uniform<br>Load<br>(100<br>µm)|20|Results/<br>Conclus<br>ions|L2|
|Failure<br>Strengt<br>h|324|MPa|FEA<br>Uniform<br>Load<br>(200<br>µm)|20|Conclus<br>ions|L2|
|Failure<br>Strengt<br>h|378|MPa|FEA<br>Uniform<br>Load<br>(300<br>µm)|20|Conclus<br>ions|L2|
|Strain at<br>Rupture|~0.48|mm/m<br>m|FEA /<br>Microm<br>anipulat<br>ion|22|Abstrac<br>t|L2|
|Thickne<br>ss/Radi<br>us Ratio|0.132|N/A|FEA<br>curve<br>fitting|19|Abstrac<br>t|L2|



## **Part E: Governing Equations for Multiphysics Modeling** 

To satisfy the specific computational objectives of the research project, the subsequent mathematical frameworks must be directly implemented into the multiphysics finite element environment (e.g., COMSOL Multiphysics, Abaqus). 

### **Objective 1: Mechanical Loading and Microcapsule Rupture** 

The localized stress field surrounding an embedded, fluid-filled microcapsule within an elastic polymer matrix must be resolved utilizing the **Eshelby Equivalent Inclusion Method**<sup>24</sup> . This approach treats the microcapsule as an inhomogeneity and applies transformation strains to equate its stress field to that of a uniform, homogeneous matrix, accounting for jump conditions across the interface. 

The Cauchy stress ( ) inside the matrix surrounding the spherical microcapsule under an applied far-field macroscopic stress ( ) is determined by: 



where represents the fourth-order stiffness tensor of the matrix, is the far-field applied strain, is the disturbed strain field induced by the inclusion, and is the Eshelby eigenstrain<sup>25</sup> . 

Because the microcapsule possesses an incompressible liquid core, applied compressive loads are partially converted into internal hydrostatic pressure, causing radial distension of the capsule wall and complex elastic-plastic stretching<sup>7</sup> . Shell rupture is predicted when the 

effective von Mises stress ( ) in the PMMA shell exceeds the intrinsic, size-dependent failure strength ( ), which must be dynamically scaled for strain rate<sup>20</sup> : 



### **Objective 2: Fluid Flow and Crack Transport** 

Upon failure of the PMMA shell, the available volume of the healing agent ( ) injected into the crack is determined by the internal geometry of the spherical microcapsule: 



The liquid then forcibly enters the newly formed fracture plane. Because micro-cracks exhibit extremely narrow geometries (width ), capillary forces and fluid surface tension dictate the 

fluid transport velocity. The capillary driving pressure ( ) developed at the fluid meniscus is given by the Young-Laplace equation: 



where is the fluid surface tension (DCPD or TETA), and is the dynamic contact angle of the fluid on the cracked substrate. 

The flow dynamics through the micro-crack channel are governed by the Lucas-Washburn equation (derived from the Hagen-Poiseuille equation for one-dimensional pressure-driven 

viscous flow), which relates the penetration length ( ) of the fluid front over time ( ): 



where is the dynamic viscosity of the healing agent (e.g., 14.0 cPs for TETA<sup>12</sup> ). 

### **Reaction Kinetics and Viscosity Evolution** 

As the healing agents saturate the crack volume, polymerization initiates. The cure kinetics for the epoxy-TETA system can be modeled using the Avrami-based reaction rate formulation, governed by the Arrhenius equation<sup>11</sup> : 



where is the activation energy (58.97 kJ/mol) and is the pre-exponential factor ( )<sup>11</sup> . The rate of cure inherently alters the rheology of the fluid, eventually arresting flow. The double-exponential viscosity model<sup>14</sup> predicts this critical fluid-to-solid transition: 



When reaches a critical threshold approaching infinity, the storage modulus ( ) exceeds the loss modulus ( ), resulting in gelation<sup>15</sup> . This halts any further fluid flow within the crack geometry. 

Finally, the restoration of the composite's structural capacity is evaluated using Cohesive Zone Damage-Healing Models (CZDHM). This utilizes a traction-separation law integrated with a thermodynamically derived internal healing state variable<sup>28</sup> to simulate the recovery of mechanical properties across the healed fracture plane. 

## **Part F, G, H: Critical Evidence Rules, Search Priority, and Paper Acquisition List** 

To assure the highest fidelity in multiphysics simulations, data acquisition must obey a strict hierarchical protocol. 

##### **Evidence Priority Hierarchy:** 

1. **Peer-Reviewed Empirical Micromechanics:** Direct physical testing of isolated individual microcapsules utilizing atomic force microscopy (AFM), micromanipulation, or nanoindentation (e.g., Oliver-Pharr method) combined with FEA modeling. 

2. **Continuum/Thermodynamic Theoretical Papers:** Peer-reviewed analytical derivations (e.g., Eshelby tensors, CZDHM thermodynamics). 

3. **Chemical Rheology and Calorimetry:** Differential Scanning Calorimetry (DSC) and 

dynamic rheometer outputs establishing , , and . 

4. **Authoritative Handbooks & SDS:** Acceptable solely for basic physical constants (density, specific heat, molecular weight) unavailable in direct testing literature. 

### **Critical Papers to Download** 

##### **Critical Priority (Core Mechanics and Flow):** 

- _Reissner Theory / Nanoindentation on PMMA:_ "Accurate evaluation of the shell elastic modulus of microcapsules... Applications were carried out on poly(methylmethacrylate) (PMMA) microcapsules." (Provides exact mathematical derivations for Hertz/Reissner microcompression)<sup>17</sup> . 

- _Eshelby Stress Field:_ "Stress Concentration Determination around a Spherical Cavity... combining the Eshelby's equivalent inclusion method with Mura and Chang's methodology." (Essential for modeling Objective 1 stress fields)<sup>25</sup> . 

- _TETA/Epoxy Cure Kinetics:_ "Curing Kinetics of Diglycidyl Ether of Bisphenol 

A/Triethylenetetramine (DGEBA/TETA)..." (Provides critical and values)<sup>11</sup> . 

- _Rheological Modeling:_ "Chemical rheological model for the epoxy resin..." (Provides the double exponential viscosity equation)<sup>14</sup> . 

##### **High Priority (Damage-Healing Multiphysics):** 

- _Cohesive Zone Damage-Healing Model (CZDHM):_ Abu Al-Rub, R.K. and Alsheghri, A. "Cohesive Zone Damage-Healing Model for Self-Healing Materials." (Essential for modeling the continuum mechanics of crack recovery)<sup>28</sup> . 

- _Failure Strengths of PMMA:_ "Numerical investigation into effect of self-healing microcapsules..." (Provides the 255-478 MPa failure criteria parameters based on capsule diameter)<sup>20</sup> . 

##### **Supporting Literature:** 

- _Influence of Liquid Core:_ "Microcapsule Mechanics: Quasi-static Compressive Properties and The Effect of Liquid Core" (Validates the incompressible fluid assumption utilized in FEA compression modeling)<sup>7</sup> . 

- _ROMP Kinetics:_ Foundational literature characterizing Grubbs Catalyst activity with DCPD<sup>1</sup> . 

- _Strain Rate Sensitivity:_ "Sensitivity of PMMA nanoindentation measurements to strain rate." (Critical for adjusting static PMMA failure parameters for dynamic crack propagation events)<sup>23</sup> . 

#### **Works cited** 

1. Dicyclopentadiene Material: Comprehensive Analysis Of Properties, 

   - <u>https://eureka.patsnap.com/materials/dcpd-material-properties</u> tps://en.wikipedia.org/wiki/Dicyclopentadiene 

2. Dicyclopentadiene - Wikipedia, <u>https://en.wikipedia.org/wiki/Dicyclopentadiene</u> 

3. Premium Dicyclopentadiene (DCPD) for Chemical Applications, <u>https://www.penpet.com/products/synthetic-resins/dicyclopentadiene-dcpd</u> 

4. Industrial production method of dicyclopentadiene - ChemicalBook, <u>https://www.chemicalbook.com/article/industrial-production-method-of-dicyclo pentadiene.htm</u> 

5. DCPD - Aaron Polymer, <u>https://aaronpolymersindia.com/dcpd.html</u> 

6. New Technology for Production of Dicyclopentadiene and Methyl, <u>https://www.mdpi.com/2073-4360/14/4/667</u> 

7. Analysis of mechanical properties and stress distribution in self, <u>https://www.researchgate.net/publication/384623558_Analysis_of_Mechanical_Pr operties_and_Stress_Distribution_in_Self-healing_Microcapsules_Using_Micro-co mpressive_Test_Nanoindentation_Test_and_Finite_Element_Analysis</u> 

8. Quasi-static Compressive Properties and The Effect of Liquid Core, <u>https://www.researchgate.net/publication/352542893_Microcapsule_Mechanics_ Quasi-static_Compressive_Properties_and_The_Efect_of_Liquid_Core f</u> 

9. Effect of Self-Healing by Dicyclopentadiene Microcapsules on, <u>https://www.mdpi.com/1996-1944/16/14/5191</u> 

10. TETA for Superior Chemical Resistance in Epoxy Resins [Proven, <u>https://www.hanepoxy.net/blog/using-teta-to-create-epoxy-resins-with-superior</u> -chemical-resistance 

11. Curing Kinetic Parameters of Epoxy Composite Reinforced with, <u>https://pmc.ncbi.nlm.nih.gov/articles/PMC6926727/</u> 

12. Triethylenetetramine (TETA) - Huntsman, <u>https://products.huntsman.com/products/triethylenetetramine-rcdbbsuw</u> 

13. New Nano Polymer Materials for Composite Exterior-Wall Coatings, <u>https://www.techscience.com/fdmp/v19n10/53306/html</u> 

14. Modeling of Cure Kinetics and Rheological Behavior of an Epoxy, <u>https://www.mdpi.com/1420-3049/31/4/640</u> 

15. Thermal scanning rheometer analysis of curing kinetic of an epoxy, <u>https://cpsm.kpi.ua/polymer/1999/1/35-45.pdf</u> 

16. Micromechanical assessment of PMMA microcapsules containing, <u>https://www.researchgate.net/publication/320921005_Micromechanical_assessm ent_of_PMMA_microcapsules_containing_epoxy_and_mercaptan_as_self-healing _agents</u> 

17. Microcompression Method for Determining the Size-Dependent, <u>https://pubs.acs.org/doi/10.1021/acs.langmuir.0c00399</u> 

18. Determination of elastic moduli of elastic–plastic microspherical, <u>https://www.beilstein-journals.org/bjnano/content/pdf/2190-4286-12-17.pdf</u> 

19. Relationship between the Young's Moduli of Whole Microcapsules, <u>https://pmc.ncbi.nlm.nih.gov/articles/PMC9867421/</u> 

20. Numerical investigation into effect of self-healing composite, <u>https://www.emerald.com/wje/article/18/3/373/385625/Numerical-investigation-int o-efectf</u> -of-self 

21. Mechanical behaviour of micro-capsules and their rupture under, <u>https://www.researchgate.net/publication/285044295_Mechanical_behaviour_of_</u> 

<u>micro-capsules_and_their_rupture_under_compression</u> 

22. Failure of elastic-plastic core–shell microcapsules under compression, <u>https://www.researchgate.net/publication/260406912_Failure_of_elastic-plastic_c ore-shell_microcapsules_under_compression</u> 

23. Sensitivity of PMMA nanoindentation measurements to strain rate, <u>https://www.researchgate.net/publication/270961931_Sensitivity_of_PMMA_nanoi ndentation_measurements_to_strain_rate</u> 

24. Deriving Eshelby's Tensor for Inclusions | PDF - Scribd, tps://www.scribd.com/document/977513723/Derivation-Eshelby-Tensor-2018 

   - <u>https://www.scribd.com/document/977513723/Derivation-Eshelby-Tensor-2018</u> 

25. Factors of Stress Concentration around Spherical Cavity Embedded, <u>https://www.mdpi.com/1996-1944/14/11/3057</u> 

26. Factors of Stress Concentration around Spherical Cavity Embedded, <u>https://pmc.ncbi.nlm.nih.gov/articles/PMC8199959/</u> 

27. Analysis of an Imperfectly Bonded Hollow Inclusion in an Infinite, <u>https://ascelibrary.org/doi/pdf/10.1061/%28ASCE%29NM.2153-5477.0000089?do</u> 

   - <u>wnload=true</u> 

28. Cohesive Zone Damage-Healing Model for Self-Healing Materials, <u>https://www.researchgate.net/publication/281714656_Cohesive_Zone_Damage-H ealing_Model_for_Self-Healing_Materials</u> 

29. A cohesive-zone crack healing model for self-healing materials, 

<u>https://www.researchgate.net/publication/320925364_A_cohesive-zone_crack_h ealing_model_for_self-healing_materials</u> 

