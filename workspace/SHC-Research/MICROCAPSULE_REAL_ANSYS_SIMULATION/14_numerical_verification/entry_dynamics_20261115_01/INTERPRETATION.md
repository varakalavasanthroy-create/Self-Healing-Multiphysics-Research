# Entry-dynamics diagnostic

Date2026-11-15. SourceCFD01_L0_A07; actual Fluent2026R1 fields read without a
solver launch. All31 saved NPZ source hashes were checked. Input values are read
from the native setup, not replaced with literature values.

CSV columns prefixed actual are calculated from the saved cell fields. Interface
speeds and bulk inventory advance describe different quantities. High localized
velocity does not demonstrate a large net volume entering the crack. Cell-area
weighted pressure means are diagnostics, not a face-flux conservation proof.

The two ideal columns are separate mathematical references, NOT simulated
capsule states. For an ideal infinite constant-aperture slit with a constant
reservoir pressure, negligible gas resistance and static wetting:
C=h*gamma*cos(theta)/(3*mu), [C]=m2/s; x_LW=sqrt(C*t).
Including ideal liquid inertia gives tau=rho*h2/(12*mu), [tau]=s, and
x2=C*(t-tau*(1-exp(-t/tau))) with x(0)=0 and initially zero momentum.
Small t/tau is evaluated by its series to avoid subtraction cancellation.
The implemented zero-time and inertial-upper-bound checks passed.

The actual finite-capsule/neck/gas-access problem is NOT this ideal slit. Its
deviation cannot alone identify a bug, establish validation, or justify changing
contact angle. Finite geometry, contact-line behaviour and discretization remain
candidate influences requiring native controlled studies. No root cause is
claimed, no parameter was tuned and the original4um screen remains FAILED.

PyFluent Settings APIs generally use SI units; their floating-point setting must
not be confused with a degrees-valued TUI input. The preserved pi/3 value is
consistent with the intended60degree SI interpretation, but a future native
state_with_units check should confirm this specific setting before any change.
Official documentation:
https://fluent.docs.pyansys.com/version/stable/user_guide/units.html
https://ansyshelp.ansys.com/public/Views/Secured/corp/v261/en/flu_ug/flu_ug_sec_multiphase_setup.html

Rupture strength, catalyst kinetics and healed-region properties cannot be
identified from these hydrodynamic fields. No rupture/cure/recovery prediction
was executed or approved by this diagnostic.
