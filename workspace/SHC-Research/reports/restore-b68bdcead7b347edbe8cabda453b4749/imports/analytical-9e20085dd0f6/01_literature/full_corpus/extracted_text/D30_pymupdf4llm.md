

_Article_ 

# **Modeling of Cure Kinetics and Rheological Behavior of an Epoxy Resin Using DSC and Rheometry** 

**Xueqin Yang**<sup>**1**</sup> **, Haijun Chen**<sup>**1**</sup> **, Yamei Wang**<sup>**1**</sup> **, Wenjian Zheng**<sup>**1,**</sup> ***, Jie Sun**<sup>**1,**</sup> ***, Yaodong Liu**<sup>**1**</sup> **and Jintang Zhou**<sup>**2**</sup> 

- 1 Suzhou Laboratory, Suzhou 215123, China; yangxq01@szlab.ac.cn (X.Y.) 

- 2 College of Materials Science and Technology, Nanjing University of Aeronautics and Astronautics, Nanjing 211100, China 

- Correspondence: zhengwj@szlab.ac.cn (W.Z.); sunj@szlab.ac.cn (J.S.) 

### **Abstract** 

Epoxy resins with excellent overall performance, are widely used in aerospace, automotive, and related fields, frequently in combination with reinforcing fibers to fabricate composites. To enable controllable epoxy processing for prepreg fabrication and composite forming, a rheological model and a curing kinetics model were developed and experimentally validated for an epoxy resin. Rotational rheometry was conducted to quantify the viscosity evolution with temperature and time, enabling construction of a corresponding rheological model. Comparison between model predictions and experimental measurements exhibited a high level of consistency across a wide temperature range. Furthermore, differential scanning calorimetry (DSC) was employed to measure heat-flow curves at different heating rates. The degree of curing was calculated from the heat-flow data, and an autocatalytic curing kinetics model was established based on a reaction kinetics formulation. And the accuracy of the model was verified by isothermal experiments. The developed rheological model provides a theoretical basis and practical guidance for resin processing and prepreg fabrication, whereas the curing kinetics model supports the design and control of curing and forming schedules for epoxy-matrix composites. 

**Keywords:** epoxy resin; rheology; cure kinetics; DSC; rheological model 

## **1. Introduction** 



Academic Editor: Pietro Russo 

Received: 17 January 2026 Revised: 8 February 2026 Accepted: 9 February 2026 Published: 12 February 2026 

**Copyright:** © 2026 by the authors. Licensee MDPI, Basel, Switzerland. This article is an open access article distributed under the terms and conditions of the Creative Commons Attribution (CC BY) license. 

Epoxy resins are widely used as matrices for high-performance fiber-reinforced composites in aerospace, automobiles, transportation and related engineering fields due to their excellent mechanical properties, chemical resistance, and processability [1–5]. In practical manufacturing, epoxy-based prepregs and composite parts are typically produced through a sequence of heating, impregnation, curing and forming steps. The quality and consistency of these products are strongly governed by the evolution of resin viscosity and the progression of the curing reaction, which together determine key processing outcomes such as fiber impregnation, resin flow and bleed, void removal, and final degree of cure [6,7]. Consequently, establishing predictive models for rheological evolution and cure kinetics are essential for defining robust processing windows and designing reliable curing schedules. Such models not only deepen the understanding of curing behavior and underlying reaction mechanisms, but also provide a scientific basis for optimizing processing parameters in resin-based composite manufacturing [8,9]. Although chemorheological models and cure kinetics have been reported for thermosetting systems, their predictive accuracy is often 

_Molecules_ **2026** , _31_ , 640 

https://doi.org/10.3390/molecules31040640 

_Molecules_ **2026** , _31_ , 640 

2 of 14 

insufficiently validated, particularly under isothermal conditions [7,10]. Consequently, practical processing design and composite forming remain constrained. 

Resin rheology plays a direct and decisive role in epoxy processing and prepreg fabrication [7,11,12]. The viscosity–temperature response governs resin flow, fiber wetting, and impregnation, whereas the time-dependent viscosity increase during curing progressively restricts flow and ultimately limits the processing time [7,13]. Rotational rheometry provides an effective route to quantify viscosity–temperature behavior under programmed heating as well as viscosity evolution under isothermal conditions. Based on these datasets, chemorheological models can be established to describe viscosity development within the processing-relevant temperature window, enabling quantitative definition of temperature ranges and time constraints for manufacturing [13,14]. Among the available formulations, the double Arrhenius viscosity model is extensively applied in empirical approaches and is recognized for its broad applicability [15,16]. 

Differential scanning calorimetry (DSC) has been widely employed to characterize the non-isothermal curing behavior of thermosetting resins and to extract kinetic parameters from heat-flow responses acquired at different heating rates [7,17–19]. In kinetic analyses, the _n_ th-order model and the autocatalytic model are among the most commonly used formulations [20,21]. The _n_ th-order model is often adopted as a baseline because of its mathematical simplicity. However, some epoxy systems exhibit pronounced autocatalytic features due to the generation of reactive species during curing [17,20,22]. In such cases, a single _n_ th-order description may not adequately capture the curing behavior over the full conversion range, and an autocatalytic formulation is therefore more appropriate. Moreover, beyond non-isothermal fitting, validation against isothermal curing data is required to ensure that the identified kinetic model is reliable for processing design [10,18]. 

Previous studies have investigated rheological and curing kinetics models for resins. However, systematic validation of the accuracy of these models under non-isothermal and/or isothermal conditions remains limited. In this study, the rheological behavior and curing kinetics of a high-performance epoxy resin were systematically investigated with the aim of providing modeling tools for prepreg processing and composite curing. Viscosity–temperature profiles and isothermal viscosity evolutions were measured using rotational rheometry, and a rheological model was established and validated by comparison with experimental data. The non-isothermal curing behavior was characterized by DSC at multiple heating rates. An _n_ th-order kinetic model was first evaluated based on the DSC-derived conversion data, and its applicability to the resin system was assessed. The autocatalytic nature of the curing reaction was then examined, and a two-parameter autocatalytic kinetic model was developed to describe the curing process. The model was validated using both non-isothermal and isothermal datasets, demonstrating good agreement between predictions and experiments. The resulting rheological and kinetic models provide a quantitative basis for the processing-window definition and curing-schedule design for the epoxy resin and its composite systems. 

## **2. Results and Discussion** 

### _2.1. Rheological Equations of Epoxy Resin_ 

Chemical rheological models are widely used to describe and interpret the rheological evolution of thermosetting resins during curing, thereby providing guidance for resin processing and prepreg fabrication [8,13,23]. Accordingly, the viscosity–temperature behavior of the epoxy resin was characterized, as shown in Figure 1. Figure 1a presented the viscosity–temperature profiles measured at heating rates of 1 and 3<sup>_◦_</sup> C/min over the range of 50–180<sup>_◦_</sup> C. The viscosity decreased sharply with increasing temperature at the early stage, which was attributed to enhanced segmental mobility and increased flowability of 

https://doi.org/10.3390/molecules31040640 

_Molecules_ **2026** , _31_ , 640 

3 of 14 

the polymer chains [24–26]. With further heating, the viscosity started to increase at approximately 100<sup>_◦_</sup> C and then rose progressively. This trend suggested the onset and gradual development of a cross-linked three-dimensional network, which increasingly constrained chain-segment mobility and consequently led to a pronounced increase in the resin viscosity. Upon heating above 100<sup>_◦_</sup> C, the curing reaction progressively initiated, resulting in a concomitant increase in resin viscosity. By contrast, the viscosity remained below 100 Pa _·_ s throughout the 75–100<sup>_◦_</sup> C interval in accordance with the requirements of the prepreg process. On this basis, 75<sup>_◦_</sup> C, 82.5<sup>_◦_</sup> C, 90.5<sup>_◦_</sup> C and 97.5<sup>_◦_</sup> C were selected as the isothermal viscosities to characterize the rheological behavior. As shown in Figure 1b, the epoxy resin exhibited a gradual time-dependent increase in viscosity during isothermal holding. 





















































**Figure 1.** ( **a** ) Viscosity–temperature curves of the epoxy resin. ( **b** ) Viscosity–time curves of the epoxy resin under different constant temperatures. ( **c** ) Experimental values and fitted curves for ln _η_ 0 versus 1/ _T_ . ( **d** ) The curves of ln( _ηt_ / _η_ 0) versus time under different constant temperature. ( **e** ) Experimental values and fitted curves for ln _n_ versus 1/ _T_ . ( **f** ) Comparison of experimental data with fitted curves for the viscosity equation. 

Within the full processing temperature window, the viscosity ( _ηt_ ) of the resin at time _t_ conforms to the double Arrhenius viscosity model [15,16,27] referenced to the initial viscosity ( _η_ 0) of the epoxy resin, as follows: 



where _n_ is the model parameter and _t_ is the time. _η_ 0 and _n_ conform to the double Arrhenius viscosity equation, that is: 





where _k_ 1, _k_ 2, _k_ 3, and _k_ 4 are the parameters of the chemorheological model of thermosetting resin and _T_ is the temperature. 

To examine the temperature ( _T_ ) dependence of the initial viscosity ( _η_ 0), Equation (2) was transformed as 



https://doi.org/10.3390/molecules31040640 

_Molecules_ **2026** , _31_ , 640 

4 of 14 

Furthermore, the viscosity–time curves of the epoxy resin at 75<sup>_◦_</sup> C, 82.5<sup>_◦_</sup> C, 90.5<sup>_◦_</sup> C and 97.5<sup>_◦_</sup> C were further analyzed to extract the corresponding initial viscosity ln _η_ 0 at each temperature. By plotting the relationship between ln _η_ 0 and 1/ _T_ , a linear relationship between ln _η_ 0 and 1/ _T_ was established, as shown in Figure 1c. Linear regression of ln _η_ 0 versus 1/ _T_ was performed, and the fitted intercept and slope were determined to be _lnk1_ = _−_ 14.168 and _k2_ = 6480.8, respectively. Therefore, the value of _k1_ was 7.029 _×_ 10<sup>_−_7</sup> . Consequently, the relationship between _η0_ and _T_ for epoxy resin based on Equation (2) was expressed as 



To obtain the relationship between _n_ and _T_ , Equation (3) was transformed as follows: 



And Equation (1) was converted into 



Based on Equation (7), ln ( _ηt_ / _η_ 0) was plotted as a function of time ( _t_ ) at the selected temperature in Figure 1d. The resulting datasets were fitted to extract the parameter _n_ at each temperature, and the obtained _n_ values were summarized in Table 1. To ensure sufficient numerical accuracy in modeling, the fitted parameters were reported with extended decimal places. However, their physical reliability was limited by experimental uncertainty and fitting sensitivity, and minor numerical variations should not be overinterpreted. 

**Table 1.** The _n_ values of the epoxy resin system at different temperatures. 

|**T/**<sup>_◦_</sup>**C**|**75**|**82.5**|**90**|**97.5**|
|---|---|---|---|---|
|_n_|0.0018|0.0038|0.0097|0.016|



Based on the _n_ values given in Table 1, these values were transformed by the natural logarithm, and then linear fitting was performed with 1/ _T_ as the independent variable. The results were shown in Figure 1e. Based on the above analysis, the fitted slope and intercept were _k4_ = _−_ 12,904 and _lnk3_ = 30.757, respectively. Therefore, based on Equation (6), the functional relationship between _ln n_ and _T_ was established as follows: 



By incorporating Equation (8) into Equation (1), Equation (9) was derived as follows: 



Subsequently, combining Equations (5) and (9) in the final correlation among _ηt_ , _T_ , and _t_ , serving as the chemical rheological model for the epoxy resin, specifically, gives 



That was 



As presented in Figure 1f, the experimental data agreed well with the curves predicted by the chemical rheological model, demonstrating a high level of consistency and indicat- 

https://doi.org/10.3390/molecules31040640 

_Molecules_ **2026** , _31_ , 640 

5 of 14 

ing good predictive accuracy. The developed chemical rheological model for the epoxy resin provides a theoretical basis for defining the processing temperature window and constraining the processing time during prepreg fabrication. 

### _2.2. Curing Temperature Range of Epoxy Resin_ 

The curing behavior of epoxy resin at different heating rates was characterized by non-isothermal DSC. Figure 2 showed the DSC curves and characteristic temperatures at different heating rates. The DSC traces exhibited two exothermic peaks as exhibited in Figure 2a, and the exothermic process was completed below 300<sup>_◦_</sup> C, indicating that the resin can be fully cured within this temperature range. 



<!-- Start of picture text -->
(a) (b)320<br>1℃/min Tf=3.4482β+236.37<br>3℃/min Experimental value<br>280<br>5℃/min Fitted curve<br>10 ℃/min<br>240<br>15 ℃/min<br>Heat Flow 200<br>Tp=4.7995β+183.83<br>160<br>Ti=2.3283β+142.86<br>ex0 120<br>100 150 200 250 300 0 5 10 15<br>Temperature (°C) β(C/min)<br><!-- End of picture text -->

**Figure 2.** ( **a** ) DSC curves of epoxy resin at different heating rates and ( **b** ) the _T-β_ curves for epoxy resin. 

With increasing heating rate, the exothermic peak temperature shifted toward higher temperatures, accompanied by an increase in the reaction enthalpy. Meanwhile, the initial temperature ( _Ti_ ), peak temperature ( _Tp_ ) and final temperature ( _Tf_ ) of the exothermic peak of the exothermic event all increased [28,29]. This behavior could be attributed to the reduced residence time at lower temperatures at higher heating rates, which delayed the progression of the curing reaction and consequently shifted the characteristic temperatures to higher values [30,31]. 



The _Ti_ , _Tp_ , and _Tf_ at different heating rates were listed in Table 2. Accordingly, the _T_ and _β_ relationships were established by plotting the characteristic temperatures _Ti_ , _Tp_ , and _Tf_ as functions of the heating rate ( _β_ ) in Figure 2b. The characteristic temperature ( _Ti_ , _Tp_ , and _Tf_ ) varies linearly with the heating rate _β_ [28,32], as expressed by Equation (12). And three curves of _Ti-β_ , _Tp-β_ and _Tf-β_ were fitted based on the heating rate and characteristic temperature, respectively. Each curve was extrapolated to _β_ = 0 to obtain the corresponding intercept, which defined the gelation temperature ( _Ti_ ), curing temperature ( _Tp_ ), and postcuring temperature ( _Tf_ ) of the epoxy resin, respectively. The calculated values of _Ti_ , _Tp_ , and _Tf_ were 142.86<sup>_◦_</sup> C, 183.83<sup>_◦_</sup> C, and 236.37<sup>_◦_</sup> C at _β_ = 0, respectively, as summarized in Table 3. These results indicated that the curing temperature window of the resin spanned 142.86–236.37<sup>_◦_</sup> C. 

https://doi.org/10.3390/molecules31040640 

_Molecules_ **2026** , _31_ , 640 

6 of 14 

**Table 2.** Characteristic temperatures of epoxy resins at different heating rates. 

|**Heating**<br>**Rate/(**<sup>_◦_</sup>**C/min)**|**_Ti_/**<sup>_◦_</sup>**C**|**_Tp_/**<sup>_◦_</sup>**C**|**_Tf_/**<sup>_◦_</sup>**C**|**∆****_T_/**<sup>_◦_</sup>**C**|
|---|---|---|---|---|
|1|137.30|175.72|233.87|202.63|
|3|152.04|202.93|249.59|201.84|
|5|152.89|216.78|259.82|201.15|
|10|165.78|236.01|273.79|187.83|
|15|178.16|249.91|284.02|181.82|



**Table 3.** Characteristic temperature at _β_ = 0<sup>_◦_</sup> C/min calculated based on _T-β_ extrapolation method. 

|**Heating**<br>**Rate/(**<sup>_◦_</sup>**C/min)**|**_Ti_/**<sup>_◦_</sup>**C**|**_Tp_/**<sup>_◦_</sup>**C**|**_Tf_/**<sup>_◦_</sup>**C**|**∆****_T_/**<sup>_◦_</sup>**C**|
|---|---|---|---|---|
|0|142.86|183.83|236.37|78.23|



_2.3. Curing Kinetics Equation of nth-Order Reaction for Epoxy Resin_ 

For curing reactions of thermosetting resins, the kinetics is most described using an _n_ th-order reaction model [20,21,33], expressed as follows: 



where α denotes the degree of conversion, _t_ is the reaction time (s), _k_ is the curing rate constant, and _n_ is the reaction order. 

Under isothermal conditions, the temperature _T_ dependence of the rate constant _k_ is commonly described by the Arrhenius equation, given as follows: 



where _T_ represents the absolute temperature. 

By combining Equations (13) and (14), the _n_ th-order curing kinetics equation was obtained as follows: 



Subsequently, the model parameters _Ea_ , _n_ and _A_ were determined. The activation energy _Ea_ was evaluated using three methods, as summarized below. The Kissinger equation [28,32] was given as follows: 



The Ozawa equation [34,35] was written as follows: 



The Straink equation [34,36] was expressed as: 



https://doi.org/10.3390/molecules31040640 

_Molecules_ **2026** , _31_ , 640 

7 of 14 

In the previous equations, _A_ is the pre-exponential factor (S<sup>_−_1</sup> ), _R_ is the universal gas constant (8.3145 J/(mol _·_ K)), _Tp_ is the peak temperature (K), and _Ta_ denotes the temperature corresponding to a given degree of cure. 

According to Equation (16), Figure 3a was constructed, and _Ea_ was obtained from the slope of the fitted line as 64,693.562 J _·_ mol<sup>_−_1</sup> . Furthermore, Figure 3b was generated based on Equation (17), and linear fitting of the corresponding plot yielded _Ea_ = 67,970.111 J _·_ mol<sup>_−_1</sup> from the slope. Following Equation (18), the characteristic curing temperatures at different heating rates were used to establish the corresponding plot in Figure 3c. The _Ea_ as a function of conversion _a_ was then determined from the fitted slope. The resulting _Ea_ values in the range of 0.2 _≤ a ≤_ 0.8 were shown in Figure 3d, with an average of 80,620.616 J _·_ mol<sup>_−_1</sup> . The individual values reflected methodological differences but fall within a comparable range; thus, an averaged _Ea_ value of 71,094.763 J _·_ mol<sup>_−_1</sup> , derived from the three methods, was reported only as a reference. 





















































**Figure 3.** Determination of kinetic parameters from DSC data. ( **a** ) ln _T_<sup>_<u>β</u>_</sup> _p_<sup>2versus</sup> _T_<sup><u>1</u></sup> _P_<sup>.(</sup><sup>**b**) ln</sup> _T_<sup>_<u>β</u>_</sup> _p_<sup>2versus</sup> _T_<sup><u>1</u></sup> _P_<sup>.</sup> _<u>β</u>_ ( **c** ) _ln Ta_<sup>1.92versus</sup> _Ta_<sup><u>1</u>. (</sup><sup>**d**)</sup><sup>_Ea_as a function of degree of cure in the range of 0.2</sup><sup>_≤a ≤_0.8. (</sup><sup>**e**) Comparison</sup> between experimental and model-predicted _da/dt_ as a function of temperature. 

Subsequently, the reaction order _n_ was determined using the Crane method [37,38]: 



Based on the Crane method in Equation (19) and the slope of the fitted line in Figure 3b, the reaction order was calculated by substituting the obtained _Ea_ , giving _n_ = 0.9943. The pre-exponential factor _A_ was further calculated from the intercept of the Kissinger plot (Equation (16)) in Figure 3a, yielding _A_ = 1.397 _×_ 10<sup>6</sup> S<sup>_−_1</sup> . By inserting _Ea_ , _n_ , and _A_ into Equation (15), the _n_ th-order curing kinetics equation for the epoxy resin was obtained as follows: 



https://doi.org/10.3390/molecules31040640 

_Molecules_ **2026** , _31_ , 640 

8 of 14 

The _n_ th-order kinetic equation was used to predict _dα/dt_ at heating rates of 1<sup>_◦_</sup> C/min, 5<sup>_◦_</sup> C/min and 15<sup>_◦_</sup> C/min, and the predictions were compared with the corresponding experimental results, as exhibited in Figure 3e. A pronounced discrepancy was observed between the calculated and measured _dα/dt_ profiles, indicating that the _n_ th-order model was not suitable for this epoxy resin. 

### _2.4. Curing Kinetic Equation of Autocatalytic Reaction of Epoxy Resin_ 

To determine whether the curing process of the epoxy resin exhibited autocatalytic characteristics, the data in Figure 2a were converted into the curing degree _a_ versus temperature _T_ curves in Figure 4a. The resulting curves were distinctly S-shaped, indicating pronounced autocatalytic behavior during curing of the epoxy resin [39,40]. 



















































**Figure 4.** ( **a** ) The relationship between the curing degree _a_ and temperature _T_ . ( **b** ) Linear fitting curves of ln( _da_ / _dt_ ) and 1/ _T,_ and ( **c** ) _Ea_ within the range of 0.2 _≤ a ≤_ 0.8. The relationship between ( **d** ) _y_ ( _a_ ), ( **e** ) _z_ ( _a_ ), and _a_ at different heating rates. 

Consequently, a two-parameter autocatalytic kinetic model was adopted to describe the curing kinetics of the epoxy resin, and the Málek conversion-rate formulation was introduced for the analysis [30,41]: 



where _f_ ( _a_ ) = _a_<sup>_m_</sup> (1 _− a_ )<sup>_n_</sup> , _m_ is the reaction order associated with the autocatalytic term, and _n_ is the reaction order related to the curing-agent contribution. Thus, the formula for the autocatalytic model was as follows: 



Applying a logarithm transformation to Equation (22) gave 



https://doi.org/10.3390/molecules31040640 

_Molecules_ **2026** , _31_ , 640 

9 of 14 

Based on Equation (22), ln( _da/dt_ ) was plotted against 1/ _T_ at degrees of cure _a_ = 0.2–0.8, yielding a linear relationship in Figure 4b. The slope of the fitted line corresponded to _−Ea/R_ , from which the _Ea_ was obtained. The resulting _Ea_ values as a function of _a_ were shown in Figure 4c. Averaging _Ea_ over _a_ = 0.2–0.8 gave _Ea_ = 66,221.604 J _·_ mol<sup>_−_1</sup> . 

To further verify whether the curing reaction followed an autocatalytic mechanism, the _y_ ( _a_ ) and _z_ ( _a_ ) functions proposed by Málek were employed [30,41]. These functions were auxiliary kinetic functions derived from the normalized reaction rate and were commonly used to identify the underlying reaction mechanism of thermosetting systems. The _y_ ( _a_ ) function highlighted the contribution of the autocatalytic term at different degrees of conversion, whereas the _z_ ( _a_ ) function reflected the combined influence of temperature and reaction progress. The relative positions of the maxima of _y_ ( _a_ ) and _z_ ( _a_ ) provided qualitative criteria for distinguishing between different kinetic models. In particular, the conditions of 0 < _aM_ < _a_<sup>∞</sup> _p_<sup>and</sup><sup>_a_∞</sup> _p̸_<sup>=0.632wereindicativeofautocatalyticreactionbehavior.The</sup> formulas for _y_ ( _a_ ) and _z_ ( _a_ ) were defined as follows: 





where _x_ = _Ea_ / _RT_ and _π(x)_ denoted the fourth-order rational approximation of the temperature integral proposed by Semun-Yang [42], given by: 



By substituting the _Ea_ obtained in Figure 4c into the expressions for _y_ ( _a_ ) and _z_ ( _a_ ), the corresponding _y_ ( _a_ )– _a_ and _z_ ( _a_ )– _a_ relationships were determined. After normalization, the resulting curves were presented in Figure 4d,e. The values at which _y_ ( _a_ ) and _z_ ( _a_ ) reached their maxima were denoted as _aM_ and _a_<sup>∞</sup> _p_<sup>,respectively,andthecorrespondingvalues</sup> at different heating rates were listed in Table 4. As summarized in Table 4, the criteria 0 < _aM_ < _a_<sup>∞</sup> _p_<sup>and</sup><sup>_a_∞</sup> _p̸_<sup>= 0.632 were satisfied, confirming that the curing reaction of the epoxy</sup> resin followed an autocatalytic ( _m_ , _n)_ kinetic model [39,43]. 

**Table 4.** The values of _aM_ and _a_<sup>∞</sup> _p_ obtained by DSC corresponding to different heating rates. 

|**Heating**<br>**Rate/(**<sup>_◦_</sup>**C/min)**|**1**|**3**|**5**|**10**|**15**|
|---|---|---|---|---|---|
|_aM_|0.1546|0.1289|0.1149|0.1102|0.1069|
|_a_<sup>∞</sup><br>_p_|0.7176|0.7297|0.9666|0.9341|0.9464|



Equation (23) was treated as a function of the _a_ , and fitted by nonlinear regression with iterative optimization to determine _lnA_ and the parameters _m_ and _n_ for each heating rate. The resulting values of _m_ , _n_ and _A_ , along with their mean values, are summarized in Table 5. For clarity, the kinetic parameters of the autocatalytic model, namely A, _Ea_ , m, and n, were summarized in Table 6. 

https://doi.org/10.3390/molecules31040640 

_Molecules_ **2026** , _31_ , 640 

10 of 14 

**Table 5.** Curing kinetic parameters of autocatalytic model of epoxy resin. 

|**Heating**<br>**Rate/(**<sup>_◦_</sup>**C/min)**|**_m_**|**_n_**|**_A_**|
|---|---|---|---|
|1|0.10101|0.99506|31,318.3667|
|3|0.29631|1.02972|45,588.46486|
|5|0.28176|0.80019|39,386.16927|
|10|0.39647|0.82262|50,904.16366|
|15|0.31296|0.77102|45,791.32767|
|Mean value|0.277702|0.883722|42,597.69843|



**Table 6.** Autocatalytic kinetic parameters of the epoxy resin. 

|**A**|**_Ea_**|**_m_**|**_n_**|
|---|---|---|---|
|42,597.69843|66,221.604 J_·_mol<sup>_−_1</sup>|0.277702|0.883722|



Substituting the mean _m_ , _n_ and _A_ values into Equation (22) yielded the corresponding curing kinetics equation, as follows: 



Subsequently, Equation (27) was used to calculate the _da/dt-T_ and _a-T_ profiles at different heating rates. The calculated curves were compared with the corresponding experimental data, as presented in Figure 5a,b. Good agreement was observed for both the _da/dt-T_ and _a-T_ relationships, suggesting that the autocatalytic model could reliably describe and predict the curing behavior of the epoxy resin. 



<!-- Start of picture text -->
(a)0.005 ....Fitted curve (b)1.0<br>… Experimental curve<br>0.004 Experimental curve 0.8 Fitted curve<br>……1C/min<br>0.003 3 ℃/min1 ℃/min 0.6 ……3℃/min ……5C/min<br>dadt0.002 5 ℃/min10 ℃/min degree0.4 ……15℃/min……10℃/min<br>15 ℃/min<br>0.001<br>Curing<br>0.2<br>0.000<br>0.0<br>400 450 500 550 50 100 150 200 250 300<br>Temperature (K) Temperature (°C)<br>(c) (d)<br>1.0 1.0<br>0.8 0.8<br>0.6 0.6<br>degree<br>…… 190 ℃<br>0.4 0.4<br>…… 180 ℃<br>Curing0.2 Fitted curve at 180 C Curing degree0.2 …… 170 ℃<br>Experimental curve at 180 °C …… 160 ℃<br>0.0 0.0<br>0 30 60 90 120 150 0 30 60 90 120 150 180<br>Time (s) Time (s)<br><!-- End of picture text -->

**Figure 5.** Comparison between experimental and model-predicted ( **a** ) _da/dt_ and ( **b** ) curing degree at different temperatures. ( **c** ) The curing degree predicted by the model was verified by an isothermal experiment at 180<sup>_◦_</sup> C. ( **d** ) Model-predicted evolution of curing degree with time at various temperatures. 

https://doi.org/10.3390/molecules31040640 

_Molecules_ **2026** , _31_ , 640 

11 of 14 

The results in Figure 5a,b validated the predictive capability of the autocatalytic model under non-isothermal conditions. To further assess its applicability under isothermal curing, the relationship of _a_ and _t_ at 180<sup>_◦_</sup> C was calculated using Equation (27), as presented in Figure 5c. In parallel, isothermal DSC measurements were performed for epoxy resin at 180<sup>_◦_</sup> C to obtain the experimental _a–t_ curve. Comparison between the experimental data and Equation (27) predictions showed good agreement, indicating that Equation (27) could be used to estimate the curing time under isothermal conditions. Furthermore, the autocatalytic kinetic model was employed to predict the evolution of _a_ with time at 160<sup>_◦_</sup> C, 170<sup>_◦_</sup> C, 180<sup>_◦_</sup> C, and 190<sup>_◦_</sup> C under isothermal conditions (Figure 5d), enabling estimation of the time required to reach complete cure at each temperature. As expected, the curing time decreased markedly with increasing isothermal temperature. The predictions provide a quantitative basis for designing and controlling the curing and forming schedules of the resin and its composites. 

## **3. Experimental Sections** 

### _3.1. Materials_ 

A high-performance multifunctional epoxy resin (ER220) was purchased from Suzhou Shanmuxi New Materials Co., Ltd. (Suzhou, China). The formulation consisted primarily of a tetrafunctional epoxy resin and a trifunctional epoxy resin, with poly (ether sulfone) (PES) as a toughening agent, 4,4<sup>_′_</sup> -diaminodiphenyl sulfone as the curing agent, and dicyandiamide as an accelerator. The epoxy equivalent weight, calculated based on the epoxy-containing components, was approximately 102 g _·_ eq<sup>_−_1</sup> , and the non-volatile content was below 1%. The chemical structures of the tetrafunctional and trifunctional epoxy resins are shown in Figure 6. 



<!-- Start of picture text -->
N 0 N<br><!-- End of picture text -->

**Figure 6.** Chemical structures of the ( **a** ) trifunctional and ( **b** ) tetrafunctional epoxy resins used in the ER220 formulation. 

### _3.2. Characterizations_ 

A rotational rheometer (Kinexus PRO+, NETZSCH-Gerätebau GmbH, Selb, Germany) was employed to characterize the rheological behavior of the epoxy resin. Viscosity– temperature profiles were recorded from 50<sup>_◦_</sup> C to 180<sup>_◦_</sup> C at heating rates of 1<sup>_◦_</sup> C/min and 3<sup>_◦_</sup> C/min to determine the temperature window relevant to prepreg processing. In this basis, isothermal rheological tests were performed at 75<sup>_◦_</sup> C, 82.5<sup>_◦_</sup> C, 90<sup>_◦_</sup> C, and 97.5<sup>_◦_</sup> C for 180 min, respectively. The curing kinetics of the epoxy resin were investigated under a nitrogen atmosphere using a DSC 214 differential scanning calorimeter (NETZSCH-Gerätebau GmbH, Selb, Germany) with aluminum crucibles. Measurements were performed from 50<sup>_◦_</sup> C to 300<sup>_◦_</sup> C at heating rates of 1<sup>_◦_</sup> C/min, 3<sup>_◦_</sup> C/min, 5<sup>_◦_</sup> C/min, 10<sup>_◦_</sup> C/min, and 15<sup>_◦_</sup> C/min. Moreover, an isothermal test was conducted at 180<sup>_◦_</sup> C. 

## **4. Conclusions** 

In this work, the rheological behavior and curing kinetics of a high-performance epoxy resin were systematically characterized, modeled, and validated. For rheology, a rotational rheometer was used to obtain the dynamic viscosity–temperature profiles, based on which isothermal rheological measurements at selected temperatures were conducted and a 

https://doi.org/10.3390/molecules31040640 

_Molecules_ **2026** , _31_ , 640 

12 of 14 

corresponding chemorheological model was established. The model predictions agreed well with the experimental data, demonstrating that the proposed model can effectively capture the viscosity evolution of the resin within the processing-relevant temperature window. For cure kinetics, the non-isothermal curing behavior was investigated by DSC at multiple heating rates. An _n_ th-order kinetic model was first assessed based on the DSC data but was found inadequate to describe the curing behavior of this epoxy resin. Subsequently, the conversion characteristics were examined to assess whether a twoparameter autocatalytic mechanism was applicable. An autocatalytic kinetic model was subsequently developed to describe the curing process, and its reliability and predictive accuracy were confirmed by the good agreement between model predictions and both non-isothermal and isothermal experimental data. Overall, the developed rheological model provides guidance for resin processing and prepreg fabrication, whereas the curing kinetics model offers a quantitative basis for designing curing and forming schedules for the resin and its composites. The established characterization–modeling–validation method provides a general framework for modeling the rheological and curing kinetics of epoxy resins. 

**Author Contributions:** X.Y.: Methodology, Validation, Formal analysis, Data curation, Writing— original draft, Writing—review and editing. H.C.: Formal analysis, Validation. Y.W.: Formal analysis. W.Z.: Resources, Project administration. J.S.: Resources, Project administration. Y.L.: Resources. J.Z.: Resources. All authors have read and agreed to the published version of the manuscript. 

**Funding:** This work is supported by the Basic Research Program of Jiangsu (No. BK20232013) and the Young Scientists Fund Project (Category C, No. 52505325). 

**Institutional Review Board Statement:** Not applicable. 

**Informed Consent Statement:** Not applicable. 

**Data Availability Statement:** Data will be made available on request. 

**Conflicts of Interest:** The authors declare no conflicts of interest. 

## **References** 

1. Cheng, C.; Chen, Z.; Huang, Z.; Zhang, C.; Tusiime, R.; Zhou, J.; Sun, Z.; Liu, Y.; Yu, M.; Zhang, H. Simultaneously improving mode I and mode II fracture toughness of the carbon fiber/epoxy composite laminates via interleaved with uniformly aligned PES fiber webs. _Compos. Part A Appl. Sci. Manuf._ **2020** , _129_ , 105696. [CrossRef] 

2. Luo, J.; Xue, Y.; Yang, X.; Yang, C.; Jiang, M.; Zhang, L.; Liu, Y.; Zhang, H.; Yu, J. Integrating Thermal, EMI Shielding, and Mechanical Properties in Carbon Fiber/Epoxy Resin Composites via Interface-Layup Synergistic Design. _Adv. Funct. Mater._ **2025** , _36_ , e13660. [CrossRef] 

3. Yang, X.; Luo, J.; Zhang, J.; Xue, Y.; Ren, H.; Sun, J.; Liu, Y.; Liu, Y.; Zhang, H.; Yu, J. Synergistic enhancement of EMI shielding and interfacial properties in CF/PEKK composites via electrostatic self-assembly of aminated MXene and SPEKK. _Compos. Sci. Technol._ **2025** , _270_ , 111308. [CrossRef] 

4. Su, Y.; Wang, S.; Ma, L.; Gao, H.; Lei, H.; Zhou, W. Cryogenic damage mechanism of CFRP laminates under bending load via in-situ fiber-optic acoustic emission and mode decomposition. _Compos. Part B Eng._ **2026** , _308_ , 112994. [CrossRef] 

5. Szpoganicz, E.; Hübner, F.; Beier, U.; Boutant, E.; Ruckdäschel, H. Investigation of mechanical properties and transverse crack onset of thin-ply carbon-fiber composites in ambient and cryogenic conditions with varying fiber types. _Compos. Sci. Technol._ **2026** , _273_ , 111401. [CrossRef] 

6. Leclerc, J.S.; Ruiz, E. Porosity reduction using optimized flow velocity in Resin Transfer Molding. _Compos. Part A Appl. Sci. Manuf._ **2008** , _39_ , 1859–1868. [CrossRef] 

7. Centea, T.; Grunenfelder, L.K.; Nutt, S.R. A review of out-of-autoclave prepregs–Material properties, process phenomena, and manufacturing considerations. _Compos. Part A Appl. Sci. Manuf._ **2015** , _70_ , 132–154. [CrossRef] 

8. Garschke, C.; Parlevliet, P.P.; Weimer, C.; Fox, B.L. Cure kinetics and viscosity modelling of a high-performance epoxy resin film. _Polym. Test._ **2013** , _32_ , 150–157. [CrossRef] 

9. Geissberger, R.; Maldonado, J.; Bahamonde, N.; Keller, A.; Dransfeld, C.; Masania, K. Rheological modelling of thermoset composite processing. _Compos. Part B Eng._ **2017** , _124_ , 182–189. [CrossRef] 

https://doi.org/10.3390/molecules31040640 

_Molecules_ **2026** , _31_ , 640 

13 of 14 

10. Bernath, A.; Kärger, L.; Henning, F. Accurate cure modeling for isothermal processing of fast curing epoxy resins. _Polymers_ **2016** , _8_ , 390. [CrossRef] 

11. Naito, Y.; Nishikawa, M.; Mobuchon, C.; Poursartip, A.; Matsuda, N.; Hojo, M. Effect of rheological transitions in matrix resin on flow mechanism of carbon Fiber/Epoxy prepreg. _Compos. Part A Appl. Sci. Manuf._ **2021** , _151_ , 106612. [CrossRef] 

12. Stadler, F.J.; Karimkhani, V. Correlations between the characteristic rheological quantities and molecular structure of long-chain branched metallocene catalyzed polyethylenes. _Macromolecules_ **2011** , _44_ , 5401–5413. [CrossRef] 

13. Kim, D.; Centea, T.; Nutt, S.R. Out-time effects on cure kinetics and viscosity for an out-of-autoclave (OOA) prepreg: Modelling and monitoring. _Compos. Sci. Technol._ **2014** , _100_ , 63–69. [CrossRef] 

14. Anagwu, F.I.; Skordos, A.A. Cure kinetics, glass transition advancement and chemo-rheological modelling of an epoxy vitrimer based on disulphide metathesis. _Polymer_ **2023** , _288_ , 126427. [CrossRef] 

15. De Almeida, O.; Feuillerat, L.; Fontanier, J.-C.; Schmidt, F. Determination of a degradation-induced limit for the consolidation of CF/PEEK composites using a thermo-kinetic viscosity model. _Compos. Part A Appl. Sci. Manuf._ **2022** , _158_ , 106943. [CrossRef] 

16. Stieghorst, J.; Doll, T. Rheological behavior of PDMS silicone rubber for 3D printing of medical implants. _Addit. Manuf._ **2018** , _24_ , 217–223. [CrossRef] 

17. Tziamtzi, C.K.; Chrissafis, K. Optimization of a commercial epoxy curing cycle via DSC data kinetics modelling and TTT plot construction. _Polymer_ **2021** , _230_ , 124091. [CrossRef] 

18. Hardis, R.; Jessop, J.L.P.; Peters, F.E.; Kessler, M.R. Cure kinetics characterization and monitoring of an epoxy resin using DSC, Raman spectroscopy, and DEA. _Compos. Part A Appl. Sci. Manuf._ **2013** , _49_ , 100–108. [CrossRef] 

19. Hu, Y.; Rynk, J.F.; Barcelona, J.; Bowman, C.N. Modeling diffusion-limited kinetics of thiol–ene photopolymerizations. _Macromolecules_ **2025** , _58_ , 11967–11980. [CrossRef] 

20. Zhao, L.; Hu, X. Autocatalytic curing kinetics of thermosetting polymers: A new model based on temperature dependent reaction orders. _Polymer_ **2010** , _51_ , 3814–3820. [CrossRef] 

21. Qiao, Y.; Xing, A.; Gao, C.; Yuan, P.; He, Z.; Lv, J.; Li, S.; Xue, P.; Niu, S.; Li, X. A study on cure kinetics and time-temperaturetransformation cure diagram of epoxy/cyanate ester co-curing system. _Polymer_ **2025** , _324_ , 128230. [CrossRef] 

22. Kotula, A.P.; Woodcock, J.W.; Gilman, J.W.; Holmes, G.A. A cure kinetics investigation of amine-cured epoxy by Rheo-Raman spectroscopy. _Polymer_ **2023** , _278_ , 125967. [CrossRef] 

23. Tanoue, H.; Inutsuka, M.; Yamada, N.L.; Ito, K.; Yokoyama, H. Kinetics of dynamic polymer brush formation. _Macromolecules_ **2017** , _50_ , 5549–5555. [CrossRef] 

24. Agapov, A.L.; Novikov, V.N.; Hong, T.; Fan, F.; Sokolov, A.P. Surprising temperature scaling of viscoelastic properties in polymers. _Macromolecules_ **2018** , _51_ , 4874–4881. [CrossRef] 

25. Saito, S.; Sato, S.; Arao, Y. The effect of processing/curing temperature and viscosity of epoxy resins on the flexural/tensile properties of GNP-epoxy resin nanocomposites. _Compos. Part A Appl. Sci. Manuf._ **2024** , _183_ , 108222. [CrossRef] 

26. Li, H.; Wang, Y.; Zhang, W.; Ma, R.; Zhao, X.; Liu, X.; Zhang, L.; Gao, Y. Structure, dynamics, and rheological behavior of associative polymers formed by hydrogen bonds. _Macromolecules_ **2024** , _57_ , 1106–1117. [CrossRef] 

27. Wu, J.; Haddad, T.S.; Kim, G.-M.; Mather, P.T. Rheological behavior of entangled polystyrene _−_ polyhedral oligosilsesquioxane (POSS) copolymers. _Macromolecules_ **2007** , _40_ , 544–554. [CrossRef] 

28. Kissinger, H.E. Reaction kinetics in differential thermal analysis. _Anal. Chem._ **1957** , _29_ , 1702–1706. [CrossRef] 

29. Liang, J.; Liu, L.; Qin, Z.; Zhao, X.; Li, Z.; Emmanuel, U.; Feng, J. Experimental study of curing temperature effect on mechanical performance of carbon fiber composites with application to filament winding pressure vessel design. _Polymers_ **2023** , _15_ , 982. [CrossRef] 

30. Zheng, T.; Xi, H.; Wang, Z.; Zhang, X.; Wang, Y.; Qiao, Y.; Wang, P.; Li, Q.; Li, Z.; Ji, C.; et al. The curing kinetics and mechanical properties of epoxy resin composites reinforced by PEEK microparticles. _Polym. Test._ **2020** , _91_ , 106781. [CrossRef] 

31. Blaine, R.L.; Kissinger, H.E. Homer Kissinger and the Kissinger equation. _Thermochim. Acta_ **2012** , _540_ , 1–6. [CrossRef] 

32. Kissinger, H.E. Variation of peak temperature with heating rate in differential thermal analysis. _J. Res. Natl. Bur. Stand._ **1956** , _57_ , 217–221. [CrossRef] 

33. Patel, A.; Maiorana, A.; Yue, L.; Gross, R.A.; Manas-Zloczower, I. Curing kinetics of biobased epoxies for tailored applications. _Macromolecules_ **2016** , _49_ , 5315–5324. [CrossRef] 

34. Vyazovkin, S.; Burnham, A.K.; Criado, J.M.; Pérez-Maqueda, L.A.; Popescu, C.; Sbirrazzuoli, N. ICTAC Kinetics Committee recommendations for performing kinetic computations on thermal analysis data. _Thermochim. Acta_ **2011** , _520_ , 1–19. [CrossRef] 

35. Ozawa, T. Estimation of activation energy by isoconversion methods. _Thermochim. Acta_ **1992** , _203_ , 159–165. [CrossRef] 

36. Starink, M.J. The determination of activation energy from linear heating rate experiments: A comparison of the accuracy of isoconversion methods. _Thermochim. Acta_ **2003** , _404_ , 163–176. [CrossRef] 

37. Crane, L.W.; Dynes, P.J.; Kaelble, D.H. Analysis of curing kinetics in polymer composites. _J. Polym. Sci. Polym. Lett. Ed._ **1973** , _11_ , 533–540. [CrossRef] 

https://doi.org/10.3390/molecules31040640 

_Molecules_ **2026** , _31_ , 640 

14 of 14 

38. Ding, J.; Peng, W.; Luo, T.; Yu, H. Study on the curing reaction kinetics of a novel epoxy system. _RSC Adv._ **2017** , _7_ , 6981–6987. [CrossRef] 

39. Málek, J. Kinetic analysis of crystallization processes in amorphous materials. _Thermochim. Acta_ **2000** , _355_ , 239–253. [CrossRef] 

40. Peng, J.; Wang, L.; Heng, Z.; Chen, F.; Tian, J.; Xu, R.; Zou, H.; Chen, Y.; Liang, M. Fabricating epoxy vitrimer with excellent mechanical and dynamic exchange properties via network topology design. _Polymer_ **2024** , _310_ , 127487. [CrossRef] 

41. Málek, J. The kinetic analysis of non-isothermal data. _Thermochim. Acta_ **1992** , _200_ , 257–269. [CrossRef] 

42. Senum, G.I.; Yang, R.T. Rational approximations of the integral of the Arrhenius function. _J. Therm. Anal._ **1977** , _11_ , 445–447. [CrossRef] 

43. Zhan, C.; Yang, R.; Chen, B.; Fan, Y.; Liu, Y.; Hu, T.; Yang, J. Material optimization and curing characterization of cold-mix epoxy asphalt: Towards asphalt overlays for airport runways. _Polymers_ **2025** , _17_ , 2038. [CrossRef] 

**Disclaimer/Publisher’s Note:** The statements, opinions and data contained in all publications are solely those of the individual author(s) and contributor(s) and not of MDPI and/or the editor(s). MDPI and/or the editor(s) disclaim responsibility for any injury to people or property resulting from any ideas, methods, instructions or products referred to in the content. 

https://doi.org/10.3390/molecules31040640 

