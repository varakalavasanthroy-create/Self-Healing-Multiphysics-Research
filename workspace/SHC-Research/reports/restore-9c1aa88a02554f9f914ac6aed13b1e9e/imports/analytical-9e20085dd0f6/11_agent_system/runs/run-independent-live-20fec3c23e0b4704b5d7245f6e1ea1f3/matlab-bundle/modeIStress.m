function p = modeIStress(stressIntensity, distance)
% Approved staging template: Mode-I theta=0 stress, p=KI/sqrt(2*pi*r).
% Scope and units are supplied by independently reviewed evidence/spec records.
    if ~isreal(stressIntensity) || ~isscalar(stressIntensity) || ~isfinite(stressIntensity) || stressIntensity <= 0
        error("shm:InvalidStressIntensity", "Stress intensity must be a finite positive scalar.");
    end
    if ~isreal(distance) || isempty(distance) || any(~isfinite(distance(:))) || any(distance(:) <= 0)
        error("shm:InvalidDistance", "Distance must contain finite positive values.");
    end
    p = stressIntensity ./ sqrt(2*pi*distance);
end
