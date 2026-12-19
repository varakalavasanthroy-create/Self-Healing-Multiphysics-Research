function out=DCPD_TRANSPORT_VALIDATION(flow,cure,ledger)
%DCPD_TRANSPORT_VALIDATION Existing SI flow plus NONOVERLAPPING mass ledger.
% ledger masses [kg]: initial, retainedCore, inTransit, inCrackLiquid,
% inCrackPolymer, escaped. Reacted material is a mass compartment, not an
% extra addition to cumulative delivered volume. Tolerance is explicit [kg].
    arguments
        flow (1,1) struct
        cure (1,1) struct
        ledger (1,1) struct
    end
    fields={'initial','retainedCore','inTransit','inCrackLiquid','inCrackPolymer','escaped','tolerance_kg'};
    assert(all(isfield(ledger,fields)),'rd:Ledger','All disjoint SI mass compartments and tolerance required.');
    mass=zeros(1,6);
    for j=1:6
        v=ledger.(fields{j});validateattributes(v,{'double'},{'real','finite','scalar','nonnegative'});mass(j)=v;
    end
    validateattributes(ledger.tolerance_kg,{'double'},{'real','scalar','finite','nonnegative'});
    residual=mass(1)-sum(mass(2:end));
    assert(abs(residual)<=ledger.tolerance_kg,'rd:MassClosure','Disjoint measured mass ledger does not close within declared tolerance.');
    model=shm.transport.finiteReservoir(flow,cure);
    out=struct('model',model,'measuredLedgerResidual_kg',residual, ...
        'measuredLedgerTolerance_kg',ledger.tolerance_kg, ...
        'status','CALCULATED_CONDITIONAL_NOT_TARGET_VALIDATED', ...
        'note','Conserved observation ledger is separate from solver inlet-volume check. No reacted volume inferred without density/shrinkage data.');
end
