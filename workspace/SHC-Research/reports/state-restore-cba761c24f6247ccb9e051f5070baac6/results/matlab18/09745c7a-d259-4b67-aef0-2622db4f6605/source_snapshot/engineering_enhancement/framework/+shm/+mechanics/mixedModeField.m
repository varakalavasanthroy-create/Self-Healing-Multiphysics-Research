function field = mixedModeField(K, r, theta, E, nu, plane)
%MIXEDMODEFIELD Signed stationary-crack Williams I/II/III leading fields (SI).
% K=[KI KII KIII] Pa sqrt(m); r>0 m; theta rad in [-pi,pi]. Crack frame:
% x ahead, y normal, z front; positive II/III give positive xy/yz ahead.
% Scalar r/theta broadcast; otherwise paired query vectors of equal length.
% stress/strain are 3x3xN; displacement is 3xN m. Plane stress plus III is
% an auxiliary superposition, not a thin-plate or free-surface solution.
    arguments
        K (1,3) double {mustBeFinite,mustBeReal}
        r double {mustBeFinite,mustBePositive,mustBeReal}
        theta double {mustBeFinite,mustBeReal}
        E (1,1) double {mustBeFinite,mustBePositive}
        nu (1,1) double {mustBeFinite}
        plane (1,1) string = "strain"
    end
    assert(nu > -1 && nu < .5,'shm:InvalidElasticity','Require -1 < nu < .5.');
    assert(isvector(r) && isvector(theta),'shm:QueryShape','Use paired vectors.');
    r = r(:).'; theta = theta(:).';
    if isscalar(r), r = repmat(r,size(theta)); end
    if isscalar(theta), theta = repmat(theta,size(r)); end
    assert(numel(r)==numel(theta),'shm:QueryShape','r and theta lengths must agree.');
    assert(all(abs(theta)<=pi),'shm:Angle','Require theta in [-pi,pi].');
    mu = E/(2*(1+nu));
    switch plane
        case {"strain","plane strain"}
            kappa = 3-4*nu; Eprime = E/(1-nu^2); plane="strain";
        case {"stress","plane stress"}
            kappa = (3-nu)/(1+nu); Eprime=E; plane="stress";
        otherwise
            error('shm:Plane','plane must be strain or stress.');
    end
    c=cos(theta/2); s=sin(theta/2); c3=cos(3*theta/2); s3=sin(3*theta/2);
    q=1./sqrt(2*pi*r); A=sqrt(r/(2*pi))/(2*mu);
    xx=q.*(K(1)*c.*(1-s.*s3)-K(2)*s.*(2+c.*c3));
    yy=q.*(K(1)*c.*(1+s.*s3)+K(2)*s.*c.*c3);
    xy=q.*(K(1)*c.*s.*c3+K(2)*c.*(1-s.*s3));
    xz=-q*K(3).*s; yz=q*K(3).*c;
    zz=zeros(size(r));
    if plane=="strain", zz=nu*(xx+yy); end
    stress=zeros(3,3,numel(r));
    stress(1,1,:)=xx; stress(2,2,:)=yy; stress(3,3,:)=zz;
    stress(1,2,:)=xy; stress(2,1,:)=xy;
    stress(1,3,:)=xz; stress(3,1,:)=xz;
    stress(2,3,:)=yz; stress(3,2,:)=yz;
    field=shm.mechanics.tensorMeasures(stress,E,nu);
    field.stress=stress;
    field.displacement=[A.*(K(1)*c.*(kappa-1+2*s.^2)+K(2)*s.*(kappa+1+2*c.^2)); ...
        A.*(K(1)*s.*(kappa+1-2*c.^2)-K(2)*c.*(kappa-1-2*s.^2)); ...
        4*A*K(3).*s];
    field.energyDensity=squeeze(sum(sum(stress.*field.strain,1),2)).'/2;
    field.K=K; field.r=r; field.theta=theta; field.mu=mu;
    field.Eprime=Eprime; field.kappa=kappa; field.plane=plane;
    field.contactRequired=K(1)<0;
    field.assumptions="Homogeneous isotropic small-strain K-dominant open stationary crack; no contact or finite geometry correction.";
end
