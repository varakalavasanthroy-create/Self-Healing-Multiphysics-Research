function response = uncertaintyQuantityOfInterest(x, register, cfg)
%UNCERTAINTYQUANTITYOFINTEREST The responses propagated through the model.
%   RESPONSE = UNCERTAINTYQUANTITYOFINTEREST(X, REGISTER, CFG) maps one sample
%   of the uncertain parameters onto three responses:
%
%     1  rupture probability      Weibull, with the size effect applied
%     2  fill length over D       finite-reservoir transport extent
%     3  shell stress in MPa      peak principal stress in the PMMA shell
%
%   X is one row of parameter values in the order given by REGISTER.name.
%
%   Why this is its own function. The uncertainty propagation, the Morris
%   screening, the Sobol decomposition and the parallel validation must all
%   evaluate precisely the same mapping; if any of them carried its own copy,
%   the copies would eventually disagree and the variance attributed to a
%   parameter would silently stop matching the model being reported. Extracting
%   it also makes it callable inside a PARFOR body, which a local function of
%   another file is not.
%
%   The physics path is unchanged from the original implementation: the exact
%   scale-invariance reduction supplies the shell stress, WEIBULLSIZEEFFECT and
%   WEIBULLFAILURE supply the rupture probability, and TRANSPORTMODEL supplies
%   the fill length through its closed form.
    arguments
        x (1,:) double
        register table
        cfg (1,1) ProjectConfig
    end
    local = cfg;
    values = struct();
    for i = 1:height(register)
        values.(register.name(i)) = x(i);
    end
    local.shellThickness = values.shellThickness;
    local.capsuleDiameter = values.capsuleDiameter;
    local.shellE = values.shellE;
    local.crackApertureScale = values.crackApertureScale;
    local.fluidViscosity = values.fluidViscosity;
    local.fluidSurfaceTension = values.fluidSurfaceTension;
    local.fluidContactAngleDeg = values.fluidContactAngleDeg;
    % Preserve sampled inputs and reject invalid geometry. The direct material
    % solver avoids interpolation-table reuse across material samples.
    guardRequire(local.shellThickness < local.capsuleOuterRadius, ...
        "uncertaintyQuantityOfInterest: invalid sampled geometry; revise joint input distribution");
    if isfield(values, "matrixE"), local.matrixE = values.matrixE; end
    local = validate(local);

    direct = crackTipShellStress(local, NTheta=181, NRadial=21);
    shellStress = direct.maxPrincipal;

    referenceVolume = cfg.shellVolume;
    stressedVolume = local.shellVolume;
    strength = weibullSizeEffect(values.shellSigma0, values.shellWeibullM, ...
        stressedVolume, referenceVolume);
    rupture = weibullFailure(shellStress, strength, values.shellWeibullM);

    aperture = local.crackApertureScale*sqrt(local.crackFrontStart);
    fraction = releaseFraction(aperture, local.capsuleDiameter);
    transport = TransportModel(local, CoreVolume=local.coreVolume*fraction);
    fillLength = lengthOfVolume(transport, transport.availableVolume) - transport.frontStart;

    response = [rupture, fillLength/local.capsuleDiameter, shellStress/1e6];
end
