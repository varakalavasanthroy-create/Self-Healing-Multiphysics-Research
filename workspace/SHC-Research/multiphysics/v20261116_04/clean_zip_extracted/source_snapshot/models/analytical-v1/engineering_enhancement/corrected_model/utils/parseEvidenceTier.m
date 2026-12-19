function letter = parseEvidenceTier(label)
%PARSEEVIDENCETIER Convert an evidence-tier label to its canonical letter A..F.
%   LETTER = PARSEEVIDENCETIER(LABEL) accepts "A".."F", "Tier A".."Tier F" and
%   "Tier 1".."Tier 6". Anything else is REFUSED with an error.
%
%   This function exists because a legacy one-line test of the form
%   ANY(LABEL == "A") silently promoted labels such as "F (was A)" and
%   "DATA GAP - EV-B07" to usable Tier-A evidence. Refusing an unrecognised
%   label is the only safe behaviour: an unparsed tier must never default to
%   usable.
    arguments
        label (1,1) string
    end
    s = upper(strtrim(label));
    if strlength(s) == 1 && any(s == ["A", "B", "C", "D", "E", "F"])
        letter = s;
        return
    end
    tokens = regexp(s, "^TIER\s*([A-F])$", "tokens", "once");
    if ~isempty(tokens)
        letter = string(tokens{1});
        return
    end
    tokens = regexp(s, "^TIER\s*([1-6])$", "tokens", "once");
    if ~isempty(tokens)
        letters = ["A", "B", "C", "D", "E", "F"];
        letter = letters(str2double(tokens{1}));
        return
    end
    error("SHM:tierRefused", ...
        "unrecognised evidence tier %s - REFUSED (never silently usable)", label);
end
