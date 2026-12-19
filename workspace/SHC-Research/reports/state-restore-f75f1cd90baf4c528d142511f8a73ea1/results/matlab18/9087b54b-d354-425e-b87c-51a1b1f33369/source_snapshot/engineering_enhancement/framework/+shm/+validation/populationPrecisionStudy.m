function report=populationPrecisionStudy(cfg,outputDirectory)
%POPULATIONPRECISIONSTUDY Seed/sample convergence of the corrected IID mixture.
% Sampling error is conditional on assumed distributions, not experimental
% uncertainty. A no-event draw is explicitly precision-unresolved. No physical
% recovery or calibrated rare-event rate is inferred. Raw draws reproducible
% from saved configuration, MATLAB version, Threefry seed and sample count.
    counts=[1000,10000,100000,1000000]; seeds=cfg.seed+[0,101,202];
    targetRSE=.10; rows=zeros(0,11); finalRSE=Inf(3,1);
    for N=counts
        for j=1:3
            m=monteCarloHealingChain(cfg,Samples=N,Seed=seeds(j));
            meanV=mean(m.deliveredVolume); semV=std(m.deliveredVolume)/sqrt(N);
            rse=NaN; if meanV>0, rse=semV/meanV; end
            successes=sum(m.ruptured); [joint,pci]=binofit(successes,N,.05);
            rows(end+1,:)=[N,seeds(j),successes,joint,pci(1),pci(2), ...
                m.deliveredVolumePerArea,m.coverageFraction, ...
                cfg.numberDensity*cfg.rveSize*semV,rse,double(meanV>0&&rse<=targetRSE)]; %#ok<AGROW>
            finalRSE(j)=rse;
        end
        if N>=100000&&all(finalRSE<=targetRSE), break; end
    end
    results=array2table(rows,'VariableNames',{'samples','seed','ruptures','jointRuptureFraction', ...
        'conditionalBinomial95Low','conditionalBinomial95High','deliveredVolumePerArea_m', ...
        'volumeFillingUpperBound','samplingSEVolumePerArea_m','relativeSamplingSE','precisionTargetMet'});
    writetable(results,fullfile(outputDirectory,'population_sample_seed_convergence.csv'));
    deadlines=[1e-4,1e-3,1e-2,1,cfg.gelTime]'; delivered=zeros(size(deadlines));coverage=delivered;
    for j=1:numel(deadlines)
        local=cfg;local.gelTime=deadlines(j);
        m=monteCarloHealingChain(local,Samples=20000,Seed=cfg.seed);
        delivered(j)=m.deliveredVolumePerArea;coverage(j)=m.coverageFraction;
    end
    writetable(table(deadlines,delivered,coverage,'VariableNames', ...
        {'assumedFlowDeadline_s','deliveredVolumePerArea_m','fillingUpperBound'}), ...
        fullfile(outputDirectory,'gel_deadline_sensitivity.csv'));
    report=struct('status','CONDITIONAL_SAMPLING_STUDY_EXECUTED','maximumSamplesPerSeed',max(rows(:,1)), ...
        'finalRelativeSamplingSE',finalRSE,'relativeSETarget',targetRSE, ...
        'precisionTargetMet',all(finalRSE<=targetRSE), ...
        'scope','IID mixture sampling precision only; unmeasured common strength distributions are not calibrated epistemic uncertainty', ...
        'gelScope','Hard flow-deadline sensitivity with common random numbers, not fitted DCPD kinetics', ...
        'matlabVersion',version,'configuration',cfg.toStruct());
    fid=fopen(fullfile(outputDirectory,'population_precision_report.json'),'w');
    assert(fid>=0,'shm:Output','Cannot write precision report.');
    cleanup=onCleanup(@()fclose(fid));fprintf(fid,'%s',jsonencode(report,PrettyPrint=true));
end
