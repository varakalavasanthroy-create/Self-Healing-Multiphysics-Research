function report = verifyThreeRegionLimits(cfg, options)
%VERIFYTHREEREGIONLIMITS Verify the three-region solution against its limits.
%   REPORT = VERIFYTHREEREGIONLIMITS(CFG) runs the six independent checks that
%   establish the exact solution is correct:
%
%     1 Goodier cavity limit    shell and core moduli driven to zero must
%                               reproduce a traction-free spherical cavity,
%                               so C2 tends to zero
%     2 homogeneous limit       shell and core given the matrix properties must
%                               leave the field undisturbed, so C2 equals the
%                               remote deviatoric amplitude and C0 equals the
%                               remote mean stress
%     3 liquid-core limit       an elastic core whose shear modulus tends to
%                               zero must converge on the liquid-core solution
%     4 traction continuity     sigma_rr and sigma_rtheta continuous across both
%                               interfaces
%     5 displacement continuity u_r and u_theta continuous at the outer interface
%     6 Legendre reconstruction sigma_rr on the outer surface must equal
%                               C0 + C2*P2(cos theta) to machine precision
    arguments
        cfg (1,1) ProjectConfig = ProjectConfig()
        options.Tolerance (1,1) double {mustBePositive} = 1e-10
        options.SoftFactor (1,1) double {mustBePositive} = 1e-8
    end
    state = crackTipStressState(cfg);
    S = state.deviatoricAmplitude;
    sigmaM = state.sigmaM;

    % --- 1  Goodier cavity limit --------------------------------------------
    cavityCfg = cfg;
    cavityCfg.shellE = cfg.matrixE*options.SoftFactor;
    cavityCfg.coreBulkModulus = cfg.matrixE*options.SoftFactor;
    cavityCfg = validate(cavityCfg);
    cavityThreeRegion = solveThreeRegionDeviatoric(S, cavityCfg);
    cavityHydrostatic = solveThreeRegionHydrostatic(sigmaM, cavityCfg);
    exactCavity = solveGoodierCavity(S, sigmaM, cfg);
    report.cavityC2 = cavityThreeRegion.C2;
    report.cavityC2Error = abs(cavityThreeRegion.C2 - exactCavity.C2)/abs(S);
    report.cavityC0Error = abs(cavityHydrostatic.C0 - exactCavity.C0)/abs(sigmaM);
    report.cavityPass = report.cavityC2Error < 1e-6 && report.cavityC0Error < 1e-6;

    % --- 2  homogeneous limit -----------------------------------------------
    homogeneousCfg = cfg;
    homogeneousCfg.shellE = cfg.matrixE;
    homogeneousCfg.shellNu = cfg.matrixNu;
    homogeneousCfg = validate(homogeneousCfg);
    [matrixBulk, ~] = elasticToBulkShear(cfg.matrixE, cfg.matrixNu);
    homogeneousDeviatoric = solveThreeRegionDeviatoric(S, homogeneousCfg, ...
        Core="elastic", CoreE=cfg.matrixE, CoreNu=cfg.matrixNu);
    homogeneousHydrostatic = solveThreeRegionHydrostatic(sigmaM, homogeneousCfg, ...
        CoreBulkModulus=matrixBulk);
    report.homogeneousC2Error = abs(homogeneousDeviatoric.C2 - S)/abs(S);
    report.homogeneousC0Error = abs(homogeneousHydrostatic.C0 - sigmaM)/abs(sigmaM);
    report.homogeneousPass = report.homogeneousC2Error < options.Tolerance && ...
        report.homogeneousC0Error < options.Tolerance;

    % --- 3  liquid-core limit ------------------------------------------------
    liquid = solveThreeRegionDeviatoric(S, cfg, Core="liquid");
    softCore = solveThreeRegionDeviatoric(S, cfg, Core="elastic", ...
        CoreE=cfg.shellE*options.SoftFactor, CoreNu=0.45);
    report.liquidLimitError = abs(softCore.C2 - liquid.C2)/abs(liquid.C2);
    report.liquidLimitPass = report.liquidLimitError < 1e-5;

    % --- 4 and 5  continuity residuals --------------------------------------
    report.tractionResidualInner = liquid.tractionResidualInnerNormal;
    report.tractionResidualInnerShear = liquid.tractionResidualInnerShear;
    report.tractionResidualOuter = liquid.tractionResidualOuterNormal;
    report.tractionResidualOuterShear = liquid.tractionResidualOuterShear;
    report.displacementResidualRadial = liquid.displacementResidualOuterRadial;
    report.displacementResidualTangential = liquid.displacementResidualOuterTangential;
    report.continuityResidual = liquid.maxResidual;
    report.continuityPass = liquid.maxResidual < 1e-12;

    % --- 6  Legendre reconstruction on the outer surface ---------------------
    hydrostatic = solveThreeRegionHydrostatic(sigmaM, cfg);
    theta = linspace(0, pi, 361);
    field = threeRegionStressField(liquid, hydrostatic, cfg.capsuleOuterRadius, ...
        theta, "matrix");
    legendreP2 = (3*cos(theta).^2 - 1)/2;
    reconstruction = hydrostatic.C0 + liquid.C2*legendreP2;
    report.legendreResidual = max(abs(field.sigmaRR(:)' - reconstruction))/ ...
        max(abs(reconstruction));
    report.legendrePass = report.legendreResidual < 1e-12;

    report.allPass = report.cavityPass && report.homogeneousPass && ...
        report.liquidLimitPass && report.continuityPass && report.legendrePass;

    check = ["Goodier cavity limit"; "homogeneous limit"; "liquid-core limit"; ...
        "traction and displacement continuity"; "Legendre reconstruction"];
    residual = [max(report.cavityC2Error, report.cavityC0Error); ...
        max(report.homogeneousC2Error, report.homogeneousC0Error); ...
        report.liquidLimitError; report.continuityResidual; report.legendreResidual];
    passed = [report.cavityPass; report.homogeneousPass; report.liquidLimitPass; ...
        report.continuityPass; report.legendrePass];
    report.summary = table(check, residual, passed);
end
