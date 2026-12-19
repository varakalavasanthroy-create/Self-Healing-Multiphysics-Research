function guardRequire(condition, message)
%GUARDREQUIRE Fail loudly when a physical or logical precondition is violated.
%   GUARDREQUIRE(CONDITION, MESSAGE) throws SHM:guardFailed when CONDITION is
%   not true for every element. There is no silent default anywhere in this
%   project: a violated precondition is an error, never a substituted value.
    arguments
        condition
        message (1,1) string
    end
    if ~all(condition(:))
        error("SHM:guardFailed", "%s", message);
    end
end
