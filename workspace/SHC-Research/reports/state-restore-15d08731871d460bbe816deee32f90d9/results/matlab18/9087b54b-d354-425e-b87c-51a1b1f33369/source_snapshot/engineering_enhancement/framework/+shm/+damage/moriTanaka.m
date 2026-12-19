function result = moriTanaka(matrixE,matrixNu,inclusionBulk,inclusionShear,volumeFraction)
%MORITANAKA Isotropic spherical-inclusion Mori-Tanaka effective elasticity.
% Inputs E,K,G in Pa; volume fractions by inclusion species, sum<1. Each
% inclusion is homogeneous isotropic with given effective K,G; a coated
% capsule needs independently justified inclusion moduli. No local shell
% stress, fracture path, contact or capsule failure follows from this result.
    arguments
        matrixE (1,1) double {mustBeFinite,mustBePositive}
        matrixNu (1,1) double {mustBeFinite}
        inclusionBulk double {mustBeFinite,mustBePositive}
        inclusionShear double {mustBeFinite,mustBeNonnegative}
        volumeFraction double {mustBeFinite,mustBeNonnegative}
    end
    assert(matrixNu>-1&&matrixNu<.5,'shm:InvalidElasticity','Require -1<nu<0.5.');
    Ki=inclusionBulk(:); Gi=inclusionShear(:); c=volumeFraction(:);
    assert(numel(Ki)==numel(Gi)&&numel(Gi)==numel(c)&&sum(c)<1, ...
        'shm:VolumeFractions','One K,G,volume fraction per phase; sum must be <1.');
    Km=matrixE/(3*(1-2*matrixNu)); Gm=matrixE/(2*(1+matrixNu)); cm=1-sum(c);
    beta=Gm*(9*Km+8*Gm)/(6*(Km+2*Gm));
    AK=(Km+4*Gm/3)./(Ki+4*Gm/3);
    AG=(Gm+beta)./(Gi+beta);
    K=Km+sum(c.*(Ki-Km).*AK)/(cm+sum(c.*AK));
    G=Gm+sum(c.*(Gi-Gm).*AG)/(cm+sum(c.*AG));
    assert(K>0&&G>0,'shm:EffectivePositivity','Effective elastic energy must be positive.');
    result.bulk=K; result.shear=G;
    result.E=9*K*G/(3*K+G); result.nu=(3*K-2*G)/(2*(3*K+G));
    result.diluteBulkConcentration=AK; result.diluteShearConcentration=AG;
    result.inclusionVolumeFraction=c; result.matrixVolumeFraction=cm;
    result.status="Established spherical isotropic MT mean-field estimate. Effective stiffness is separate from local loads and damage.";
end
