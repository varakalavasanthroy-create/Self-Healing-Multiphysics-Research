function record = contactAngleMode(mode, options)
%CONTACTANGLEMODE Select the contact angle appropriate to a wetting mode.
%   RECORD = CONTACTANGLEMODE(MODE) maps a wetting mode to the contact angle it
%   requires: imbibition and an advancing front need the ADVANCING angle, a
%   retreating or dewetting front needs the RECEDING angle, and only a static
%   configuration may use the static angle.
%
%   When the required angle has not been measured this function REFUSES to
%   substitute the static value. Contact angle hysteresis on polymer surfaces is
%   commonly 10 to 40 degrees, which is not a small correction: the capillary
%   driving pressure scales with cos(theta), so a 30 degree substitution error
%   changes the transport rate substantially.
    arguments
        mode (1,1) string {mustBeMember(mode, ["imbibition", "advancing front", ...
            "retreat", "dewetting", "static"])}
        options.Static (1,1) double = NaN
        options.Advancing (1,1) double = NaN
        options.Receding (1,1) double = NaN
    end
    switch mode
        case {"imbibition", "advancing front"}
            required = "advancing";
            value = options.Advancing;
        case {"retreat", "dewetting"}
            required = "receding";
            value = options.Receding;
        case "static"
            required = "static";
            value = options.Static;
    end
    record.mode = mode;
    record.required = required;
    record.value = value;
    if isnan(value)
        record.status = "EXPERIMENT_REQUIRED";
        record.note = sprintf("%s contact angle is NOT AVAILABLE (DG-13). The static " + ...
            "value must NOT be substituted: hysteresis on polymer surfaces is commonly " + ...
            "10 to 40 degrees and is not a small correction.", required);
    else
        record.status = "SUPPLIED";
        record.note = sprintf("%s contact angle supplied as %.1f degrees", required, value);
    end
end
