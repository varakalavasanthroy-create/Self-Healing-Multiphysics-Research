function kernels = threeRegionModeKernels(options)
%THREEREGIONMODEKERNELS Numerical evaluation of archived n=2 mode formulas.
% This portable variant does not perform a symbolic derivation or claim one.
% u_r=r^k P2, u_theta=c r^k dP2/dtheta, P2=(3cos(theta)^2-1)/2.
% Direct differentiation gives tr(eps)=r^(k-1)*(k+2-6c)*P2.
% Original symbolic implementation remains intact under imports/.
    arguments
        options.ForceRebuild (1,1) logical = false
    end
    persistent cached
    if ~isempty(cached) && ~options.ForceRebuild, kernels=cached; return; end
    kernels.k=[1,3,-2,-4];
    kernels.c={@(nu).5+zeros(size(nu)),@(nu)(7-4*nu)./(12*nu), ...
        @(nu)(2*nu-1)./(4*nu-5),@(nu)-1/3+zeros(size(nu))};
    for i=1:4
        k=kernels.k(i); c=kernels.c{i};
        kernels.block{i}=@(r,G,nu)block(r,G,nu,k,c(nu));
        kernels.full{i}={@(r,t,G,nu)stress(r,t,G,nu,k,c(nu),1), ...
            @(r,t,G,nu)stress(r,t,G,nu,k,c(nu),2), ...
            @(r,t,G,nu)stress(r,t,G,nu,k,c(nu),3), ...
            @(r,t,G,nu)stress(r,t,G,nu,k,c(nu),4)};
    end
    kernels.implementation='Portable evaluated formulas; no runtime symbolic verification';
    cached=kernels;
end

function v=block(r,G,nu,k,c)
    lambda=2*G*nu/(1-2*nu);
    v=[r.^k;c*r.^k; ...
        (lambda*(k+2-6*c)+2*G*k)*r.^(k-1); ...
        G*(1+c*(k-1))*r.^(k-1)];
end

function v=stress(r,t,G,nu,k,c,component)
    P=(3*cos(t).^2-1)/2;
    dP=-3*sin(t).*cos(t);
    d2P=3*(sin(t).^2-cos(t).^2);
    cotdP=-3*cos(t).^2;
    lambda=2*G*nu/(1-2*nu);
    hydro=lambda*(k+2-6*c).*P;
    switch component
        case 1, v=r.^(k-1).*(hydro+2*G*k*P);
        case 2, v=G*(1+c*(k-1))*r.^(k-1).*dP;
        case 3, v=r.^(k-1).*(hydro+2*G*(P+c*d2P));
        case 4, v=r.^(k-1).*(hydro+2*G*(P+c*cotdP));
    end
end
