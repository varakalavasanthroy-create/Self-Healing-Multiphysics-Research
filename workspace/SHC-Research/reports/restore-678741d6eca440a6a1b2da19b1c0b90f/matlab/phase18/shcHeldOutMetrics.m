function out=shcHeldOutMetrics(rows,calibrationBatches,unit)
%SHCHELDOUTMETRICS Evaluate locked held-out rows without re-fitting.
    fields={'batch_id','role','unit','observed','predicted'};
    assert(istable(rows)&&all(ismember(fields,rows.Properties.VariableNames)), ...
        'shc:HeldOut','Missing validation columns.');
    out=struct('status','NOT_IDENTIFIABLE','scientificValidation','NOT_ESTABLISHED');
    if isempty(rows),return;end
    assert(all(string(rows.role)=="held_out")&& ...
        ~any(ismember(string(rows.batch_id),string(calibrationBatches))), ...
        'shc:Leakage','Calibration/held-out leakage or incorrect role.');
    assert(all(string(rows.unit)==string(unit)),'shc:Units','Mixed/mismatched validation units.');
    assert(isreal(rows.observed)&&isreal(rows.predicted)&& ...
        all(isfinite(rows.observed))&&all(isfinite(rows.predicted)), ...
        'shc:HeldOut','Finite numerical observations/predictions required.');
    residual=rows.predicted-rows.observed; nonzero=rows.observed~=0;
    out.count=height(rows);out.RMSE=sqrt(mean(residual.^2));out.MAE=mean(abs(residual));
    out.zeroObservedCount=sum(~nonzero);out.meanAbsoluteRelativeError=NaN;
    if any(nonzero),out.meanAbsoluteRelativeError=mean(abs(residual(nonzero)./rows.observed(nonzero)));end
    out.status='HELD_OUT_METRICS_COMPUTED';out.unit=unit;
end
