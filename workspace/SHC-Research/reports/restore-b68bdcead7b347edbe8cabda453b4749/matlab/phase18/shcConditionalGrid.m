function out=shcConditionalGrid(cfg)
%SHCCONDITIONALGRID Finite 27-design search, not a continuous/global optimum.
    D=[20,40,60]*1e-6; ratio=[.06,.12,.18]; n=[1e11,1e12,3e12];
    records=zeros(27,8);k=0;
    for d=D
        for r=ratio
            for density=n
                k=k+1;[objective,m]=designObjective([d,r*d,density],cfg);
                records(k,:)=[d,r*d,density,objective,m.coverage,m.volumeFraction, ...
                    m.ruptureProbability,m.withinDeclaredVolumeEnvelope&&m.manufacturable];
            end
        end
    end
    candidates=array2table(records,VariableNames={'diameter_m','thickness_m','density_m3', ...
        'objective','conditionalCoverage','volumeFraction','assumedRuptureProbability','geometryEligible'});
    feasible=find(candidates.geometryEligible~=0);assert(~isempty(feasible),'shc:Grid','No eligible grid designs.');
    [~,index]=min(candidates.objective(feasible)); best=feasible(index);
    pareto=false(height(candidates),1);
    for i=feasible'
        dominated=candidates.conditionalCoverage(feasible)>=candidates.conditionalCoverage(i)& ...
            candidates.volumeFraction(feasible)<=candidates.volumeFraction(i)& ...
            (candidates.conditionalCoverage(feasible)>candidates.conditionalCoverage(i)| ...
             candidates.volumeFraction(feasible)<candidates.volumeFraction(i));
        pareto(i)=~any(dominated);
    end
    out=struct('candidates',candidates,'bestGridRow',best,'pareto',candidates(pareto,:), ...
        'status','CONDITIONAL_FINITE_GRID_ONLY','targetOptimization','BLOCKED_MISSING_CALIBRATION', ...
        'manufacturingRecommendation',false,'mechanicalIntegrity','NOT_ESTABLISHED', ...
        'scope','Grid ranking of the assumed model; not fmincon/gamultiobj or a global optimum.');
end
