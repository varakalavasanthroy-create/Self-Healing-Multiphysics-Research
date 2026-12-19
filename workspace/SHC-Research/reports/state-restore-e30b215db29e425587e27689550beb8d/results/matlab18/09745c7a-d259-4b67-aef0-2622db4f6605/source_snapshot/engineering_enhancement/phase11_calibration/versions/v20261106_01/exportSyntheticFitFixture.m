function exportSyntheticFitFixture(outputDirectory)
%EXPORTSYNTHETICFITFIXTURE Deterministic numerical fixture, not observations.
    N=240;F=120*(-log(1-((1:N)'-.5)/N)).^.25;
    tab=table("fixture_"+string((1:N)'),repmat("exact",N,1),F,F,ones(N,1), ...
        repmat({1e6},N,1),repmat({1e-15},N,1),'VariableNames', ...
        {'capsule_id','event','loadLower_N','loadUpper_N','referenceLoad_N','referenceStress_Pa','volumeWeights_m3'});
    data=struct('observations',tab,'provenance','SYNTHETIC_TEST_ONLY','role','calibration');
    fit=WEIBULL_PARAMETER_ESTIMATION(data,ReferenceVolume_m3=1e-15,InitialScalePa=100e6,InitialShape=3);
    fit.syntheticLoad_N=F;
    fid=fopen(fullfile(outputDirectory,'synthetic_fit_oracle.json'),'w');
    assert(fid>=0,'phase11:Output','Cannot create fixture output.');c=onCleanup(@()fclose(fid));
    fprintf(fid,'%s',jsonencode(fit,PrettyPrint=true));
end
