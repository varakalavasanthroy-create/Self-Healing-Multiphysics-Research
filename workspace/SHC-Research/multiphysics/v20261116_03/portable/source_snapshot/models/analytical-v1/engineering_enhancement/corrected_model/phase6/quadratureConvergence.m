function convergence = quadratureConvergence(integrand, lowerLimit, upperLimit, options)
%QUADRATURECONVERGENCE Observed order of the trapezoidal rule on a known integral.
%   CONVERGENCE = QUADRATURECONVERGENCE(F, A, B) refines the panel count and
%   reports the observed convergence order. Used with the Legendre integrand
%   P2(cos theta)*sin(theta) over [0, pi], whose exact value is zero, so the
%   computed value is the error itself and the observed order can be read
%   directly without a reference solution.
    arguments
        integrand function_handle
        lowerLimit (1,1) double
        upperLimit (1,1) double
        options.PanelCounts (1,:) double = [16, 32, 64, 128, 256]
    end
    panels = options.PanelCounts(:);
    value = zeros(numel(panels), 1);
    for i = 1:numel(panels)
        x = linspace(lowerLimit, upperLimit, panels(i) + 1);
        value(i) = trapz(x, integrand(x));
    end
    observedOrder = [NaN; log2(abs(value(1:end - 1))./abs(value(2:end)))];
    convergence = table(panels, value, observedOrder);
    convergence.Properties.UserData = struct("exactValue", 0, ...
        "meanOrder", mean(observedOrder(2:end), "omitnan"));
end
