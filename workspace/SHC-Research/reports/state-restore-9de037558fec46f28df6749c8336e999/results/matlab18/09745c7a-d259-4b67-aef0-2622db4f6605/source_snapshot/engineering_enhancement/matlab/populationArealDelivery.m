function result = populationArealDelivery(releasedVolume, numberDensity, samplingThickness, crackVolumePerArea)
%POPULATIONAREALDELIVERY Joint all-RVE-samples estimator; no second encounter factor.
% releasedVolume includes ZERO for every non-encountered/non-ruptured capsule.
% samplingThickness is the thickness H over which capsule centres were sampled.
    assert(isnumeric(releasedVolume)&&isreal(releasedVolume)&& ...
        numel(releasedVolume)>1&&all(isfinite(releasedVolume(:)))&& ...
        all(releasedVolume(:)>=0),'Enhancement:Inputs','Invalid volume samples.');
    v=[numberDensity,samplingThickness,crackVolumePerArea];
    assert(isreal(v)&&numel(v)==3&&all(isfinite(v))&&all(v>0), ...
        'Enhancement:Inputs','Positive finite density, thickness and aperture required.');
    result.volumePerArea=numberDensity*samplingThickness*mean(releasedVolume(:));
    result.standardErrorIID=numberDensity*samplingThickness*std(releasedVolume(:))/sqrt(numel(releasedVolume));
    result.volumeRatio=result.volumePerArea/crackVolumePerArea;
    result.fillingUpperBound=min(1,result.volumeRatio);
    result.note='IID sampling error only; spatial correlation and overlap require separate treatment. Not a measured healing efficiency.';
end
