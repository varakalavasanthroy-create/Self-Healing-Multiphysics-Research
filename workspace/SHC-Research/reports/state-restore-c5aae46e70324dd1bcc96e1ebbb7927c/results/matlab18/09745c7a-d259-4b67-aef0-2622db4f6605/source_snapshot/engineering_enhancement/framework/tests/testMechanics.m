function tests = testMechanics
%TESTMECHANICS Independent mechanics and damage verification, no calibration.
% Numerical tolerances are verification targets chosen before execution.
    tests=functiontests(localfunctions);
end

function setupOnce(t)
    framework=fileparts(fileparts(mfilename('fullpath')));
    old=path; t.addTeardown(@path,old);
    addpath(framework);
    addpath(genpath(fullfile(fileparts(framework),'corrected_model')));
end

function testAheadNormalizationAndSigns(t)
    K=[.4,-.2,.3]*1e6; r=[1e-4,4e-4]; E=3.4e9; nu=.35;
    f=shm.mechanics.mixedModeField(K,r,0,E,nu);
    ref=[K(1),K(2),0;K(2),K(1),K(3);0,K(3),2*nu*K(1)]/sqrt(2*pi*r(1));
    t.verifyEqual(f.stress(:,:,1),ref,'RelTol',1e-13);
    t.verifyEqual(f.stress(:,:,2),ref/2,'RelTol',1e-13);
    g=shm.mechanics.mixedModeField(-K,r,0,E,nu);
    t.verifyEqual(g.stress,-f.stress,'AbsTol',1e-7);
    t.verifyEqual(g.displacement,-f.displacement,'AbsTol',1e-18);
end

function testOriginalModeIFieldParity(t)
    E=3.4e9; nu=.35; mu=E/(2*(1+nu));
    r=[1e-4,2e-4,3e-4]; theta=[-.7,.2,1.4]; KI=.42e6;
    for plane=["strain","stress"]
        f=shm.mechanics.mixedModeField([KI,0,0],r,theta,E,nu,plane);
        old=williamsCrackField(KI,r,theta,nu,Condition="plane "+plane,ShearModulus=mu);
        t.verifyEqual(reshape(f.stress(1,1,:),1,[]),old.sigmaXX,'RelTol',1e-13);
        t.verifyEqual(reshape(f.stress(2,2,:),1,[]),old.sigmaYY,'RelTol',1e-13);
        t.verifyEqual(reshape(f.stress(1,2,:),1,[]),old.sigmaXY,'RelTol',1e-13);
        t.verifyEqual(f.displacement(1,:),old.uX,'RelTol',1e-13);
        t.verifyEqual(f.displacement(2,:),old.uY,'RelTol',1e-13);
    end
end

function testConstitutiveDifferentiationAndEquilibrium(t)
    E=3.4e9; nu=.35; mu=E/(2*(1+nu)); lam=E*nu/((1+nu)*(1-2*nu));
    points=[2.3e-4,.9e-4; -1.2e-4,2.7e-4;1.8e-4,-1.1e-4];
    for K=[.4e6,0,0;0,-.3e6,0;0,0,.2e6;.4e6,-.3e6,.2e6].'
        for j=1:size(points,1)
            p=points(j,:); h=1e-5*norm(p); grad=zeros(3); div=zeros(3,1);
            for d=1:2
                dx=zeros(1,2); dx(d)=h;
                fp=at(p+dx,K.'); fm=at(p-dx,K.');
                grad(:,d)=(fp.displacement-fm.displacement)/(2*h);
                div=div+(fp.stress(:,d)-fm.stress(:,d))/(2*h);
            end
            epsFD=(grad+grad.')/2; sigFD=2*mu*epsFD+lam*trace(epsFD)*eye(3);
            f=at(p,K.');
            t.verifyLessThan(norm(sigFD-f.stress,'fro')/norm(f.stress,'fro'),2e-8);
            t.verifyLessThan(norm(div)*norm(p)/norm(f.stress,'fro'),2e-8);
        end
    end
    function f=at(p,K)
        f=shm.mechanics.mixedModeField(K,hypot(p(1),p(2)),atan2(p(2),p(1)),E,nu);
    end
end

function testFacesJumpsAndEnergyClosure(t)
    K=[.4,-.2,.3]*1e6; E=3.4e9; nu=.35; mu=E/(2*(1+nu)); ell=[1e-4,2e-4];
    for plane=["strain","stress"]
        Ep=E; if plane=="strain", Ep=E/(1-nu^2); end
        for angle=[-pi,pi]
            f=shm.mechanics.mixedModeField(K,ell,angle,E,nu,plane);
            t.verifyLessThan(max(abs(reshape(f.stress(:,2,:),[],1))),1e-7);
        end
        j=shm.mechanics.faceJumps(K,ell,E,nu,plane);
        expected=[8*K(2)/Ep;8*K(1)/Ep;4*K(3)/mu]*sqrt(ell/(2*pi));
        t.verifyEqual(j.jump,expected,'AbsTol',1e-19);
        g=shm.mechanics.mixedModeFractureCriterion(K,E,nu,plane);
        t.verifyEqual(g.G,(K(1)^2+K(2)^2)/Ep+K(3)^2/(2*mu),'RelTol',1e-14);
        % Independent crack closure substitution x=da*sin(t)^2 removes
        % the integrable 1/sqrt(x) endpoint and gives an exact smooth integral.
        da=2e-6;
        integralG=integral(@(a)closure(a,K,Ep,mu,da),0,pi/2,'AbsTol',1e-10);
        t.verifyEqual(integralG,g.G,'RelTol',1e-10);
        t.verifyTrue(isnan(g.Gc)&&isnan(g.initiates));
    end
    pure=shm.mechanics.faceJumps([0,1e6,-1e6],ell,E,nu);
    t.verifyEqual(pure.opening,[0,0]);
end

function y=closure(angle,K,Ep,mu,da)
    % sigma_i jump_i dx /(2 da), after x=da*sin(angle)^2.
    coeff=[8*K(1)^2/Ep,8*K(2)^2/Ep,4*K(3)^2/mu];
    y=sum(coeff)/(2*pi)*cos(angle).^2; %#ok<INUSD>
end

function testMTSAndConditionalThreeDEnergy(t)
    f=shm.mechanics.mixedModeFractureCriterion([0,1e6,0],3.4e9,.35);
    t.verifyEqual(f.MTS2D.theta,-acos(1/3),'AbsTol',1e-13);
    t.verifyTrue(f.MTS2D.applicable);
    g=shm.mechanics.mixedModeFractureCriterion([.4e6,-.2e6,.3e6],3.4e9,.35,"strain", ...
        Gc=@(state) 2*state.G);
    t.verifyEqual(g.energyRatio,.5,'RelTol',1e-14);
    t.verifyFalse(g.initiates); t.verifyFalse(g.MTS2D.applicable);
    closed=shm.mechanics.mixedModeFractureCriterion([-1e6,0,0],3.4e9,.35,"strain",Gc=1);
    t.verifyTrue(isnan(closed.initiates));
end

function testPressureSolutionAndThinLimit(t)
    a=18e-6; b=20e-6; piP=4e6; poP=1e6;
    f=shm.mechanics.thickSpherePressure(a,b,[a,b],piP,poP,3e9,.3);
    t.verifyEqual(f.sigmaRR,[-piP,-poP],'RelTol',1e-13);
    equal=shm.mechanics.thickSpherePressure(a,b,[a,b],poP,poP,3e9,.3);
    t.verifyEqual(equal.sigmaRR,[-poP,-poP],'RelTol',1e-13);
    t.verifyEqual(equal.sigmaHoop,[-poP,-poP],'RelTol',1e-13);
    errors=zeros(1,3);
    for j=1:3
        h=b*[1e-2,1e-3,1e-4]; inner=b-h(j);
        exact=shm.mechanics.thickSpherePressure(inner,b,(inner+b)/2,piP,0,3e9,.3);
        errors(j)=abs(exact.sigmaHoop/exact.leadingMembrane-1);
    end
    t.verifyTrue(all(diff(errors)<0)); t.verifyLessThan(errors(end),2e-4);
end

function testQuadratureAndWeibull(t)
    a=18e-6; b=20e-6;
    q=shm.mechanics.shellQuadrature(a,b,5,12,24);
    V=4*pi*(b^3-a^3)/3;
    t.verifyEqual(sum(q.weights),V,'RelTol',2e-14);
    t.verifyEqual(sum(q.points.*q.weights,1),[0,0,0],'AbsTol',1e-32);
    w=shm.damage.volumetricWeibull(10e6*ones(size(q.weights)),q.weights,20e6,4,V);
    t.verifyEqual(w.hazard,(.5)^4,'RelTol',2e-14);
    t.verifyEqual(w.probability,-expm1(-.5^4),'RelTol',2e-14);
    compression=shm.damage.volumetricWeibull(-ones(size(q.weights)),q.weights,1,2,V);
    t.verifyEqual(compression.probability,0);
    q2=shm.mechanics.shellQuadrature(a,b*2,5,12,24);
    t.verifyNotEqual(q2.weightSum,q.weightSum);
end

function testThreeRegionOriginalModeIParity(t)
    cfg=ProjectConfig();
    old=williamsCrackField(cfg.stressIntensity,cfg.crackTipDistance,0,cfg.matrixNu);
    dev=solveThreeRegionDeviatoric(old.SZZ,cfg); hyd=solveThreeRegionHydrostatic(old.sigmaM,cfg);
    r=linspace(cfg.capsuleInnerRadius,cfg.capsuleOuterRadius,4);
    theta=linspace(0,pi,17); [rr,tt]=ndgrid(r,theta);
    points=[rr(:).*sin(tt(:)),zeros(numel(rr),1),rr(:).*cos(tt(:))];
    Sigma=diag([old.sigmaXX,old.sigmaYY,old.sigmaZZ]);
    f=shm.mechanics.threeRegionCapsule(Sigma,points,cfg,Interfaces=false);
    ref=threeRegionStressField(dev,hyd,r,theta,"shell");
    t.verifyEqual(f.maxPrincipal,ref.maxPrincipal(:).','RelTol',2e-11);
    t.verifyEqual(f.peakTensile,max(ref.maxPrincipal(:)),'RelTol',2e-11);
end

function testThreeRegionCovarianceAndShearEquality(t)
    cfg=ProjectConfig(); q=shm.mechanics.shellQuadrature(cfg.capsuleInnerRadius,cfg.capsuleOuterRadius,3,8,16);
    points=q.points;
    [Q,~]=qr([1,2,3;3,-1,2;2,3,-1]); if det(Q)<0,Q(:,1)=-Q(:,1);end
    loads=cat(3,[4,1,-2;1,-1,3;-2,3,2]*1e6,diag([-1,-1,2])*1e6,eye(3)*1e6);
    for j=1:size(loads,3)
        Sigma=loads(:,:,j);
        f=shm.mechanics.threeRegionCapsule(Sigma,points,cfg,Interfaces=false);
        g=shm.mechanics.threeRegionCapsule(Q*Sigma*Q.',points*Q.',cfg,Interfaces=false);
        err=zeros(1,size(points,1));
        for k=1:numel(err), err(k)=norm(g.stress(:,:,k)-Q*f.stress(:,:,k)*Q.','fro'); end
        t.verifyLessThan(max(err)/max(vecnorm(reshape(f.stress,9,[]))),2e-11);
        t.verifyEqual(g.displacement,Q*f.displacement,'AbsTol',2e-18);
    end
    Q=[0,0,-1;0,1,0;1,0,0];
    II=[0,1,0;1,0,0;0,0,0]*1e6; III=Q*II*Q.';
    f=shm.mechanics.threeRegionCapsule(II,points,cfg,Interfaces=false);
    g=shm.mechanics.threeRegionCapsule(III,points*Q.',cfg,Interfaces=false);
    t.verifyEqual(g.peakTensile,f.peakTensile,'RelTol',2e-11);
    wf=shm.damage.volumetricWeibull(f.stress,q.weights,100e6,4,q.volume);
    wg=shm.damage.volumetricWeibull(g.stress,q.weights,100e6,4,q.volume);
    t.verifyEqual(wf.hazard,wg.hazard,'RelTol',2e-10);
end

function testThreeRegionInterfacesAndLiquidVolume(t)
    cfg=ProjectConfig(); a=cfg.capsuleInnerRadius; b=cfg.capsuleOuterRadius;
    q=shm.mechanics.shellQuadrature(a,b,2,6,12);
    f=shm.mechanics.threeRegionCapsule([3,1,-2;1,-1,2;-2,2,4]*1e6,q.points,cfg);
    t.verifyLessThan(f.outer.tractionResidual,2e-11);
    t.verifyLessThan(f.inner.tractionResidual,2e-11);
    t.verifyLessThan(f.outer.displacementResidual,2e-11);
    t.verifyLessThan(f.inner.liquidVolumeResidual,1e-14);
end

function testHomogeneousElasticLimitAllSixLoads(t)
    cfg=ProjectConfig(); E=cfg.matrixE; nu=cfg.matrixNu;
    cfg.shellE=E; cfg.shellNu=nu;
    q=shm.mechanics.shellQuadrature(cfg.capsuleInnerRadius,cfg.capsuleOuterRadius,2,4,8);
    loads=zeros(3,3,6); loads(1,1,1)=1; loads(2,2,2)=1; loads(3,3,3)=1;
    loads(1,2,4)=1;loads(2,1,4)=1;loads(1,3,5)=1;loads(3,1,5)=1;loads(2,3,6)=1;loads(3,2,6)=1;
    for j=1:6
        Sigma=loads(:,:,j)*1e6;
        f=shm.mechanics.threeRegionCapsule(Sigma,q.points,cfg,Core="elastic",CoreE=E,CoreNu=nu);
        ref=shm.mechanics.tensorMeasures(Sigma,E,nu);
        errors=reshape(f.stress-repmat(Sigma,1,1,size(q.points,1)),9,[]);
        t.verifyLessThan(max(vecnorm(errors))/1e6,2e-11);
        t.verifyEqual(f.displacement,ref.strain*q.points.','AbsTol',2e-18);
        t.verifyLessThan(f.inner.tractionResidual,2e-11);
        t.verifyLessThan(f.inner.displacementResidual,2e-11);
    end
end

function testThreeRegionDifferentiationEquilibrium(t)
    cfg=ProjectConfig(); radius=(cfg.capsuleInnerRadius+cfg.capsuleOuterRadius)/2;
    p=radius*[.3,.5,.7]/norm([.3,.5,.7]); h=radius*1e-5;
    Sigma=[4,1,2;1,-1,3;2,3,2]*1e6;
    grad=zeros(3); div=zeros(3,1);
    for d=1:3
        delta=zeros(1,3);delta(d)=h;
        fp=shm.mechanics.threeRegionCapsule(Sigma,p+delta,cfg,Interfaces=false);
        fm=shm.mechanics.threeRegionCapsule(Sigma,p-delta,cfg,Interfaces=false);
        grad(:,d)=(fp.displacement-fm.displacement)/(2*h);
        div=div+(fp.stress(:,d)-fm.stress(:,d))/(2*h);
    end
    f=shm.mechanics.threeRegionCapsule(Sigma,p,cfg,Interfaces=false);
    epsFD=(grad+grad.')/2; E=cfg.shellE; nu=cfg.shellNu;
    sigFD=E/(1+nu)*epsFD+E*nu/((1+nu)*(1-2*nu))*trace(epsFD)*eye(3);
    t.verifyLessThan(norm(sigFD-f.stress,'fro')/norm(f.stress,'fro'),1e-7);
    t.verifyLessThan(norm(div)*radius/norm(f.stress,'fro'),1e-7);
end

function testRuptureRemainsConditional(t)
    cfg=ProjectConfig(); p=[cfg.capsuleOuterRadius,0,0];
    f=shm.mechanics.threeRegionCapsule(eye(3)*1e6,p,cfg);
    result=shm.damage.capsuleRupture(f);
    t.verifyTrue(isnan(result.probability)&&isnan(result.rankine));
    result=shm.damage.capsuleRupture(f,struct('tensileStrength',2*max(f.tensileMax)));
    t.verifyFalse(result.rankine); t.verifyFalse(result.criterionCalibrated);
    provenance=shm.damage.capsuleRupture(f,struct('calibrationEvidence',"unreviewed citation"));
    t.verifyFalse(provenance.criterionCalibrated); t.verifyTrue(provenance.calibrationEvidenceProvided);
end

function testSymmetryAtPureShearNullPoint(t)
    t.verifyError(@()shm.mechanics.tensorMeasures(eye(3),-1,.3),'shm:InvalidElasticity');
    c=ProjectConfig(); field=shm.mechanics.mixedModeField([0,.4213e6,0],c.crackTipDistance,0,c.matrixE,c.matrixNu);
    points=[c.capsuleInnerRadius,0,0;c.capsuleInnerRadius,0,eps*c.capsuleInnerRadius];
    f=shm.mechanics.threeRegionCapsule(field.stress(:,:,1),points,c,Interfaces=false);
    for j=1:2
        t.verifyEqual(f.stress(:,:,j),f.stress(:,:,j)','AbsTol',0);
        t.verifyLessThan(norm(f.stress(:,:,j),'fro'),1e-12*norm(field.stress(:,:,1),'fro'));
    end
end

function testThreeDimensionalHazardQuadratureRefinement(t)
    cfg=ProjectConfig(); a=cfg.capsuleInnerRadius; b=cfg.capsuleOuterRadius;
    Sigma=[3,1,-2;1,-1,2;-2,2,4]*1e6; levels=[2,8,16;4,16,32;8,32,64];
    H=zeros(1,3);
    for j=1:3
        q=shm.mechanics.shellQuadrature(a,b,levels(j,1),levels(j,2),levels(j,3));
        f=shm.mechanics.threeRegionCapsule(Sigma,q.points,cfg,Interfaces=false);
        w=shm.damage.volumetricWeibull(f.stress,q.weights,100e6,4,q.volume); H(j)=w.hazard;
    end
    t.verifyLessThan(abs(H(3)-H(2))/H(3),5e-3);
    t.verifyLessThan(abs(H(3)-H(2)),abs(H(2)-H(1)));
end

function testMoriTanakaLimits(t)
    E=3.4e9; nu=.35; K=E/(3*(1-2*nu)); G=E/(2*(1+nu));
    zero=shm.damage.moriTanaka(E,nu,K/2,G/2,0);
    same=shm.damage.moriTanaka(E,nu,K,G,.3);
    t.verifyEqual(zero.E,E,'RelTol',1e-14);
    t.verifyEqual(same.E,E,'RelTol',1e-14);
    soft=shm.damage.moriTanaka(E,nu,K/2,0,.1);
    t.verifyLessThan(soft.E,E); t.verifyGreaterThan(soft.shear,0);
end

function testAnisotropicObjectivityEnergyAndDissipation(t)
    E=3.4e9;nu=.35;epsTensor=[1,.3,.2;.3,-.2,.1;.2,.1,.4]*1e-3;
    dirs=[1,2,3;2,-1,1]; alpha=[1;2];
    f=shm.damage.anisotropicDamage(epsTensor,E,nu,dirs,alpha);
    [Q,~]=qr([1,2,3;3,-1,2;2,3,-1]);if det(Q)<0,Q(:,1)=-Q(:,1);end
    g=shm.damage.anisotropicDamage(Q*epsTensor*Q.',E,nu,dirs*Q.',alpha);
    t.verifyEqual(g.stress,Q*f.stress*Q.','AbsTol',2e-8);
    t.verifyEqual(g.energy,f.energy,'RelTol',1e-13);
    t.verifyGreaterThan(f.minimumStiffnessEigenvalue,0);
    t.verifyTrue(all(f.damageForces>=0));
    more=shm.damage.anisotropicDamage(epsTensor,E,nu,dirs,alpha+[.1;.1]);
    t.verifyLessThan(more.energy,f.energy);
end
