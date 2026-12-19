function out=validateDeliveryBalance(initial,released,delivered,retained,reacted,units)
%VALIDATEDELIVERYBALANCE Cumulative volumes on a common reference-volume basis.
% All inputs m3. retained includes reacted; polymerization shrinkage/density
% changes require a mass/mole basis before this incompressible ledger is used.
    arguments
        initial (1,1) double {mustBeReal,mustBeFinite,mustBePositive}
        released (1,1) double {mustBeReal,mustBeFinite,mustBeNonnegative}
        delivered (1,1) double {mustBeReal,mustBeFinite,mustBeNonnegative}
        retained (1,1) double {mustBeReal,mustBeFinite,mustBeNonnegative}
        reacted (1,1) double {mustBeReal,mustBeFinite,mustBeNonnegative}
        units (1,1) string
    end
    assert(units=="m3_reference",'eng:Units','Common reference-volume basis required.');
    tol=1e-10*initial+64*eps(initial);v=[initial,released,delivered,retained,reacted];
    assert(all(diff(v)<=tol),'eng:MassBalance','Cumulative stage volume exceeds upstream supply.');
    out=struct('unreleased_m3',initial-released,'lostBeforeDelivery_m3',released-delivered, ...
        'lostAfterDelivery_m3',delivered-retained,'retainedUnreacted_m3',retained-reacted,'reactedReference_m3',reacted);
    ledger=cell2mat(struct2cell(out));out.relativeClosureError=abs(sum(ledger)-initial)/initial;
    assert(out.relativeClosureError<1e-9,'eng:MassBalance','Nonconserving ledger.');
    out.releaseFraction=released/initial;out.deliveryFractionOfReleased=NaN;
    if released>0,out.deliveryFractionOfReleased=delivered/released;end
    out.mechanicalHealingEfficiency=NaN; % Volume ledger cannot identify fracture recovery.
end
