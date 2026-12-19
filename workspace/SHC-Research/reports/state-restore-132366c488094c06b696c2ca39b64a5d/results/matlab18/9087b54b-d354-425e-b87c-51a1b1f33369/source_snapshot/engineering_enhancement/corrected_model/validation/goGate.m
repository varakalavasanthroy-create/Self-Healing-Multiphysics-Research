function gate = goGate(name, comparisons, options)
%GOGATE Evaluate a pre-registered GO gate against numerical evidence.
%   GATE = GOGATE(NAME, COMPARISONS) evaluates one gate. COMPARISONS is a struct
%   array with fields quantity, reference, observed, tolerance and category.
%
%   The verdict is mechanical, never subjective: GREEN when every comparison is
%   inside its pre-registered tolerance, AMBER when the worst is within the
%   amber factor of it, RED otherwise, and NOT EXECUTED when no comparison could
%   be made. Tolerances are fixed before the comparison is run and are not
%   adjusted afterwards.
%
%   A comparison whose reference is exactly zero is judged on the absolute
%   magnitude of the observed value, since a vanishing residual has no
%   meaningful relative error.
%
%   CATEGORY records what kind of claim each comparison supports and is one of
%     VERIFICATION  mathematical or numerical correctness
%     CALIBRATION   parameter fitting
%     VALIDATION    comparison against an independent model or observation
%     PREDICTION    model output produced before observing the target
%   These are never conflated.
    arguments
        name (1,1) string
        comparisons struct
        options.AmberFactor (1,1) double {mustBePositive} = 3
    end
    gate.name = name;
    if isempty(comparisons) || all(arrayfun(@(c) all(isnan(c.observed)), comparisons))
        gate.status = "NOT EXECUTED";
        gate.reason = "No comparison could be made: the independent result is not available.";
        gate.table = table(strings(0, 1), [], [], [], strings(0, 1), strings(0, 1), ...
            VariableNames=["quantity", "reference", "observed", "relativeError", ...
            "category", "verdict"]);
        gate.worstError = NaN;
        return
    end

    count = numel(comparisons);
    quantity = strings(count, 1);
    reference = zeros(count, 1);
    observed = zeros(count, 1);
    tolerance = zeros(count, 1);
    category = strings(count, 1);
    relativeError = zeros(count, 1);
    verdict = strings(count, 1);
    for i = 1:count
        quantity(i) = comparisons(i).quantity;
        reference(i) = comparisons(i).reference;
        observed(i) = comparisons(i).observed;
        tolerance(i) = comparisons(i).tolerance;
        category(i) = comparisons(i).category;
        % A comparison whose reference is exactly zero - a residual that should
        % vanish - is judged on its ABSOLUTE value. Dividing by a zero reference
        % would turn a machine-precision residual into an enormous ratio and
        % fail a gate that is in fact perfect.
        if reference(i) == 0
            relativeError(i) = abs(observed(i));
        else
            relativeError(i) = abs(observed(i) - reference(i))/abs(reference(i));
        end
        if ~isfinite(observed(i)) || ~isfinite(reference(i)) || ~isfinite(tolerance(i))
            verdict(i) = "NOT EXECUTED";
        elseif relativeError(i) <= tolerance(i)
            verdict(i) = "GREEN";
        elseif relativeError(i) <= options.AmberFactor*tolerance(i)
            verdict(i) = "AMBER";
        else
            verdict(i) = "RED";
        end
    end
    gate.table = table(quantity, reference, observed, tolerance, relativeError, ...
        category, verdict);
    gate.worstError = max(relativeError(~isnan(relativeError)));
    if any(verdict == "RED")
        gate.status = "RED";
    elseif any(verdict == "AMBER")
        gate.status = "AMBER";
    elseif all(verdict == "NOT EXECUTED")
        gate.status = "NOT EXECUTED";
    elseif any(verdict == "NOT EXECUTED")
        gate.status = "INCOMPLETE";
    else
        gate.status = "GREEN";
    end
    gate.reason = sprintf("%d comparisons, worst relative error %.3e", count, gate.worstError);
end
