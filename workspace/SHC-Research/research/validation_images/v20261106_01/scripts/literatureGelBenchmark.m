function out=literatureGelBenchmark(data,units)
%LITERATUREGELBENCHMARK Gel-time comparisons only, not ROMP conversion fitting.
% Temperatures K, times s, catalyst loading dimensionless mass fraction.
% tgel=A*exp(Ea/(R*T)), so d(log(tgel))/d(1/T)=+Ea/R.
    arguments
        data table
        units (1,1) string
    end
    assert(units=="SI",'lit:Units','Use K,s and dimensionless fractions.');
    required={'id','catalyst_mass_fraction','temperature_K','gel_time_s','role'};
    assert(all(ismember(required,data.Properties.VariableNames)),'lit:Schema','Missing literature columns.');
    assert(height(data)==5 && numel(unique(string(data.id)))==5,'lit:Identity','Five distinct source observations required.');
    assert(all(isfinite(data.temperature_K)&data.temperature_K>0)&all(isfinite(data.gel_time_s)&data.gel_time_s>0), ...
        'lit:Domain','Positive finite SI temperature and time required.');
    assert(all(isfinite(data.catalyst_mass_fraction)&data.catalyst_mass_fraction>0&data.catalyst_mass_fraction<1),'lit:Domain','Invalid mass fraction.');
    R=8.31446261815324;
    fit=data(string(data.role)=="calibration_endpoint",:);
    assert(height(fit)==2 && all(fit.catalyst_mass_fraction==.0012),'lit:Split','Only two declared endpoints may be calibrated.');
    invT=1./fit.temperature_K;logt=log(fit.gel_time_s);
    slope=(logt(1)-logt(2))/(invT(1)-invT(2));intercept=logt(1)-slope*invT(1);
    held=data(string(data.role)=="held_out_text_point",:);
    assert(height(held)==1 && held.catalyst_mass_fraction==.0012,'lit:Split','Matching held-out text point required.');
    pred=exp(intercept+slope/held.temperature_K);
    anchor=data(string(data.role)=="source_law_anchor",:);check=data(string(data.role)=="source_consistency_check",:);
    sourceEa=79300;sourcePred=anchor.gel_time_s*exp(sourceEa/R*(1/check.temperature_K-1/anchor.temperature_K));
    out=struct('estimatedEa_J_mol',slope*R,'logPrefactor_s',intercept, ...
        'heldOutPredicted_s',pred,'heldOutReported_s',held.gel_time_s,'heldOutRelativeError',abs(pred-held.gel_time_s)/held.gel_time_s, ...
        'sourceReportedEa_J_mol',sourceEa,'sourcePredicted_s',sourcePred,'sourceReported_s',check.gel_time_s, ...
        'sourceRelativeDiscrepancy',abs(sourcePred-check.gel_time_s)/check.gel_time_s, ...
        'alpha',NaN,'gelConversion',NaN,'viscosityHistory',NaN, ...
        'status','PUBLISHED_TEXT_COMPARISON_DISCREPANCY_REQUIRES_RAW_DATA', ...
        'scope','Same-paper approximate textual endpoints; no independent laboratory or target PMMA/DCPD/epoxy validation');
    assert(slope>0 && all(isfinite([pred,sourcePred,slope])),'lit:Numerics','Nonphysical or nonfinite Arrhenius reconstruction.');
end
