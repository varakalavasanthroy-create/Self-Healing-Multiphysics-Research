function wEffective = crackAperture(w, signed)
%CRACKAPERTURE Clamp a crack aperture so closed faces carry exactly zero flow.
%   WEFF = CRACKAPERTURE(W) returns MAX(W, 0), which guarantees that no
%   downstream expression evaluates SQRT of a negative aperture or divides by a
%   negative one. CRACKAPERTURE(W, TRUE) returns the signed aperture unchanged,
%   for callers that must detect interpenetration.
    arguments
        w double
        signed (1,1) logical = false
    end
    guardRequire(all(isfinite(w(:))), "aperture: non-finite value");
    if signed
        wEffective = w;
    else
        wEffective = max(w, 0);
    end
end
