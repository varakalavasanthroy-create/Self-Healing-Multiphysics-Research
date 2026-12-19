function result = deterministicFailureStatus(stress, strength)
%DETERMINISTICFAILURESTATUS Separate calibrated fracture strength from sigma0.
    if isfinite(strength) && strength > 0
        result = principalStressFailure(stress, strength);
        result.evaluated = true; result.status = "CALIBRATION_INPUT_SUPPLIED";
    else
        result = struct("fails", NaN, "evaluated", false, ...
            "status", "NOT_CALIBRATED", "strength", strength, ...
            "utilisation", NaN, "margin", NaN, "maxPrincipalStress", stress);
    end
end
