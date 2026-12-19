# TRANSPORT — INDEPENDENT NUMERICAL IMPLEMENTATION (NOT CFD)

This re-cites a real result already produced in Stage 6 (`matlabOdeReferenceModel.m`, test 26 of 29,
"MATLAB ODE reference"), formalized here under Stage 7's CFD-adjacent heading because it is the closest
this project can honestly get to an independent numerical treatment of the transport physics without an
actual CFD solver, which is confirmed unavailable (see `ANSYS_CFD_STATUS.md`).

## What this is
An independent ODE45 (adaptive Runge-Kutta) time integration of the same lubrication-flow governing
equation the project's closed-form/marching `TransportModel.m` solves, implemented as a second, separate
numerical path rather than reusing the marching integrator's own code.

## What this is explicitly NOT
Not a CFD simulation. There is no mesh, no discretized Navier-Stokes or lubrication PDE over a spatial
domain, no pressure/velocity field solved on a grid. It is a 0-D/1-D ODE integration of the same
front-position ODE the project already derives analytically — a genuine but narrow independent check,
not a substitute for the CFD component of Stage 7.

## Objective
Confirm the L-marching closed-form integrator used throughout Phases 6-8 agrees with an independently
implemented adaptive ODE solve of the same governing equation.

## Real result (Stage 6, re-cited)
```
MATLAB ODE reference   agrees with the closed form to 8.03e-09; labelled MATLAB ODE REFERENCE, not
Simulink
```
(from `validation/matlabOdeReferenceModel.m`, `reference.closedFormError < 1e-4` and
`reference.fillLengthError < 1e-6` both asserted and passed in the executed test suite.)

## Acceptance criterion and verdict
Test assertion: closed-form error < 1e-4 relative, fill-length error < 1e-6 relative. Both passed with
large margin (actual closed-form agreement ~8e-9). **PASS.**

## Standing gap this does not close
Stage 7's CFD component (release transport, crack filling, fluid movement, pressure, viscosity,
capillary effects modeled by an actual CFD solver) remains **NOT EXECUTED**. This ODE cross-check only
confirms two MATLAB-side numerical integration schemes agree with each other, not that either agrees
with a real fluid-mechanics simulation or with experiment.
