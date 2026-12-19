function result = faceJumps(K, ell, E, nu, plane)
%FACEJUMPS Upper minus lower face displacement behind tip, SI units.
% ell>0 m behind tip; K signed Pa sqrt(m). jump rows are sliding x,
% normal opening y, tearing z. Negative opening requests contact, not flow.
    arguments
        K (1,3) double {mustBeFinite,mustBeReal}
        ell double {mustBePositive,mustBeFinite,mustBeReal}
        E (1,1) double {mustBePositive,mustBeFinite}
        nu (1,1) double {mustBeFinite}
        plane (1,1) string = "strain"
    end
    assert(isvector(ell),'shm:QueryShape','ell must be a vector.');
    upper=shm.mechanics.mixedModeField(K,ell,pi,E,nu,plane);
    lower=shm.mechanics.mixedModeField(K,ell,-pi,E,nu,plane);
    result.jump=upper.displacement-lower.displacement;
    result.sliding=result.jump(1,:);
    result.opening=result.jump(2,:);
    result.tearing=result.jump(3,:);
    result.ell=ell(:).'; result.contactRequired=K(1)<0;
    result.hydraulicAccessFromSmoothLEFM=K(1)>0;
    result.note="Tangential jumps do not create aperture; positive opening alone does not establish reservoir connectivity.";
end
