function result = makeResult(value, unit, options)
%MAKERESULT Wrap a numerical result in its full traceability record.
%   RESULT = MAKERESULT(VALUE, UNIT, Name=Value) returns a struct carrying the
%   value together with everything needed to trace it: the equation it came
%   from, the function that produced it, the phase, the evidence source, a
%   timestamp, the configuration identifier and a validation status.
%
%   Name-Value arguments
%     Source      evidence source or literature citation
%     Equation    the governing equation, as text
%     Function    the producing function name
%     Phase       phase identifier, e.g. "P4"
%     ConfigId    configuration identifier from ProjectConfig
%     Validation  one of "VERIFIED", "DERIVED", "ASSUMPTION", "LITERATURE",
%                 "EXPERIMENTAL", "NUMERICALLY VERIFIED", "NOT AVAILABLE"
    arguments
        value
        unit (1,1) string
        options.Source (1,1) string = "NOT AVAILABLE"
        options.Equation (1,1) string = "NOT AVAILABLE"
        options.Function (1,1) string = "NOT AVAILABLE"
        options.Phase (1,1) string = "NOT AVAILABLE"
        options.ConfigId (1,1) string = "NOT AVAILABLE"
        options.Validation (1,1) string = "DERIVED"
    end
    allowed = ["VERIFIED", "DERIVED", "ASSUMPTION", "LITERATURE", ...
        "EXPERIMENTAL", "NUMERICALLY VERIFIED", "NOT AVAILABLE", "CONDITIONAL"];
    guardRequire(any(strcmp(options.Validation, allowed)), ...
        "makeResult: unrecognised validation status """ + options.Validation + """");
    result.value = value;
    result.unit = unit;
    result.source = options.Source;
    result.equation = options.Equation;
    result.function = options.Function;
    result.phase = options.Phase;
    result.configId = options.ConfigId;
    result.validation = options.Validation;
    result.timestamp = string(datetime("now", TimeZone="UTC", Format="uuuu-MM-dd'T'HH:mm:ss'Z'"));
end
