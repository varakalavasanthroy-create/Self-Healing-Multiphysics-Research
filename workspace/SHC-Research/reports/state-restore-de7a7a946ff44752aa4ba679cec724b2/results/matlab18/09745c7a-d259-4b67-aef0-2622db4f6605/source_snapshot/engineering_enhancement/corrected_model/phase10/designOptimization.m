function optimisation = designOptimization(cfg, options)
%DESIGNOPTIMIZATION Conditional design ranking with normalized optimization.
% D is affine, h/D is affine in [.006,.225], and density is log-mapped.
% Every bounded solver trial has physically admissible shell geometry. Absolute
% manufacturing thickness and capsule-volume constraints are separately scaled
% nonlinear constraints; physical inputs are never clipped. Unmeasured Weibull
% and fluid parameters make these rankings conditional, not validated designs.
    arguments
        cfg (1,1) ProjectConfig = ProjectConfig()
        options.DiameterRange (1,2) double = [15e-6,90e-6]
        options.ThicknessRange (1,2) double = [.8e-6,6e-6]
        options.DensityRange (1,2) double = [2e11,4e12]
        options.GridPoints (1,1) double {mustBePositive,mustBeInteger} = 12
        options.ParetoPopulation (1,1) double {mustBePositive,mustBeInteger} = 60
        options.ParetoGenerations (1,1) double {mustBePositive,mustBeInteger} = 40
        options.Seed (1,1) double = cfg.seed+20
        options.MaxVolumeFraction (1,1) double {mustBePositive,mustBeFinite} = .20
    end
    lower=[options.DiameterRange(1),options.ThicknessRange(1),options.DensityRange(1)];
    upper=[options.DiameterRange(2),options.ThicknessRange(2),options.DensityRange(2)];
    guardRequire(all(isfinite([lower,upper]))&&all(lower>0)&&all(upper>lower), ...
        "designOptimization: finite positive increasing physical bounds required");
    guardRequire(options.GridPoints>=2,"designOptimization: at least two grid points required");
    specification=struct('lower',lower,'upper',upper,'ratioBounds',[.006,.225], ...
        'maxVolumeFraction',options.MaxVolumeFraction,'feasibilityTolerance',1e-8);
    optimisation.parameterization=specification;
    optimisation.parameterization.mapping="D affine; h/D affine in [.006,.225]; numberDensity log-affine; solver coordinates in [0,1]^3";
    objective=@(z)designObjective(decode(z,specification),cfg);
    constraint=@(z)constraints(z,specification);
    previousRng=rng; cleanup=onCleanup(@()rng(previousRng));
    rng(options.Seed,'twister');

    % The explicit physical grid is also the incumbent and a GA feasible seed.
    diameters=linspace(lower(1),upper(1),options.GridPoints);
    thicknesses=linspace(lower(2),upper(2),options.GridPoints);
    densities=logspace(log10(lower(3)),log10(upper(3)),options.GridPoints);
    rows=zeros(options.GridPoints^3,4); count=0; bestValue=Inf; bestPoint=nan(1,3);
    for d=diameters
        for h=thicknesses
            for n=densities
                point=[d,h,n];
                if ~physicalFeasible(point,specification), continue; end
                value=designObjective(point,cfg); count=count+1;
                rows(count,:)=[point,value];
                if value<bestValue, bestValue=value; bestPoint=point; end
            end
        end
    end
    guardRequire(isfinite(bestValue),"designOptimization: no feasible grid candidate in the declared physical bounds");
    optimisation.gridSearch=array2table(rows(1:count,:), ...
        'VariableNames',{'diameter','thickness','numberDensity','objective'});
    optimisation.gridBest=bestPoint; optimisation.gridBestValue=bestValue;
    initial=encode(bestPoint,specification);

    % All finite differences now act on O(1) coordinates, not metres and 1/m3.
    settings=optimoptions('fmincon','Display','off','Algorithm','interior-point', ...
        'ConstraintTolerance',1e-9,'OptimalityTolerance',1e-8,'StepTolerance',1e-10);
    [zRefined,valueRefined,flag,diagnostics]=fmincon(objective,initial,[],[],[],[], ...
        zeros(1,3),ones(1,3),constraint,settings);
    candidate=decode(zRefined,specification);
    [candidateConstraints,~]=constraints(zRefined,specification);
    feasible=physicalFeasible(candidate,specification)&&isfinite(valueRefined);
    optimisation.refinementRaw=struct('normalizedDesign',zRefined,'physicalDesign',candidate, ...
        'objective',valueRefined,'exitFlag',flag,'solverOutput',diagnostics, ...
        'scaledInequalities',candidateConstraints,'feasible',feasible);
    % A failed or inferior refinement must not discard a better feasible grid.
    selected=bestPoint; selectedValue=bestValue; source="grid_incumbent";
    if feasible && valueRefined<bestValue
        selected=candidate; selectedValue=valueRefined; source="normalized_fmincon";
    end
    optimisation.refined=selected; optimisation.refinedValue=selectedValue;
    optimisation.selectedSource=source; optimisation.exitFlag=flag;
    [~,optimisation.refinedMetrics]=designObjective(selected,cfg);
    optimisation.retainedGridIncumbent=source=="grid_incumbent";
    guardRequire(physicalFeasible(selected,specification)&&selectedValue<=bestValue, ...
        "designOptimization: selected incumbent must be feasible and no worse than grid");

    % Retain raw GA output before filtering; never relabel infeasible designs.
    gaSettings=optimoptions('gamultiobj','Display','off', ...
        'PopulationSize',options.ParetoPopulation,'MaxGenerations',options.ParetoGenerations, ...
        'UseVectorized',false,'ConstraintTolerance',1e-9,'InitialPopulationMatrix',initial);
    [zPareto,rawObjectives,gaFlag,gaDiagnostics,population,scores]=gamultiobj( ...
        @(z)paretoObjectives(decode(z,specification),cfg),3,[],[],[],[], ...
        zeros(1,3),ones(1,3),constraint,gaSettings);
    designs=zeros(size(zPareto)); violations=zeros(size(zPareto,1),1);
    keep=false(size(zPareto,1),1);
    for j=1:size(zPareto,1)
        designs(j,:)=decode(zPareto(j,:),specification);
        [c,~]=constraints(zPareto(j,:),specification); violations(j)=max(c);
        keep(j)=physicalFeasible(designs(j,:),specification)&&all(isfinite(rawObjectives(j,:)));
    end
    optimisation.paretoRaw=struct('normalizedDesigns',zPareto,'physicalDesigns',designs, ...
        'objectives',rawObjectives,'scaledConstraintViolation',violations,'feasible',keep, ...
        'exitFlag',gaFlag,'solverOutput',gaDiagnostics,'finalPopulation',population,'finalScores',scores);
    optimisation.paretoDesigns=array2table(designs(keep,:), ...
        'VariableNames',{'diameter','thickness','numberDensity'});
    optimisation.paretoObjectives=array2table(rawObjectives(keep,:), ...
        'VariableNames',{'negativeCoverage','volumeFraction'});
    optimisation.paretoSize=sum(keep); optimisation.infeasibleParetoDiscarded=sum(~keep);
    optimisation.methodNote="Feasible physical grid plus normalized fmincon; feasible grid incumbent retained if refinement is inferior. Normalized GA uses explicit scaled absolute-thickness/volume constraints; raw diagnostics are preserved before feasibility filtering.";
    optimisation.validityNote="CONDITIONAL ranking under unmeasured Weibull/fluid inputs and declared manufacturing/volume envelopes. This is not a validated optimum, mechanical-integrity certification, or absolute healing-performance guarantee.";
end

function point=decode(z,spec)
% No geometry clipping: the bounded coordinate definition is the design itself.
    d=(1-z(1))*spec.lower(1)+z(1)*spec.upper(1);
    ratio=(1-z(2))*spec.ratioBounds(1)+z(2)*spec.ratioBounds(2);
    n=exp((1-z(3))*log(spec.lower(3))+z(3)*log(spec.upper(3)));
    point=[d,ratio*d,n];
end

function z=encode(point,spec)
    z=[(point(1)-spec.lower(1))/(spec.upper(1)-spec.lower(1)), ...
        (point(2)/point(1)-spec.ratioBounds(1))/diff(spec.ratioBounds), ...
        (log(point(3))-log(spec.lower(3)))/(log(spec.upper(3))-log(spec.lower(3)))];
end

function [c,ceq]=constraints(z,spec)
    point=decode(z,spec); h=point(2); phi=(pi/6)*point(3)*point(1)^3;
    hScale=spec.upper(2)-spec.lower(2);
    c=[(spec.lower(2)-h)/hScale; ...
        (h-spec.upper(2))/hScale; ...
        (phi-spec.maxVolumeFraction)/spec.maxVolumeFraction];
    ceq=[];
end

function feasible=physicalFeasible(point,spec)
    if ~all(isfinite(point))||any(point<=0), feasible=false; return; end
    ratio=point(2)/point(1); z=encode(point,spec);
    [c,~]=constraints(z,spec); tol=spec.feasibilityTolerance;
    feasible=all(point>=spec.lower.*(1-tol))&&all(point<=spec.upper.*(1+tol))&& ...
        ratio>=spec.ratioBounds(1)-10*eps&&ratio<=spec.ratioBounds(2)+10*eps&&all(c<=tol);
end

function objectives=paretoObjectives(point,cfg)
    [~,metrics]=designObjective(point,cfg);
    objectives=[-metrics.coverage,metrics.volumeFraction];
end
