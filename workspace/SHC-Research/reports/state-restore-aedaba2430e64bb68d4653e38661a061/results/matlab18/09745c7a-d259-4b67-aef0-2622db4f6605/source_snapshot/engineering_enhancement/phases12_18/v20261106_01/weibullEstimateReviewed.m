function out=weibullEstimateReviewed(data,options)
%WEIBULLESTIMATEREVIEWED Versioned inference guard; original estimator intact.
    arguments
        data (1,1) struct
        options.ReferenceVolume_m3 (1,1) double {mustBePositive,mustBeFinite}
        options.InitialScalePa (1,1) double {mustBePositive,mustBeFinite}
        options.InitialShape (1,1) double {mustBePositive,mustBeFinite}
        options.HeldOutBatches string = strings(0,1)
    end
    assert(isfield(data,'observations')&&ismember('batch_id',data.observations.Properties.VariableNames), ...
        'rd:Batch','Reviewed fit needs explicit batch assignments.');
    batches=string(data.observations.batch_id);ids=string(data.observations.capsule_id);
    assert(all(strlength(batches)>0)&&all(strlength(ids)>0)&& ...
        ~any(ismember(batches,options.HeldOutBatches)),'rd:Leakage','Missing IDs or held-out batch leakage.');
    out=WEIBULL_PARAMETER_ESTIMATION(data,ReferenceVolume_m3=options.ReferenceVolume_m3, ...
        InitialScalePa=options.InitialScalePa,InitialShape=options.InitialShape);
    % Old estimator could converge against its numerical shape guard without
    % identifying a finite interior MLE (e.g. identical exact event loads).
    assert(out.m>.0501&&out.m<199.9,'rd:BoundaryFit','Boundary shape estimate is not accepted as an identified finite fit.');
    out.identifiability='INTERIOR_TRIAL_FIT_ONLY: profile likelihood/batch uncertainty still required';
end
