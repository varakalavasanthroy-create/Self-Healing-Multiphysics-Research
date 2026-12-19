function p = checkProbability(p, name)
%CHECKPROBABILITY Validate that every element lies in the closed interval [0, 1].
    arguments
        p double
        name (1,1) string = "p"
    end
    guardRequire(all(isfinite(p(:))), name + ": non-finite probability");
    guardRequire(all(p(:) >= 0 & p(:) <= 1), name + ": outside [0, 1]");
end
