function out=MODE_I_II_III_CALIBRATION(pairs)
%MODE_I_II_III_CALIBRATION Reduce matched critical energies, not applied G.
% table: pair_id,mode,virginGc_J_m2,healedGc_J_m2,matchedConditions,
% modePartitionReviewed. Computes ratios; does not fit unidentifiable area,
% adhesion and full-energy increments from one product observation.
    names={'pair_id','mode','virginGc_J_m2','healedGc_J_m2','matchedConditions','modePartitionReviewed'};
    assert(istable(pairs)&&height(pairs)>0&&all(ismember(names,pairs.Properties.VariableNames)), ...
        'rd:RecoveryInput','Matched mode-specific critical energies required.');
    assert(all(ismember(string(pairs.mode),["I","II","III"]))&& ...
        all(pairs.matchedConditions)&&all(pairs.modePartitionReviewed), ...
        'rd:RecoveryEvidence','Conditions and actual mode partition must be reviewed.');
    assert(all(isfinite(pairs.virginGc_J_m2))&&all(pairs.virginGc_J_m2>0)&& ...
        all(isfinite(pairs.healedGc_J_m2))&&all(pairs.healedGc_J_m2>=0), ...
        'rd:RecoveryEnergy','Critical energies must be finite nonnegative with positive virgin values.');
    assert(numel(unique(string(pairs.pair_id)))==height(pairs),'rd:Pairs','Each reduction row needs a unique matched-pair ID.');
    out=pairs;out.etaG=out.healedGc_J_m2./out.virginGc_J_m2;
    out.status=repmat("REDUCED_OBSERVATIONS_NOT_MODEL_VALIDATION",height(out),1);
end
