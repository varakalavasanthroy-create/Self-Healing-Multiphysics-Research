function reference = matlabOdeReferenceModel(cfg, options)
%MATLABODEREFERENCEMODEL MATLAB ODE REFERENCE for the dynamic transport chain.
%   REFERENCE = MATLABODEREFERENCEMODEL(CFG) integrates the coupled front
%   position and reservoir depletion as a stiff initial value problem using a
%   MATLAB ODE solver, independently of the marching integrator used in Phase 6.
%
%   LABEL: this is a MATLAB ODE REFERENCE. It is NOT Simulink validation and
%   must never be reported as such. Its purpose is to provide a second,
%   independent time integration of the same equations so that the Phase 6
%   L-marching scheme can be checked against something other than itself. The
%   Simulink model remains a separate, unexecuted item in the validation
%   hierarchy.
%
%   State vector
%     y(1)  front position L
%     y(2)  released volume V
%   Dynamics
%     dL/dt = A/(L*(x0^(-1/2) - L^(-1/2)))
%     dV/dt = k*sqrt(L)*depth*dL/dt
%   Integration stops on the event V = V_available, which is the finite
%   reservoir cutoff expressed as a terminal event rather than a clamp.
    arguments
        cfg (1,1) ProjectConfig = ProjectConfig()
        options.RelTol (1,1) double {mustBePositive} = 1e-10
        options.AbsTol (1,1) double {mustBePositive} = 1e-18
        options.ReleaseFraction (1,1) double = 1.0
    end
    transport = TransportModel(cfg, CoreVolume=cfg.coreVolume*options.ReleaseFraction);
    x0 = transport.frontStart;
    k = transport.apertureScale;
    depth = transport.depth;
    A = mobility(transport);
    availableVolume = transport.availableVolume;

    startOffset = 1e-9*x0;
    initialState = [x0 + startOffset; transport.volumeOfLength(x0 + startOffset)];

    odeOptions = odeset(RelTol=options.RelTol, AbsTol=options.AbsTol, ...
        Events=@(t, y) reservoirEvent(t, y, availableVolume), Refine=4);
    endTime = 10*transport.exactTime(transport.lengthOfVolume(availableVolume));
    solution = ode15s(@(t, y) dynamics(t, y, A, x0, k, depth), ...
        [0, endTime], initialState, odeOptions);

    reference.label = "MATLAB ODE REFERENCE";
    reference.notSimulink = true;
    reference.solver = "ode15s";
    reference.time = solution.x(:);
    reference.frontPosition = solution.y(1, :)';
    reference.releasedVolume = solution.y(2, :)';
    reference.finalTime = solution.x(end);
    reference.finalLength = solution.y(1, end);
    reference.fillLength = reference.finalLength - x0;
    reference.finalVolume = solution.y(2, end);
    reference.availableVolume = availableVolume;
    reference.terminated = ~isempty(solution.xe);

    % Independent checks against the closed form and the Phase 6 marching scheme.
    reference.closedFormTime = transport.exactTime(reference.finalLength);
    reference.closedFormError = abs(reference.finalTime - reference.closedFormTime)/ ...
        abs(reference.closedFormTime);
    [~, ~, ledger] = run(transport, Steps=cfg.transportSteps);
    reference.marchingFillLength = ledger.fillLength;
    reference.marchingTime = ledger.finalTime;
    reference.fillLengthError = abs(reference.fillLength - ledger.fillLength)/ledger.fillLength;
    reference.timeError = abs(reference.finalTime - ledger.finalTime)/ledger.finalTime;
    reference.volumeError = abs(reference.finalVolume - availableVolume)/availableVolume;
end

function dydt = dynamics(~, y, A, x0, k, depth)
%DYNAMICS Coupled front advance and volume release.
    L = max(y(1), x0*(1 + 1e-12));
    denominator = x0^-0.5 - L^-0.5;
    if denominator <= 0
        dLdt = 0;
    else
        dLdt = A/(L*denominator);
    end
    dydt = [dLdt; k*sqrt(L)*depth*dLdt];
end

function [value, isTerminal, direction] = reservoirEvent(~, y, availableVolume)
%RESERVOIREVENT Terminate integration when the reservoir is spent.
    value = availableVolume - y(2);
    isTerminal = 1;
    direction = -1;
end
