function volumePerArea = allSampleVolumePerArea(numberDensity, samplingThickness, allVolumes)
%ALLSAMPLEVOLUMEPERAREA Uniform-centre estimator n*H*mean(V), including zeros.
% V already contains encounter, breach, rupture and transport event masks.
    arguments
        numberDensity (1,1) double {mustBePositive, mustBeFinite}
        samplingThickness (1,1) double {mustBePositive, mustBeFinite}
        allVolumes double {mustBeNonnegative, mustBeFinite}
    end
    guardRequire(~isempty(allVolumes), "allSampleVolumePerArea: empty sample");
    volumePerArea = numberDensity*samplingThickness*mean(allVolumes(:));
end
