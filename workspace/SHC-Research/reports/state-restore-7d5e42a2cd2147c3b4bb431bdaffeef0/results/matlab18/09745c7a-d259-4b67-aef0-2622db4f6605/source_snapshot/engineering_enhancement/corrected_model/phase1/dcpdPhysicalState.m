function [state, canFlow] = dcpdPhysicalState(temperatureK, options)
%DCPDPHYSICALSTATE Grade-specific evidence gate; no universal DCPD freezing point.
% Temperature alone is insufficient. ASSUMED_LIQUID permits a conditional
% numerical sensitivity case and is never labelled an observed liquid state.
    arguments
        temperatureK (1,1) double {mustBePositive, mustBeFinite}
        options.Grade (1,1) string = "unspecified"
        options.PhaseState (1,1) string = "UNKNOWN"
    end
    state = upper(options.PhaseState);
    guardRequire(any(state == ["UNKNOWN", "SOLID", "LIQUID", "ASSUMED_LIQUID"]), ...
        "dcpdPhysicalState: provide UNKNOWN, SOLID, LIQUID or ASSUMED_LIQUID");
    if state == "LIQUID" || state == "SOLID"
        guardRequire(options.Grade ~= "unspecified", ...
            "dcpdPhysicalState: an evidenced phase requires a named grade and evidence at the operating temperature");
    end
    canFlow = any(state == ["LIQUID", "ASSUMED_LIQUID"]);
end
