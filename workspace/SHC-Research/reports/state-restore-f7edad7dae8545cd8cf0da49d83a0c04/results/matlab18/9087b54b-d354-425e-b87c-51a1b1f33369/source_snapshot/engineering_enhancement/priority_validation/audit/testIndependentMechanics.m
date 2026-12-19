function tests = testIndependentMechanics
%TESTINDEPENDENTMECHANICS Bounded independent source audit, not calibration.
% Run this ACTUAL file with runtests(fullfile(...,'audit',thisfilename)).
% Acceptance targets are declared in setupOnce before any calculations.
% This suite does not call the author's tests or use their expected results.
    tests = functiontests(localfunctions);
end

function setupOnce(t)
    audit = fileparts(mfilename('fullpath'));
    enhancement = fileparts(fileparts(audit));
    framework = fullfile(enhancement,'framework');
    corrected = fullfile(enhancement,'corrected_model');
    originalPath = path;
    t.addTeardown(@path,originalPath);
    addpath(genpath(corrected));
    addpath(framework);
    t.assertTrue(startsWith(which('ProjectConfig'),corrected,'IgnoreCase',true), ...
        'Audit must resolve ProjectConfig from corrected_model.');
    t.TestData.limit = struct('algebra',3e-11,'gradient',3e-7, ...
        'contourJ',3e-7,'volume',3e-11,'MTSangle',2e-6,'MTSamplitude',3e-10);
    t.TestData.cfg = ProjectConfig();
end

function testFivePointConstitutiveRecoveryBothPlanes(t)
    % Recover stress using displacement derivatives, a five-point stencil,
    % and 3-D Hooke law. Plane stress needs its independent epsilon_zz closure.
    E = 2.9e9;
    locations = [2.1,1.2;-1.3,2.4;.9,-2.2;-2.3,-.7]*1e-4;
    modes = [1,0,0;0,-1,0;0,0,-1;1,-.7,.6]*4.1e5;
    for nu = [-.15,.29]
        for plane = ["strain","stress"]
            mu = E/(2*(1+nu)); lambda = 2*mu*nu/(1-2*nu);
            for k = 1:size(modes,1)
                K = modes(k,:);
                for j = 1:size(locations,1)
                    p = locations(j,:); h = norm(p)*2e-4;
                    gradient = zeros(3);
                    for d = 1:2
                        delta = zeros(1,2); delta(d) = h;
                        gradient(:,d) = derivativeU(p,delta,K,E,nu,plane,h);
                    end
                    strain = (gradient+gradient.')/2;
                    if plane == "stress"
                        strain(3,3) = -nu/(1-nu)*(strain(1,1)+strain(2,2));
                    end
                    expected = 2*mu*strain+lambda*trace(strain)*eye(3);
                    f = pointField(p,K,E,nu,plane);
                    relative(t,expected,f.stress,t.TestData.limit.gradient);
                    relative(t,strain,f.strain,t.TestData.limit.gradient);
                    W = .5*sum(expected.*strain,'all');
                    t.verifyEqual(f.energyDensity,W,'RelTol',t.TestData.limit.gradient);
                end
            end
        end
    end
end

function value = derivativeU(p,delta,K,E,nu,plane,h)
    a = pointField(p-2*delta,K,E,nu,plane);
    b = pointField(p-delta,K,E,nu,plane);
    c = pointField(p+delta,K,E,nu,plane);
    d = pointField(p+2*delta,K,E,nu,plane);
    value = (a.displacement-8*b.displacement+8*c.displacement-d.displacement)/(12*h);
end

function f = pointField(p,K,E,nu,plane)
    f = shm.mechanics.mixedModeField(K,hypot(p(:,1),p(:,2)), ...
        atan2(p(:,2),p(:,1)),E,nu,plane);
end

function testActualFieldCircularJIntegral(t)
    % This integrates the actual returned fields around a circle; it does
    % not substitute the closed-form crack-closure integrand used in testMechanics.
    E = 3.1e9; nu = .28; mu = E/(2*(1+nu));
    Kfamilies = [1,0,0;0,-1,0;0,0,.8;1,-.7,-.4]*3.6e5;
    n = 720; theta = -pi+((0:n-1)+.5)*(2*pi/n);
    for plane = ["strain","stress"]
        Ep = E; if plane == "strain", Ep = E/(1-nu^2); end
        for radius = [1.1e-4,7.3e-4]
            p = radius*[cos(theta).',sin(theta).']; h = radius*1e-4;
            for k = 1:size(Kfamilies,1)
                K = Kfamilies(k,:); f = pointField(p,K,E,nu,plane);
                dx = derivativeU(p,repmat([h,0],n,1),K,E,nu,plane,h);
                normal = [cos(theta);sin(theta);zeros(1,n)];
                traction = zeros(3,n);
                for j = 1:n, traction(:,j) = f.stress(:,:,j)*normal(:,j); end
                W = zeros(1,n);
                for j = 1:n
                    s = f.stress(:,:,j);
                    % Compliance invariant, independently of field.energyDensity.
                    W(j) = ((1+nu)*sum(s.^2,'all')-nu*trace(s)^2)/(2*E);
                end
                J = radius*(2*pi/n)*sum(W.*cos(theta)-sum(traction.*dx,1));
                expected = (K(1)^2+K(2)^2)/Ep+K(3)^2/(2*mu);
                t.verifyEqual(J,expected,'RelTol',t.TestData.limit.contourJ);
            end
        end
    end
end

function testFaceJumpsSeparateApertureAndSigns(t)
    E = 3.2e9; nu = .31; mu = E/(2*(1+nu)); ell = [2,7,13]*1e-5;
    K = [.22,-.36,-.17]*1e6;
    for plane = ["strain","stress"]
        Ep = E; if plane == "strain", Ep = E/(1-nu^2); end
        f = shm.mechanics.faceJumps(K,ell,E,nu,plane);
        expected = [8*K(2)/Ep;8*K(1)/Ep;4*K(3)/mu]*sqrt(ell/(2*pi));
        relative(t,f.jump,expected,t.TestData.limit.algebra);
        g = shm.mechanics.faceJumps([0,K(2),K(3)],ell,E,nu,plane);
        t.verifyEqual(g.opening,zeros(size(ell)),'AbsTol',1e-20);
        t.verifyFalse(g.hydraulicAccessFromSmoothLEFM);
        closed = shm.mechanics.faceJumps([-K(1),0,0],ell,E,nu,plane);
        t.verifyTrue(closed.contactRequired);
        t.verifyTrue(all(closed.opening<0));
    end
end

function testMTSFromTangentialProjectionOfActualTensor(t)
    % Independently find the tensile maximum of e_theta' sigma e_theta.
    % r=1/(2*pi) sets the Williams stress prefactor to one.
    loads = [1,.85,0;1,-2,0;0,-1,0;1,1e-6,0]*2e5;
    angles = linspace(-pi,pi,721);
    for k = 1:size(loads,1)
        K = loads(k,:);
        values = tangential(K,angles);
        [~,idx] = max(values); lo = angles(max(1,idx-1)); hi = angles(min(numel(angles),idx+1));
        [theta,negativePeak] = fminbnd(@(a)-tangential(K,a),lo,hi, ...
            optimset('TolX',1e-12,'Display','off'));
        f = shm.mechanics.mixedModeFractureCriterion(K,3.1e9,.28);
        t.verifyEqual(f.MTS2D.Kt,-negativePeak,'RelTol',t.TestData.limit.MTSamplitude);
        t.verifyEqual(f.MTS2D.theta,theta,'AbsTol',t.TestData.limit.MTSangle);
    end
end

function values = tangential(K,angles)
    f = shm.mechanics.mixedModeField(K,1/(2*pi),angles,3.1e9,.28);
    values = zeros(size(angles));
    for j = 1:numel(angles)
        direction = [-sin(angles(j));cos(angles(j));0];
        values(j) = direction.'*f.stress(:,:,j)*direction;
    end
end

function testModeIIILimitsAndUndecidedPropagation(t)
    f = shm.mechanics.mixedModeFractureCriterion([0,0,2e5],3.1e9,.28,"strain",MTSCritical=1);
    t.verifyGreaterThan(f.G,0); t.verifyFalse(f.MTS2D.applicable);
    t.verifyTrue(isnan(f.MTS2D.initiates)); t.verifyTrue(isnan(f.initiates));
    t.verifyTrue(isnan(f.psiII));
    f = shm.mechanics.mixedModeFractureCriterion([-2e5,3e5,0],3.1e9,.28,"strain",Gc=1,MTSCritical=1);
    t.verifyFalse(f.openFaceAdmissible); t.verifyTrue(isnan(f.initiates));
    t.verifyFalse(f.MTS2D.applicable);
    zero = shm.mechanics.mixedModeFractureCriterion([0,0,0],3.1e9,.28);
    t.verifyEqual(zero.G,0); t.verifyTrue(all(isnan(zero.energyFractions)));
    t.verifyTrue(isnan(zero.psiII)&&isnan(zero.psiIII));
end

function testEnergyFiniteScaleAdversary(t)
    % Accepted finite inputs must not overflow intermediate K^2 or Eprime*G
    % when every requested final value is representable in double precision.
    E = 1e200; nu = .25; K = [1,-.5,.25]*1e160;
    f = shm.mechanics.mixedModeFractureCriterion(K,E,nu);
    scaledG = [(K(1)/sqrt(E/(1-nu^2)))^2, ...
        (K(2)/sqrt(E/(1-nu^2)))^2,(K(3)/sqrt(E/(1+nu)))^2];
    expectedK = hypot(hypot(K(1),K(2)),K(3)/sqrt(1-nu));
    t.verifyEqual(f.G,sum(scaledG),'RelTol',t.TestData.limit.algebra);
    t.verifyEqual(f.energyFractions,scaledG/sum(scaledG),'RelTol',t.TestData.limit.algebra);
    t.verifyEqual(f.Kenergy,expectedK,'RelTol',t.TestData.limit.algebra);
end

function testHydrostaticScalarEliminationClosedForm(t)
    % Eliminate the four interface unknowns analytically. This reference
    % does not call the original hydrostatic solver or inspect its output.
    cfg = t.TestData.cfg; a = cfg.capsuleInnerRadius; b = cfg.capsuleOuterRadius;
    directions = [1,2,3;-2,4,1;0,0,1;0,0,-1];
    directions = directions./vecnorm(directions,2,2);
    radii = [a,(a+b)/2,b];
    Ks = cfg.shellE/(3*(1-2*cfg.shellNu)); Gs = cfg.shellE/(2*(1+cfg.shellNu));
    Km = cfg.matrixE/(3*(1-2*cfg.matrixNu)); Gm = cfg.matrixE/(2*(1+cfg.matrixNu));
    for Kc = [2e8,1.5e9,7e9]
        cfg.coreBulkModulus = Kc;
        eta = 3*(Ks-Kc)/(4*Gs+3*Kc);
        for q = [-2.3e6,1.7e6]
            As = q*(1+4*Gm/(3*Km))/(3*Ks+4*Gm+4*(Gm-Gs)*eta*(a/b)^3);
            B = eta*As*a^3; pressure = -3*Kc*As*(1+eta);
            for r = radii
                p = r*directions;
                f = shm.mechanics.threeRegionCapsule(q*eye(3),p,cfg);
                for j = 1:size(p,1)
                    n = directions(j,:).';
                    ref = (3*Ks*As+2*Gs*B/r^3)*eye(3)-6*Gs*B/r^3*(n*n.');
                    relative(t,f.stress(:,:,j),ref,t.TestData.limit.algebra);
                end
                relative(t,f.displacement,(As*r+B/r^2)*directions.',t.TestData.limit.algebra);
                t.verifyEqual(f.corePressure,pressure,'RelTol',t.TestData.limit.algebra);
            end
        end
    end
end

function testLiquidVolumeFromPhysicalSurfaceDisplacement(t)
    % Directly integrate u.n on the inner sphere, rather than use the solver's
    % hydrostaticVolumeStrain diagnostic. Midpoint azimuth, Gauss polar angles.
    cfg = t.TestData.cfg; a = cfg.capsuleInnerRadius; b = cfg.capsuleOuterRadius;
    q = shm.mechanics.shellQuadrature(a,b,1,10,24);
    n = q.points./vecnorm(q.points,2,2);
    angularWeight = q.weights/sum(q.weights)*4*pi;
    hydro = 1.2e6*eye(3); dev = [1,2,-.7;2,-3,1.1;-.7,1.1,2]*1e6;
    pure = shm.mechanics.threeRegionCapsule(dev,a*n,cfg);
    mixed = shm.mechanics.threeRegionCapsule(hydro+dev,a*n,cfg);
    onlyHydro = shm.mechanics.threeRegionCapsule(hydro,a*n,cfg);
    t.verifyEqual(pure.corePressure,0,'AbsTol',1e-8);
    t.verifyEqual(mixed.corePressure,onlyHydro.corePressure,'RelTol',t.TestData.limit.algebra);
    for f = {pure,mixed}
        field = f{1};
        volumeChange = a^2*sum(angularWeight.*sum(field.displacement.'.*n,2));
        volumeStrain = volumeChange/(4*pi*a^3/3);
        t.verifyEqual(volumeStrain,-field.corePressure/cfg.coreBulkModulus,'AbsTol',1e-12);
        referenceTraction = -field.corePressure*n.';
        t.verifyLessThan(norm(field.inner.traction-referenceTraction,'fro')/norm(dev,'fro'),1e-10);
        t.verifyLessThan(norm(field.outer.traction-field.outer.matrixTraction,'fro')/norm(dev,'fro'),1e-10);
    end
end

function testAxisPolesPhiRotationAndRepeatedRemoteEigenvalues(t)
    cfg = t.TestData.cfg; r = (cfg.capsuleInnerRadius+cfg.capsuleOuterRadius)/2;
    % Cyclic coordinate permutation visits every polar axis; repeated remote
    % eigenvalues must not make the answer depend on the eigenspace basis.
    Q = [0,1,0;0,0,1;1,0,0];
    p = r*[0,0,1;0,0,-1;1e-9,0,sqrt(1-1e-18);0,1,0;1,1,1]/sqrt(3);
    p = r*p./vecnorm(p,2,2);
    loads = cat(3,1e6*(3*[1;2;3]*[1,2,3]/14-eye(3)),1e6*diag([-1,-1,2]));
    for k = 1:size(loads,3)
        Sigma = loads(:,:,k);
        f = shm.mechanics.threeRegionCapsule(Sigma,p,cfg,Interfaces=false);
        g = shm.mechanics.threeRegionCapsule(Q*Sigma*Q.',p*Q.',cfg,Interfaces=false);
        for j = 1:size(p,1)
            relative(t,g.stress(:,:,j),Q*f.stress(:,:,j)*Q.',t.TestData.limit.algebra);
        end
        relative(t,g.displacement,Q*f.displacement,t.TestData.limit.algebra);
    end
    % Distinct azimuths at a shared polar angle need a genuinely 3-D field.
    phi = [0,pi/4,pi/2,3*pi/4]; theta = pi/3;
    ring = r*[sin(theta)*cos(phi);sin(theta)*sin(phi);cos(theta)*ones(size(phi))].';
    shear = [0,1,0;1,0,0;0,0,0]*1e6;
    h = shm.mechanics.threeRegionCapsule(shear,ring,cfg,Interfaces=false);
    t.verifyGreaterThan(max(h.maxPrincipal)-min(h.maxPrincipal),1e-5*norm(shear,'fro'));
end

function testQuadratureAngularMomentsAndGeometrySimilarity(t)
    cfg = t.TestData.cfg; a = cfg.capsuleInnerRadius; b = cfg.capsuleOuterRadius;
    q = shm.mechanics.shellQuadrature(a,b,3,8,16);
    volume = 4*pi/3*(b-a)*(b*b+a*b+a*a);
    n = q.points./vecnorm(q.points,2,2);
    t.verifyEqual(sum(q.weights),volume,'RelTol',t.TestData.limit.volume);
    t.verifyEqual(sum(q.weights.*n(:,3).^2),volume/3,'RelTol',t.TestData.limit.volume);
    t.verifyEqual(sum(q.weights.*n(:,1).^4),volume/5,'RelTol',t.TestData.limit.volume);
    t.verifyEqual(sum(q.weights.*n(:,1).^2.*n(:,2).^2),volume/15,'RelTol',t.TestData.limit.volume);
    % Scale every length; elastic stress is invariant, displacement scales L,
    % and the same reference-volume Weibull hazard scales L^3.
    scale = 3.7; scaled = cfg;
    scaled.capsuleDiameter = scale*cfg.capsuleDiameter;
    scaled.shellThickness = scale*cfg.shellThickness;
    Sigma = [2,1,-.5;1,-1,.3;-.5,.3,1]*1e6;
    f = shm.mechanics.threeRegionCapsule(Sigma,q.points,cfg,Interfaces=false);
    g = shm.mechanics.threeRegionCapsule(Sigma,scale*q.points,scaled,Interfaces=false);
    relative(t,g.stress,f.stress,t.TestData.limit.algebra);
    relative(t,g.displacement,scale*f.displacement,t.TestData.limit.algebra);
    H1 = shm.damage.volumetricWeibull(f.stress,q.weights,2e7,3.2,volume);
    H2 = shm.damage.volumetricWeibull(g.stress,scale^3*q.weights,2e7,3.2,volume);
    t.verifyEqual(H2.hazard,scale^3*H1.hazard,'RelTol',t.TestData.limit.algebra);
end

function testHazardReferenceVolumeAndPartitionIndependence(t)
    stress = [-3,0,2,8,11]*1e6; weights = [1,2,3,4,5]*1e-17;
    sigma = 6e6; m = 3.4; V0 = 2e-16;
    base = shm.damage.volumetricWeibull(stress,weights,sigma,m,V0);
    exact = sum(weights.*(max(stress,0)/sigma).^m)/V0;
    t.verifyEqual(base.hazard,exact,'RelTol',t.TestData.limit.algebra);
    split = shm.damage.volumetricWeibull(repelem(stress,3),repelem(weights/3,3),sigma,m,V0);
    t.verifyEqual(split.hazard,base.hazard,'RelTol',t.TestData.limit.algebra);
    c = 7.4;
    rebase = shm.damage.volumetricWeibull(stress,weights,sigma*c^(-1/m),m,c*V0);
    t.verifyEqual(rebase.hazard,base.hazard,'RelTol',t.TestData.limit.algebra);
    loaded = shm.damage.volumetricWeibull(2*stress,weights,sigma,m,V0);
    t.verifyEqual(loaded.hazard,2^m*base.hazard,'RelTol',t.TestData.limit.algebra);
    ignored = shm.damage.volumetricWeibull([stress,realmax],[weights,0],sigma,m,V0);
    t.verifyEqual(ignored.hazard,base.hazard,'RelTol',t.TestData.limit.algebra);
    tiny = shm.damage.volumetricWeibull(1,1,1e4,4,1);
    t.verifyGreaterThan(tiny.probability,0);
    t.verifyEqual(tiny.probability,1e-16,'RelTol',1e-13);
end

function testHazardInfiniteLogTermsSaturateWithoutNaN(t)
    high = shm.damage.volumetricWeibull(10,1,1,1e308,1);
    t.verifyEqual(high.hazard,Inf); t.verifyEqual(high.probability,1);
    low = shm.damage.volumetricWeibull(.1,1,1,1e308,1);
    t.verifyEqual(low.hazard,0); t.verifyEqual(low.probability,0);
    combined = shm.damage.volumetricWeibull([.1,1,10],[1,1,1],1,1e308,1);
    t.verifyEqual(combined.hazard,Inf); t.verifyEqual(combined.probability,1);
    ordinary = shm.damage.volumetricWeibull(1e10,1,1,100,1);
    t.verifyEqual(ordinary.hazard,Inf); t.verifyEqual(ordinary.probability,1);
end

function testInverseProbabilityAndIndependentFailureThresholds(t)
    % Uniform-material limit provides three known principal stresses. Invert
    % the weakest-link law at a chosen probability without fitting anything.
    cfg = t.TestData.cfg; E = cfg.matrixE; nu = cfg.matrixNu;
    cfg.shellE = E; cfg.shellNu = nu;
    q = 2.1e6; Sigma = diag([q,0,-.4*q]);
    grid = shm.mechanics.shellQuadrature(cfg.capsuleInnerRadius,cfg.capsuleOuterRadius,2,4,8);
    f = shm.mechanics.threeRegionCapsule(Sigma,grid.points,cfg, ...
        Core="elastic",CoreE=E,CoreNu=nu,Interfaces=false);
    known = struct('tensileStrength',q,'shearStrength',.7*q, ...
        'tensileStrain',q*(1+.4*nu)/E);
    lower = known; upper = known; names = fieldnames(known);
    for j = 1:numel(names)
        lower.(names{j}) = known.(names{j})*(1-1e-8);
        upper.(names{j}) = known.(names{j})*(1+1e-8);
    end
    yes = shm.damage.capsuleRupture(f,lower); no = shm.damage.capsuleRupture(f,upper);
    t.verifyTrue(yes.rankine&&yes.maximumShear&&yes.principalStrain);
    t.verifyFalse(no.rankine||no.maximumShear||no.principalStrain);
    probability = .73; H = -log1p(-probability); m = 4.7; V0 = 2.3*grid.volume;
    sigma0 = q*(grid.volume/(V0*H))^(1/m);
    w = struct('weights',grid.weights,'m',m,'V0',V0,'sigma0',sigma0);
    result = shm.damage.capsuleRupture(f,struct('Weibull',w));
    t.verifyEqual(result.hazard,H,'RelTol',t.TestData.limit.algebra);
    t.verifyEqual(result.probability,probability,'AbsTol',t.TestData.limit.algebra);
    t.verifyFalse(result.criterionCalibrated);
end

function testPrincipalStrainCanTriggerUnderUniaxialCompression(t)
    cfg = t.TestData.cfg; E = cfg.matrixE; nu = cfg.matrixNu;
    cfg.shellE = E; cfg.shellNu = nu; s = 1.9e6;
    points = cfg.capsuleOuterRadius*[1,0,0;0,1,0;0,0,1];
    f = shm.mechanics.threeRegionCapsule(diag([-s,0,0]),points,cfg, ...
        Core="elastic",CoreE=E,CoreNu=nu);
    % Lateral Poisson expansion supplies positive principal strain even though
    % the largest stress is zero. This is a different uncalibrated hypothesis.
    t.verifyEqual(f.peakPrincipalStrain,nu*s/E*ones(1,3),'RelTol',t.TestData.limit.algebra);
    for j = 1:size(points,1)
        eigenstrain = ((1+nu)*f.principals(:,j)-nu*sum(f.principals(:,j)))/E;
        t.verifyEqual(f.peakPrincipalStrain(j),max(eigenstrain),'RelTol',t.TestData.limit.algebra);
    end
    decision = shm.damage.capsuleRupture(f,struct('tensileStrength',s,'tensileStrain',.5*nu*s/E));
    t.verifyFalse(decision.rankine); t.verifyTrue(decision.principalStrain);
    t.verifyFalse(decision.criterionCalibrated);
end

function testBoundaryExtremaMustBeSampledSeparately(t)
    cfg = t.TestData.cfg; a = cfg.capsuleInnerRadius; b = cfg.capsuleOuterRadius;
    q = 1.7e6; grid = shm.mechanics.shellQuadrature(a,b,3,6,12);
    inside = shm.mechanics.threeRegionCapsule(q*eye(3),grid.points,cfg,Interfaces=false);
    boundary = shm.mechanics.threeRegionCapsule(q*eye(3),[a,0,0;b,0,0],cfg,Interfaces=false);
    Ks = cfg.shellE/(3*(1-2*cfg.shellNu)); Gs = cfg.shellE/(2*(1+cfg.shellNu));
    Km = cfg.matrixE/(3*(1-2*cfg.matrixNu)); Gm = cfg.matrixE/(2*(1+cfg.matrixNu));
    eta = 3*(Ks-cfg.coreBulkModulus)/(4*Gs+3*cfg.coreBulkModulus);
    As = q*(1+4*Gm/(3*Km))/(3*Ks+4*Gm+4*(Gm-Gs)*eta*(a/b)^3);
    exactPeak = 3*Ks*As+2*Gs*eta*As;
    t.verifyEqual(boundary.peakTensile,exactPeak,'RelTol',t.TestData.limit.algebra);
    t.verifyGreaterThan(boundary.peakTensile,inside.peakTensile);
    % A threshold between these two produces opposite decisions: sampling
    % a volume quadrature alone cannot certify deterministic shell failure.
    threshold = (boundary.peakTensile+inside.peakTensile)/2;
    i = shm.damage.capsuleRupture(inside,struct('tensileStrength',threshold));
    s = shm.damage.capsuleRupture(boundary,struct('tensileStrength',threshold));
    t.verifyFalse(i.rankine); t.verifyTrue(s.rankine);
end

function testZeroLoadAndPureShearNullRoundoff(t)
    cfg = t.TestData.cfg; a = cfg.capsuleInnerRadius;
    directions = [1,0,0;0,1,0;0,0,1;1,2,3];
    p = a*directions./vecnorm(directions,2,2);
    z = shm.mechanics.threeRegionCapsule(zeros(3),p,cfg);
    t.verifyEqual(z.stress,zeros(size(z.stress))); t.verifyEqual(z.displacement,zeros(size(z.displacement)));
    t.verifyEqual(z.inner.tractionResidual,0); t.verifyEqual(z.outer.tractionResidual,0);
    for amplitude = [1e-70,1,1e70]
        Sigma = amplitude*[0,1,0;1,0,0;0,0,0];
        f = shm.mechanics.threeRegionCapsule(Sigma,a*[1,0,0;1,0,eps],cfg,Interfaces=false);
        for j = 1:2
            t.verifyEqual(f.stress(:,:,j),f.stress(:,:,j).','AbsTol',0);
            t.verifyLessThan(norm(f.stress(:,:,j),'fro')/norm(Sigma,'fro'),1e-10);
        end
    end
end

function relative(t,actual,expected,tolerance)
    denominator = max(norm(expected(:)),realmin);
    t.verifyLessThanOrEqual(norm(actual(:)-expected(:))/denominator,tolerance);
end
