function chain = successChain(probabilities, options)
%SUCCESSCHAIN Illustrative stage product, with event-definition restrictions.
% The exact chain rule uses full-history conditional event probabilities.
% Immediate-stage conditioning requires an explicit history/Markov assumption.
% Supplied release/fill ratios do not become event probabilities by multiplying them.
    arguments
        probabilities (1,1) struct
        options.AssumeIndependent (1,1) logical = false
    end
    required = ["encounter", "ruptureGivenEncounter", "releaseGivenRupture", ...
        "transportGivenRelease", "healingGivenDelivery"];
    values = zeros(numel(required), 1);
    for i = 1:numel(required)
        guardRequire(isfield(probabilities, required(i)), ...
            "successChain: missing stage probability " + required(i));
        values(i) = checkProbability(probabilities.(required(i)), required(i));
    end
    chain.stage = required(:);
    chain.probability = values;
    chain.product = prod(values);
    chain.independentAssumed = options.AssumeIndependent;
    chain.label = "CONDITIONAL";
    chain.dependencies = [ ...
        "The exact chain rule uses probabilities conditioned on all earlier events."; ...
        "Conditioning only on the immediately previous stage requires an explicit Markov/history assumption."; ...
        "Release fractions and filling ratios are not automatically event probabilities."; ...
        "Dependence alone does not determine the direction of error in a product of marginal probabilities."];
    chain.warning = "Illustrative product. Define events and full-history conditional probabilities before quantitative use.";
end
