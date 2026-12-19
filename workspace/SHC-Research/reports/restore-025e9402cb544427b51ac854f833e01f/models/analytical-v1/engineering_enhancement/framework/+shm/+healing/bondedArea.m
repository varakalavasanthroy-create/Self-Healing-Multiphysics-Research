function out=bondedArea(wetted,bonded,areaWeights)
%BONDEDAREA Actual area-weighted wet/bonded fractions; not liquid-volume ratio.
% Inputs logical masks and m^2 positive quadrature weights from observations
% or an explicitly identified interface model. No automatic bond formation.
    assert(islogical(wetted)&&islogical(bonded)&&isequal(size(wetted),size(bonded),size(areaWeights)), ...
        'shm:AreaInput','Matching logical masks and area weights required.');
    assert(isreal(areaWeights)&&all(isfinite(areaWeights(:)))&&all(areaWeights(:)>=0)&& ...
        sum(areaWeights(:))>0&&~any(bonded(:)&~wetted(:)), ...
        'shm:AreaInput','Positive total area and bonded subset of wet area required.');
    out.totalArea=sum(areaWeights(:));
    out.wettedArea=sum(areaWeights(wetted)); out.bondedArea=sum(areaWeights(bonded));
    out.wettedFraction=out.wettedArea/out.totalArea;
    out.bondedFraction=out.bondedArea/out.totalArea;
end
