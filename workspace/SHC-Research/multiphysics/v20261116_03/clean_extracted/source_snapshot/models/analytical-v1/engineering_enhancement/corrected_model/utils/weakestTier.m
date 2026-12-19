function letter = weakestTier(labels)
%WEAKESTTIER Return the weakest evidence tier in a set of labels.
%   LETTER = WEAKESTTIER(LABELS) parses each label and returns the one with the
%   highest ordinal, so a derived quantity inherits the weakest evidence that
%   went into it. Comparison is on the parsed ordinal, never lexicographic.
    arguments
        labels (1,:) string
    end
    guardRequire(~isempty(labels), "weakestTier: no labels supplied");
    order = struct("A", 1, "B", 2, "C", 3, "D", 4, "E", 5, "F", 6);
    letters = arrayfun(@parseEvidenceTier, labels);
    ordinals = arrayfun(@(c) order.(c), letters);
    [~, idx] = max(ordinals);
    letter = letters(idx);
end
