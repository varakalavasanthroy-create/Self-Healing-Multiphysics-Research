function result = threeRegionCapsule(Sigma,points,cfg,options)
%THREEREGIONCAPSULE Full tensor shell response to uniform remote stress (SI).
% Sigma symmetric 3x3 Pa in global Cartesian frame; points Nx3 m relative
% to capsule center, inside shell. cfg is preserved ProjectConfig (or any
% object satisfying those original solver properties). Reuses original
% hydrostatic and n=2 Navier interface solvers from corrected_model path.
% Arbitrary traceless loading is the sum of three rotated axisymmetric
% responses evaluated at the SAME points before stress eigenanalysis.
% Core elastic option requires explicit E,nu; liquid supports pressure only.
    arguments
        Sigma (3,3) double {mustBeFinite,mustBeReal}
        points (:,3) double {mustBeFinite,mustBeReal}
        cfg
        options.Core (1,1) string {mustBeMember(options.Core,["liquid","elastic"])} = "liquid"
        options.CoreE (1,1) double = NaN
        options.CoreNu (1,1) double = NaN
        options.Region (1,1) string {mustBeMember(options.Region,["shell","matrix","core"])} = "shell"
        options.Interfaces (1,1) logical = true
    end
    assert(~isempty(points),'shm:QueryShape','At least one query point required.');
    assert(norm(Sigma-Sigma.','fro')<=1e-12*max(norm(Sigma,'fro'),realmin), ...
        'shm:NonSymmetricStress','Remote stress must be symmetric.');
    assert(exist('solveThreeRegionDeviatoric','file')==2 && exist('solveThreeRegionHydrostatic','file')==2, ...
        'shm:OriginalPath','Add corrected_model source folders using framework setup.');
    a=cfg.capsuleInnerRadius; b=cfg.capsuleOuterRadius;
    assert(isfinite(a)&&isfinite(b)&&0<a&&a<b,'shm:Geometry','Require 0<a<b.');
    assert(abs(cfg.shellNu)>1e-12 && abs(cfg.matrixNu)>1e-12, ...
        'shm:OriginalKernelNuZero','Preserved n=2 kernel parameterization is singular at nu=0. Reparameterization required.');
    r=sqrt(sum(points.^2,2)); tol=64*eps(b);
    switch options.Region
        case "shell", inside=r>=a-tol & r<=b+tol;
        case "matrix", inside=r>=b-tol;
        case "core", inside=r>0 & r<=a+tol;
    end
    assert(all(inside),'shm:Region','Query points outside declared region. Origin is excluded.');
    qh=trace(Sigma)/3; S=(Sigma+Sigma.')/2-qh*eye(3);
    if options.Core=="elastic"
        assert(isfinite(options.CoreE)&&options.CoreE>0 && isfinite(options.CoreNu) && ...
            options.CoreNu>-1 && options.CoreNu<.5 && abs(options.CoreNu)>1e-12, ...
            'shm:CoreElasticity','Elastic core requires explicit CoreE>0 and -1<CoreNu<0.5, nonzero.');
        Kc=options.CoreE/(3*(1-2*options.CoreNu));
    else
        Kc=cfg.coreBulkModulus;
        assert(options.Region~="core",'shm:LiquidDisplacement', ...
            'Liquid has pressure and volume response, but no unique interior deviatoric displacement. Query shell or matrix.');
    end
    hyd=solveThreeRegionHydrostatic(qh,cfg,CoreBulkModulus=Kc);
    devScale=norm(S,'fro'); dev=[]; axes=eye(3); coeff=zeros(3,1);
    if devScale>0
        [axes,vals]=eig(S,'vector'); coeff=(2/3)*vals/devScale;
        if options.Core=="elastic"
            dev=solveThreeRegionDeviatoric(devScale,cfg,Core="elastic",CoreE=options.CoreE,CoreNu=options.CoreNu);
        else
            dev=solveThreeRegionDeviatoric(devScale,cfg,Core="liquid");
        end
    end
    [stress,u]=evaluate(points,options.Region,hyd,dev,axes,coeff,Kc);
    switch options.Region
        case "shell", E=cfg.shellE; nu=cfg.shellNu;
        case "matrix", E=cfg.matrixE; nu=cfg.matrixNu;
        case "core", E=options.CoreE; nu=options.CoreNu;
    end
    result=shm.mechanics.tensorMeasures(stress,E,nu);
    result.stress=stress; result.displacement=u; result.points=points;
    normal=points./r;
    result.radialTraction=traction(stress,normal);
    result.radialNormalTraction=sum(result.radialTraction.*normal.',1);
    result.radialShearTraction=result.radialTraction-normal.'.*result.radialNormalTraction;
    result.corePressure=hyd.coreP;
    result.coreVolumetricStrain=-hyd.coreP/Kc;
    result.remoteStress=Sigma; result.hydrostatic=hyd; result.deviatoric=dev;
    result.region=options.Region; result.core=options.Core;
    result.maxResidual=hyd.maxResidual;
    if ~isempty(dev), result.maxResidual=max(result.maxResidual,dev.maxResidual); end
    [result.peakTensile,idx]=max(result.tensileMax);
    result.candidateFailurePoint=points(idx,:);
    result.candidateOpeningNormal=result.principalDirections(:,1,idx);
    result.peakTauMax=max(result.tauMax);
    result.peakPrincipalStrain=zeros(1,size(points,1));
    for k=1:size(points,1), result.peakPrincipalStrain(k)=max(eig(result.strain(:,:,k))); end
    if options.Interfaces
        % Use the outward radial normal on BOTH sides when comparing traction.
        % The outward normal of the shell material itself is -er at r=a.
        [si,ui]=evaluate(a*normal,"shell",hyd,dev,axes,coeff,Kc);
        [so,uo]=evaluate(b*normal,"shell",hyd,dev,axes,coeff,Kc);
        [sm,um]=evaluate(b*normal,"matrix",hyd,dev,axes,coeff,Kc);
        result.inner=struct('stress',si,'displacement',ui,'radialNormal',normal, ...
            'traction',traction(si,normal),'shellOutwardTraction',-traction(si,normal));
        result.outer=struct('stress',so,'displacement',uo,'radialNormal',normal, ...
            'traction',traction(so,normal),'matrixStress',sm,'matrixDisplacement',um, ...
            'matrixTraction',traction(sm,normal));
        scale=max(norm(Sigma,'fro'),realmin);
        result.outer.tractionResidual=max(vecnorm(result.outer.traction-result.outer.matrixTraction))/scale;
        displacementScale=max(scale*b/E,realmin);
        result.outer.displacementResidual=max(vecnorm(uo-um))/displacementScale;
        if options.Core=="liquid"
            result.inner.tractionResidual=max(vecnorm(result.inner.traction+hyd.coreP*normal.'))/scale;
            % Integral radial displacement contains no n=2 volume change.
            result.inner.hydrostaticVolumeStrain=3*(hyd.shellA+hyd.shellB/a^3);
            result.inner.liquidVolumeResidual=abs(result.inner.hydrostaticVolumeStrain+hyd.coreP/Kc);
        else
            [sc,uc]=evaluate(a*normal,"core",hyd,dev,axes,coeff,Kc);
            result.inner.coreStress=sc; result.inner.coreDisplacement=uc;
            result.inner.tractionResidual=max(vecnorm(result.inner.traction-traction(sc,normal)))/scale;
            result.inner.displacementResidual=max(vecnorm(ui-uc))/displacementScale;
        end
    end
    result.assumptions="Concentric isotropic perfectly bonded elastic shell/matrix; uniform undisturbed remote stress; small strain. No crack propagation, contact, debonding, liquid cavitation or nonuniform loading solve.";
end

function [stress,u]=evaluate(points,region,hyd,dev,axes,coeff,Kc)
    n=size(points,1); r=sqrt(sum(points.^2,2)); er=points./r;
    switch region
        case "shell"
            A=hyd.shellA; B=hyd.shellB; K=hyd.shellBulk; G=hyd.shellShear;
        case "matrix"
            A=hyd.matrixC; B=hyd.matrixD; K=hyd.matrixBulk; G=hyd.matrixShear;
        case "core"
            A=-hyd.coreP/(3*Kc); B=0; K=Kc; G=0;
    end
    srr=3*K*A-4*G*B./r.^3; stt=3*K*A+2*G*B./r.^3;
    stress=zeros(3,3,n); u=(er.*(A*r+B./r.^2)).';
    for k=1:n
        stress(:,:,k)=stt(k)*eye(3)+(srr(k)-stt(k))*(er(k,:).'*er(k,:));
    end
    if isempty(dev), return; end
    for j=1:3
        if coeff(j)==0, continue; end
        axis=axes(:,j); [~,idx]=min(abs(axis)); ref=zeros(3,1); ref(idx)=1;
        ex=cross(ref,axis); ex=ex/norm(ex); ey=cross(axis,ex);
        Q=[ex,ey,axis];
        [localStress,localU]=axisField(points*Q,dev,region);
        for k=1:n
            rotated=Q*localStress(:,:,k)*Q.';
            assert(norm(rotated-rotated.','fro')<=1e-12*max(norm(rotated,'fro'),realmin), ...
                'shm:RotationSkew','Rotated component has non-roundoff antisymmetric stress.');
            % Angular momentum makes each contribution exactly symmetric.
            % Preserve that algebra before superposition: cancellation at a
            % zero-stress point otherwise magnifies a tiny rotation skew when
            % a relative check is normalized by the near-zero FINAL tensor.
            rotated=(rotated+rotated.')/2;
            stress(:,:,k)=stress(:,:,k)+coeff(j)*rotated;
        end
        u=u+coeff(j)*Q*localU;
    end
end

function [stress,u]=axisField(points,dev,region)
    kernels=threeRegionModeKernels(); b=dev.radiusScale;
    switch region
        case "shell", amp=dev.shellNormalised; G=dev.shellShear; nu=dev.shellNu;
        case "matrix", amp=dev.matrixNormalised; G=dev.matrixShear; nu=dev.matrixNu;
        case "core", amp=dev.coreNormalised; G=dev.coreShear; nu=dev.coreNu;
    end
    r=sqrt(sum(points.^2,2)); rho=r/b;
    ct=max(-1,min(1,points(:,3)./r)); st=sqrt(max(0,1-ct.^2)); theta=acos(ct);
    transverse=hypot(points(:,1),points(:,2)); cp=ones(size(r)); sp=zeros(size(r));
    away=transverse>0; cp(away)=points(away,1)./transverse(away); sp(away)=points(away,2)./transverse(away);
    er=points./r; et=[ct.*cp,ct.*sp,-st]; ep=[-sp,cp,zeros(size(r))];
    ss=zeros(numel(r),4); ur=zeros(size(r)); ut=ur;
    c=[.5,(7-4*nu)/(12*nu),(2*nu-1)/(4*nu-5),-1/3];
    P2=(3*ct.^2-1)/2; dP=-3*ct.*st;
    for j=1:4
        if amp(j)==0, continue; end
        ur=ur+amp(j)*rho.^kernels.k(j).*P2;
        ut=ut+amp(j)*c(j)*rho.^kernels.k(j).*dP;
        handles=kernels.full{j};
        for k=1:4, ss(:,k)=ss(:,k)+(amp(j)/b)*handles{k}(rho,theta,G,nu); end
    end
    stress=zeros(3,3,numel(r)); u=(ur.*er+ut.*et).';
    for k=1:numel(r)
        B=[er(k,:).',et(k,:).',ep(k,:).'];
        stress(:,:,k)=B*[ss(k,1),ss(k,2),0;ss(k,2),ss(k,3),0;0,0,ss(k,4)]*B.';
    end
end

function t=traction(stress,normal)
    t=zeros(3,size(normal,1));
    for k=1:size(normal,1), t(:,k)=stress(:,:,k)*normal(k,:).'; end
end
