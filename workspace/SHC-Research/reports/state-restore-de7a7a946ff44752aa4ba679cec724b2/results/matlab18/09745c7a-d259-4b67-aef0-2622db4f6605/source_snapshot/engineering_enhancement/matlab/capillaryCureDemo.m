function runs = capillaryCureDemo()
%CAPILLARYCUREDEMO Synthetic verification examples, NOT a material calibration.
    p.shape='constant'; p.x0=200e-6; p.xEnd=2e-3;
    p.width=40e-6; p.aperture=5e-6; p.availableVolume=2e-14;
    p.mu0=8e-3; p.gamma=.032; p.thetaDeg=25;
    % Cylindrical opening: geometric resistance 8*l/(pi*r^4), units m^-3.
    % Opening dimensions here are illustrative, not measured rupture geometry.
    p.inletResistanceGeometry=8*2.38e-6/(pi*(2e-6)^4);
    p.supplyPressureGauge=0; p.temperatureK=298.15; p.timeEnd=1;
    p.kinetics=struct('A1',0,'A2',0,'E1',0,'E2',0,'m',1,'n',1, ...
        'alpha0',0,'alphaGel',.7,'viscosityExponent',0);
    runs.uncured=simulateCapillaryCure(p);
    % Artificial fast cure deliberately challenges the solver and gel event.
    p.kinetics.A1=100; p.kinetics.viscosityExponent=2;
    runs.syntheticCure=simulateCapillaryCure(p);
    runs.note='Both parameter sets are illustrative software cases. A1=100 s^-1 is NOT a DCPD or epoxy/TETA measurement.';
end
