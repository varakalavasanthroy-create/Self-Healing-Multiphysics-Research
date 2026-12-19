function result = anisotropicDamage(strain,E,nu,directions,amplitudes)
%ANISOTROPICDAMAGE Objective energy-positive compliance-damage hypothesis.
% strain symmetric 3x3; material directions Nx3; nonnegative amplitudes Nx1.
% Kelvin compliance S=S0+sum alpha_i/E * v(n_i*n_i')*v(n_i*n_i')'.
% psi=.5*eps:S^-1:eps, sigma=S^-1:eps. All alpha>=0 preserve positive
% elastic energy. At fixed material directions, alphaDot>=0 gives dissipation
% sum [(n.sigma.n)^2/(2E)] alphaDot >=0. Rotating/creating axes needs its own
% evolution and dissipation analysis. No calibrated evolution is invented.
% alpha is an added-compliance amplitude, not a measured crack density or a
% conventional scalar fraction in [0,1]. This is NOT a Desrumaux replication.
    arguments
        strain (3,3) double {mustBeFinite,mustBeReal}
        E (1,1) double {mustBeFinite,mustBePositive}
        nu (1,1) double {mustBeFinite}
        directions (:,3) double {mustBeFinite,mustBeReal}
        amplitudes double {mustBeFinite,mustBeNonnegative,mustBeReal}
    end
    assert(nu>-1&&nu<.5,'shm:InvalidElasticity','Require -1<nu<0.5.');
    assert(norm(strain-strain.','fro')<=1e-12*max(norm(strain,'fro'),realmin), ...
        'shm:NonSymmetricStrain','Strain must be symmetric.');
    alpha=amplitudes(:); lens=vecnorm(directions,2,2);
    assert(numel(alpha)==size(directions,1)&&all(lens>0), ...
        'shm:DamageShape','One nonnegative amplitude per nonzero direction.');
    axes=directions./lens;
    S0=zeros(6); S0(1:3,1:3)=-nu/E;
    S0(1,1)=1/E; S0(2,2)=1/E; S0(3,3)=1/E;
    S0(4:6,4:6)=(1+nu)/E*eye(3);
    S=S0; projections=zeros(6,numel(alpha));
    for j=1:numel(alpha)
        P=axes(j,:).'*axes(j,:); v=kelvin(P); projections(:,j)=v;
        S=S+(alpha(j)/E)*(v*v.');
    end
    e=kelvin(strain); s=S\e; C=S\eye(6);
    result.stress=unkelvin(s); result.energy=.5*e.'*s;
    result.complianceKelvin=S; result.stiffnessKelvin=C;
    result.minimumStiffnessEigenvalue=min(eig((C+C.')/2));
    result.damageForces=(projections.'*s).^2/(2*E);
    result.directions=axes; result.amplitudes=alpha;
    result.energyPositive=result.minimumStiffnessEigenvalue>0;
    result.status="Uncalibrated constitutive candidate; no evolution or propagation prediction. Nonnegative amplitude rates at fixed material axes ensure dissipation.";
end

function v=kelvin(A)
    v=[A(1,1);A(2,2);A(3,3);sqrt(2)*A(2,3);sqrt(2)*A(1,3);sqrt(2)*A(1,2)];
end
function A=unkelvin(v)
    A=[v(1),v(6)/sqrt(2),v(5)/sqrt(2);v(6)/sqrt(2),v(2),v(4)/sqrt(2);v(5)/sqrt(2),v(4)/sqrt(2),v(3)];
end
