function grid = shellQuadrature(a,b,nr,nmu,nphi)
%SHELLQUADRATURE Full 3-D shell quadrature, points Nx3 m; weights Nx1 m^3.
% Gauss-Legendre in v=r^3 and mu=cos(theta), periodic azimuth midpoint.
% dV=dv*dmu*dphi/3; constant integration gives exact shell volume.
% No field cache: changing geometry, material, loads or grid cannot reuse
% stale stress. Surface maxima require a separate boundary sampling grid.
    arguments
        a (1,1) double {mustBeFinite,mustBePositive}
        b (1,1) double {mustBeFinite,mustBePositive}
        nr (1,1) double {mustBeInteger,mustBePositive} = 6
        nmu (1,1) double {mustBeInteger,mustBePositive} = 16
        nphi (1,1) double {mustBeInteger,mustBePositive} = 32
    end
    assert(b>a,'shm:Geometry','Require b>a.');
    [x,wr]=gauss(nr); [mu,wm]=gauss(nmu);
    span=(b-a)*(b^2+a*b+a^2);
    v=a^3+(x+1)*span/2;
    radius=nthroot(v,3); phi=((0:nphi-1)+.5)*2*pi/nphi;
    [rr,mm,pp]=ndgrid(radius,mu,phi);
    grid.points=[rr(:).*sqrt(max(0,1-mm(:).^2)).*cos(pp(:)), ...
        rr(:).*sqrt(max(0,1-mm(:).^2)).*sin(pp(:)),rr(:).*mm(:)];
    [wwr,wwm,~]=ndgrid(wr,wm,phi);
    grid.weights=wwr(:).*wwm(:)*(span/6)*(2*pi/nphi);
    grid.volume=4*pi*span/3;
    grid.weightSum=sum(grid.weights); grid.order=[nr,nmu,nphi];
    grid.rule="Gauss-Legendre in r^3 and cos(theta); periodic midpoint azimuth.";
end

function [x,w]=gauss(n)
    if n==1, x=0; w=2; return; end
    j=(1:n-1).'; beta=j./sqrt(4*j.^2-1);
    [v,d]=eig(diag(beta,1)+diag(beta,-1),'vector');
    [x,order]=sort(d); w=2*v(1,order).'.^2;
end
