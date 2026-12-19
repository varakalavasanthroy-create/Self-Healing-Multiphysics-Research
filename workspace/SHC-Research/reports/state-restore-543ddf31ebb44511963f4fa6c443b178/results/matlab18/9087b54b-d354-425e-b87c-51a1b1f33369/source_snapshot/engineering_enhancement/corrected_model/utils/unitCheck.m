function report = unitCheck(quantity, expectedUnit, value)
%UNITCHECK Assert that a named quantity is expressed in the project SI unit.
%   REPORT = UNITCHECK(QUANTITY, EXPECTEDUNIT, VALUE) looks QUANTITY up in the
%   project unit dictionary and errors when EXPECTEDUNIT disagrees. The project
%   is SI-internal throughout: there are no hidden unit conversions anywhere in
%   the source, and every conversion to a display unit happens at print time.
%
%   REPORT is a struct with fields quantity, unit, value, plausible and note.
    arguments
        quantity (1,1) string
        expectedUnit (1,1) string
        value double = NaN
    end
    dictionary = projectUnitDictionary();
    key = lower(quantity);
    guardRequire(isfield(dictionary, matlab.lang.makeValidName(key)), ...
        "unitCheck: unknown quantity """ + quantity + """");
    entry = dictionary.(matlab.lang.makeValidName(key));
    guardRequire(strcmp(entry.unit, expectedUnit), ...
        sprintf("unitCheck: %s must be in %s, caller declared %s", ...
        quantity, entry.unit, expectedUnit));
    report.quantity = quantity;
    report.unit = entry.unit;
    report.value = value;
    report.plausible = all(isnan(value(:))) || ...
        all(value(:) >= entry.range(1) & value(:) <= entry.range(2));
    if report.plausible
        report.note = "within declared physical range";
    else
        report.note = sprintf("OUT OF RANGE: expected [%g, %g] %s", ...
            entry.range(1), entry.range(2), entry.unit);
    end
end

function dictionary = projectUnitDictionary()
%PROJECTUNITDICTIONARY SI unit and plausibility range for every project quantity.
    names  = ["length", "stress", "modulus", "density", "viscosity", ...
              "surfacetension", "time", "pressure", "energy", "toughness", ...
              "angle", "probability", "volume", "velocity", "numberdensity"];
    units  = ["m", "Pa", "Pa", "kg/m^3", "Pa*s", "N/m", "s", "Pa", "J", ...
              "Pa*sqrt(m)", "deg", "-", "m^3", "m/s", "1/m^3"];
    ranges = {[1e-12, 1e3], [-1e12, 1e12], [1e3, 1e13], [1, 3e4], [1e-6, 1e6], ...
              [1e-4, 1], [0, 1e12], [-1e12, 1e12], [-1e12, 1e12], [1e3, 1e9], ...
              [0, 360], [0, 1], [0, 1e3], [0, 1e6], [0, 1e20]};
    dictionary = struct();
    for i = 1:numel(names)
        dictionary.(matlab.lang.makeValidName(names(i))) = ...
            struct("unit", units(i), "range", ranges{i});
    end
end
