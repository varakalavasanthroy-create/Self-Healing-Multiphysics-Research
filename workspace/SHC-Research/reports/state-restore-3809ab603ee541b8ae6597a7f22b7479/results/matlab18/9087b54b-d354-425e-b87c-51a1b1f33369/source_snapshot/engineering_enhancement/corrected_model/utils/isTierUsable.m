function usable = isTierUsable(label)
%ISTIERUSABLE True when an evidence tier is A, B or C, i.e. usable as evidence.
%   Tiers D, E and F are assumption, sensitivity-only or unknown and are never
%   usable as evidence. An unparsable label raises an error rather than
%   defaulting to usable.
    arguments
        label (1,1) string
    end
    order = struct("A", 1, "B", 2, "C", 3, "D", 4, "E", 5, "F", 6);
    usable = order.(parseEvidenceTier(label)) <= 3;
end
