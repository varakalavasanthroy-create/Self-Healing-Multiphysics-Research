function report = simulinkCausalityStudy(cfg, options)
%SIMULINKCAUSALITYSTUDY Execute three synthetic release/population fixtures.
% This is numerical verification of the generated physical-release diagram.
% Synthetic thresholds are NOT measured PMMA strengths. Vrelease_out is an
% available bulk reservoir, not a measured neck-flow history. The inlet speed
% cap remains a numerical regularization; this is NOT a transient-convergence
% study, cure/ROMP validation, experimental validation, or an ANSYS comparison.
% Each run receives a unique directory. Tolerances are written BEFORE any sim.
    arguments
        cfg (1,1) ProjectConfig = ProjectConfig()
        options.OutputDir (1,1) string = ""
        options.RuptureStrengthPa (1,1) double {mustBePositive,mustBeFinite} = 10e6
        options.RelativeTolerance (1,1) double {mustBePositive,mustBeFinite} = 1e-6
        options.VolumeAbsoluteToleranceM3 (1,1) double {mustBePositive,mustBeFinite} = 1e-24
        options.PositionAbsoluteToleranceM (1,1) double {mustBePositive,mustBeFinite} = 1e-12
        options.TimeAbsoluteToleranceS (1,1) double {mustBePositive,mustBeFinite} = 1e-9
        options.CoverageAbsoluteTolerance (1,1) double {mustBePositive,mustBeFinite} = 1e-10
    end
    framework=fileparts(fileparts(fileparts(mfilename('fullpath'))));
    parent=options.OutputDir;
    if strlength(parent)==0, parent=fullfile(framework,'results','simulink_causality'); end
    stamp=string(datetime('now','Format','yyyyMMdd_HHmmss_SSS'));
    uid=char(java.util.UUID.randomUUID());
    runDir=fullfile(parent,"run_"+stamp+"_"+string(uid(1:8)));
    mkdir(runDir);
    contract=struct('scope',"Synthetic physical-release latch and population-output verification", ...
        'createdUTC',string(datetime('now','TimeZone','UTC','Format','yyyy-MM-dd''T''HH:mm:ss''Z''')), ...
        'relativeTolerance',options.RelativeTolerance, ...
        'volumeAbsoluteToleranceM3',options.VolumeAbsoluteToleranceM3, ...
        'positionAbsoluteToleranceM',options.PositionAbsoluteToleranceM, ...
        'timeAbsoluteToleranceS',options.TimeAbsoluteToleranceS, ...
        'coverageAbsoluteTolerance',options.CoverageAbsoluteTolerance, ...
        'syntheticRuptureStrengthPa',options.RuptureStrengthPa, ...
        'configId',cfg.configId,'releaseMode',"physical", ...
        'startupRegularization',"Integrator begins at x0; speed capped at its x0*(1+1e-4) value", ...
        'supplyMeaning',"Vrelease_out enables a fixed available bulk reservoir after the latch", ...
        'excludedClaims',"No calibrated PMMA strength, rupture-neck flow, ROMP, mechanical healing, or transient convergence");
    contract.outputUnits=struct('sigma1_out',"Pa",'ruptured_out',"0/1 flag", ...
        'Vrelease_out',"m3 available bulk supply",'Vremaining_out',"m3", ...
        'L_front_out',"m",'Vdelivered_out',"m3",'coverage_out',"fraction", ...
        'population_coverage_out',"volume-sufficiency fraction");
    writeJson(fullfile(runDir,'preregistered_contract.json'),contract);
    report=struct('outputDir',string(runDir),'contract',contract,'status',"NOT_EXECUTED", ...
        'gate',"INCOMPLETE",'cases',struct([]));
    if isempty(ver('simulink')) || license('test','Simulink')~=1
        report.reason="Simulink is unavailable; no substitute result was generated.";
        writeJson(fullfile(runDir,'summary.json'),report); return
    end
    shell=crackTipShellStress(cfg,NTheta=181,NRadial=21);
    if options.RuptureStrengthPa>=shell.maxPrincipal
        report.reason="Declared synthetic rupture threshold is not below the configured peak stress; choose an applicable fixture explicitly.";
        writeJson(fullfile(runDir,'summary.json'),report); return
    end
    labels=["intact_high_threshold","rupture_10MPa_synthetic","rupture_double_density"];
    configurations={cfg,cfg,cfg};
    configurations{1}.shellDeterministicStrength=2*shell.maxPrincipal;
    configurations{2}.shellDeterministicStrength=options.RuptureStrengthPa;
    configurations{3}.shellDeterministicStrength=options.RuptureStrengthPa;
    configurations{3}.numberDensity=2*cfg.numberDensity;
    names=["sigma1_out","ruptured_out","Vrelease_out","Vremaining_out", ...
        "L_front_out","Vdelivered_out","coverage_out","population_coverage_out"];
    caseReports=cell(1,3); data=cell(1,3); allChecks=table();
    for k=1:3
        caseDir=fullfile(runDir,labels(k)); mkdir(caseDir);
        local=configurations{k};
        caseSpec=struct('name',labels(k),'config',local.toStruct(), ...
            'thresholdMeaning',"Synthetic numerical fixture only, not PMMA calibration", ...
            'releaseMode',"physical",'contract',contract);
        writeJson(fullfile(caseDir,'case_contract.json'),caseSpec);
        item=struct('name',labels(k),'outputDir',string(caseDir),'status',"NOT_EXECUTED", ...
            'gate',"INCOMPLETE",'syntheticThresholdPa',local.shellDeterministicStrength, ...
            'numberDensity',local.numberDensity);
        try
            build=buildSelfHealingSimulinkModel(local,OutputDir=string(caseDir),ReleaseMode="physical");
            item.buildStatus=build.status;
            if build.status~="BUILT"
                item.reason=build.reason;
                caseReports{k}=item;
                writeJson(fullfile(caseDir,'summary.json'),item); continue
            end
            simulationOutput=sim(build.modelFile);
            rawMat=fullfile(caseDir,'raw_simulation.mat');
            item.rawMat=string(rawMat);
            save(rawMat,'simulationOutput','build','local','contract','-v7.3');
            signals=struct(); commonTime=[];
            for name=names
                series=readSignal(simulationOutput,name);
                signals.(name)=series;
                commonTime=union(commonTime,series.time);
                signalTable=table(series.time,series.value,'VariableNames',{'time_s','value'});
                writetable(signalTable,fullfile(caseDir,name+".csv"));
            end
            rawMat=fullfile(caseDir,'raw_simulation.mat');
            save(rawMat,'simulationOutput','signals','build','local','contract','-v7.3');
            history=table(commonTime,'VariableNames',{'time_s'});
            for name=names, history.(name)=previous(signals.(name),commonTime); end
            writetable(history,fullfile(caseDir,'aligned_signals.csv'));
            data{k}=struct('history',history,'signals',signals,'build',build);
            checks=caseChecks(history,local,k,contract,signals);
            writetable(checks,fullfile(caseDir,'checks.csv'));
            item.status="EXECUTED"; item.gate="RED";
            if all(checks.passed), item.gate="GREEN"; end
            item.rawMat=string(rawMat); item.checks=table2struct(checks);
            item.finalOutputs=table2struct(history(end,:));
            item.reason="Synthetic release-causality/ledger checks only; no transient-convergence claim.";
            allChecks=[allChecks;addCase(checks,labels(k))]; %#ok<AGROW>
        catch err
            item.status="ERROR"; item.gate="RED";
            item.reason=string(err.message); item.identifier=string(err.identifier);
            item.stack=err.stack;
            save(fullfile(caseDir,'execution_error.mat'),'err','local','contract');
        end
        caseReports{k}=item;
        writeJson(fullfile(caseDir,'summary.json'),item);
    end
    report.cases=caseReports;
    if ~isempty(data{2}) && ~isempty(data{3})
        paired=populationChecks(data{2}.history,data{3}.history,cfg,contract);
        writetable(paired,fullfile(runDir,'density_pair_checks.csv'));
        report.populationPairChecks=table2struct(paired);
        allChecks=[allChecks;addCase(paired,"density_pair")];
    else
        report.populationPairChecks=struct('status',"NOT_EXECUTED");
    end
    report.status="EXECUTED"; report.gate="RED";
    if all(cellfun(@(item)item.gate=="GREEN",caseReports)) && ...
            isfield(report.populationPairChecks,'passed') && ...
            all([report.populationPairChecks.passed])
        report.gate="GREEN";
    end
    if isempty(allChecks)
        allChecks=table(strings(0,1),strings(0,1),zeros(0,1),zeros(0,1),false(0,1),strings(0,1), ...
            'VariableNames',{'caseName','check','observed','tolerance','passed','unit'});
    end
    report.checksPassed=sum(allChecks.passed); report.checksTotal=height(allChecks);
    report.scope=contract.scope;
    report.transientConvergenceStatus="NOT_EXECUTED";
    report.physicalCalibrationStatus="NOT_CALIBRATED: synthetic thresholds and fixed available bulk reservoir";
    writetable(allChecks,fullfile(runDir,'all_checks.csv'));
    writeJson(fullfile(runDir,'summary.json'),report);
    save(fullfile(runDir,'study_summary.mat'),'report','contract','configurations');
end

function checks=caseChecks(h,cfg,index,c,signals)
    vt=c.volumeAbsoluteToleranceM3+c.relativeTolerance*cfg.coreVolume;
    xt=c.positionAbsoluteToleranceM;
    before=h.ruptured_out<.5;
    checks=table();
    checks=[checks;measure("all_outputs_finite",double(all(isfinite(h{:,2:end}),'all')),1, ...
        all(isfinite(h{:,2:end}),'all'),"boolean")];
    checks=[checks;measure("irreversible_latch",min(diff(h.ruptured_out)),0, ...
        all(diff(h.ruptured_out)>=0),"flag increment")];
    checks=[checks;measure("release_before_latch",maximum(abs(h.Vrelease_out(before))),vt, ...
        maximum(abs(h.Vrelease_out(before)))<=vt,"m3")];
    checks=[checks;measure("delivery_before_latch",maximum(abs(h.Vdelivered_out(before))),vt, ...
        maximum(abs(h.Vdelivered_out(before)))<=vt,"m3")];
    checks=[checks;measure("front_advance_before_latch",maximum(abs(h.L_front_out(before)-cfg.crackFrontStart)),xt, ...
        maximum(abs(h.L_front_out(before)-cfg.crackFrontStart))<=xt,"m")];
    balance=maximum(abs(cfg.coreVolume-h.Vremaining_out-h.Vdelivered_out));
    checks=[checks;measure("reservoir_volume_conservation",balance,vt,balance<=vt,"m3")];
    oversupply=maximum(h.Vdelivered_out-h.Vrelease_out);
    checks=[checks;measure("delivery_within_available_supply",oversupply,vt,oversupply<=vt,"m3")];
    checks=[checks;measure("nonnegative_remaining",min(h.Vremaining_out),-vt, ...
        all(h.Vremaining_out>=-vt),"m3")];
    % Independent numerical integration of the configured aperture profile.
    geometryVolume=cfg.crackDepth*integral(@(x)cfg.crackApertureScale*sqrt(x), ...
        cfg.crackFrontStart,max(cfg.crackFrontStart,h.L_front_out(end)));
    discrepancy=abs(geometryVolume-h.Vdelivered_out(end));
    checks=[checks;measure("filled_volume_vs_aperture_quadrature",discrepancy,vt,discrepancy<=vt,"m3")];
    if index==1
        checks=[checks;measure("intact_latch_zero",maximum(abs(h.ruptured_out)),0, ...
            all(h.ruptured_out==0),"flag")];
        checks=[checks;measure("intact_final_delivery_zero",abs(h.Vdelivered_out(end)),vt, ...
            abs(h.Vdelivered_out(end))<=vt,"m3")];
    else
        checks=[checks;measure("rupture_occurs",h.ruptured_out(end),1,h.ruptured_out(end)==1,"flag")];
        checks=[checks;measure("positive_postrupture_delivery",h.Vdelivered_out(end),vt, ...
            h.Vdelivered_out(end)>vt,"m3")];
        latchTime=firstTime(signals.ruptured_out,.5);
        releaseTime=firstTime(signals.Vrelease_out,vt);
        deliveryTime=firstTime(signals.Vdelivered_out,vt);
        checks=[checks;measure("release_not_before_event",releaseTime-latchTime,-c.timeAbsoluteToleranceS, ...
            isfinite(releaseTime)&&isfinite(latchTime)&&releaseTime>=latchTime-c.timeAbsoluteToleranceS,"s")];
        checks=[checks;measure("delivery_not_before_event",deliveryTime-latchTime,-c.timeAbsoluteToleranceS, ...
            isfinite(deliveryTime)&&isfinite(latchTime)&&deliveryTime>=latchTime-c.timeAbsoluteToleranceS,"s")];
    end
end

function checks=populationChecks(a,b,cfg,c)
    pop1=a.population_coverage_out(end); pop2=b.population_coverage_out(end);
    checks=measure("population_unsaturated",pop2,1-c.coverageAbsoluteTolerance, ...
        pop1>0 && pop2<1-c.coverageAbsoluteTolerance,"fraction");
    error=abs(pop2-2*pop1);
    tolerance=c.coverageAbsoluteTolerance+c.relativeTolerance*abs(2*pop1);
    checks=[checks;measure("double_density_doubles_population",error,tolerance,error<=tolerance,"fraction")];
    names=["sigma1_out","ruptured_out","Vrelease_out","Vremaining_out", ...
        "L_front_out","Vdelivered_out","coverage_out"];
    scales=[max(abs(a.sigma1_out)),1,cfg.coreVolume,cfg.coreVolume,cfg.crackFrontStart,cfg.coreVolume,1];
    absolute=[0,0,c.volumeAbsoluteToleranceM3,c.volumeAbsoluteToleranceM3, ...
        c.positionAbsoluteToleranceM,c.volumeAbsoluteToleranceM3,c.coverageAbsoluteTolerance];
    for j=1:numel(names)
        error=abs(a.(names(j))(end)-b.(names(j))(end));
        tolerance=absolute(j)+c.relativeTolerance*scales(j);
        checks=[checks;measure("single_capsule_final_unchanged_"+names(j),error,tolerance,error<=tolerance,"output units")]; %#ok<AGROW>
    end
end

function series=readSignal(output,name)
    if isa(output,'Simulink.SimulationOutput'), raw=output.get(char(name));
    elseif isstruct(output)&&isfield(output,name), raw=output.(name);
    else, error('shm:SimulinkOutput','Missing logged output %s.',name); end
    if isstruct(raw)&&isfield(raw,'signals')&&isfield(raw,'time')
        time=raw.time(:); value=raw.signals.values(:);
    elseif isa(raw,'timeseries'), time=raw.Time(:); value=raw.Data(:);
    else, error('shm:SimulinkOutput','Output %s lacks an actual logged time vector.',name); end
    assert(numel(time)==numel(value)&&~isempty(time),'shm:SimulinkOutput','Invalid output shape.');
    [time,index]=unique(time,'last'); value=value(index);
    series=struct('time',time,'value',value);
end

function value=previous(series,time)
    if numel(series.time)==1, value=repmat(series.value,size(time));
    else, value=interp1(series.time,series.value,time,'previous','extrap'); end
end

function time=firstTime(series,threshold)
    index=find(series.value>threshold,1,'first');
    time=NaN; if ~isempty(index), time=series.time(index); end
end

function value=maximum(values)
    if isempty(values), value=0; else, value=max(values); end
end

function row=measure(name,observed,tolerance,passed,unit)
    row=table(string(name),double(observed),double(tolerance),logical(passed),string(unit), ...
        'VariableNames',{'check','observed','tolerance','passed','unit'});
end

function result=addCase(checks,name)
    result=addvars(checks,repmat(string(name),height(checks),1),'Before',1,'NewVariableNames','caseName');
end

function writeJson(file,value)
    fid=fopen(file,'w'); assert(fid>0,'shm:OutputFile','Cannot write %s.',file);
    cleanup=onCleanup(@()fclose(fid));
    fprintf(fid,'%s\n',jsonencode(value,'PrettyPrint',true));
end

