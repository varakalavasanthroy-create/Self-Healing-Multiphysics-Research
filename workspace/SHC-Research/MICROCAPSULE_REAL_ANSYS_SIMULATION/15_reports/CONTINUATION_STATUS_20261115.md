# Native capsule workflow continuation, 2026-11-15

## Completed and recovered

CFD01_L1_A02 actually completed1200native Fluent physical steps to9us.
Its outer reporting flow failed on a NumPy boolean during JSON serialization;
the native solve did not fail. The original stale receipt and failure logs remain
preserved. Serialization now explicitly converts that comparison to Python bool.

Prefect recovery804b6026-ce0b-4fc4-ba13-ed7316edcf17 independently re-read all
saved hashes, boundary-flux samples and common-time histories without starting
another solver. Results:
`14_numerical_verification/isolated_time_recovery_20261115_01/RESULT.json` and
`COMMON_TIME_COMPARISON.csv`.

The maximum relative global liquid mass residual is3.57072e-13. At9us, crack
liquid volumes differ by0.15041% between5ns and7.5ns on the same refined mesh
with2CPU. This is a two-level sensitivity observation, not formal convergence.
The candidate crack filling fraction is0.0000648610, or0.00648610%. Its
volume-equivalent crack length is0.0129761um, below the original4um screen.
That failed screen remains unchanged. Neither calibration nor experimental
validation has been established.

## Ready native-field animation

The enlarged-view MP4 finished successfully after the numerical job released
the resource slot:

`12_animation_videos/native_pixel_diagnostic_v1/fluent_capsule_release_straight_DIAGNOSTIC.mp4`

It uses the completed CFD01_L0_A07 source dataset:31native states from0to30us.
The overview and opening panels are resized/cropped Fluent pixels, not generated
fluid fields. The31decoded video frames passed source-image comparison, with
maximum mean RGB difference2.56574/255 against the prespecified3/255 encoding
limit. This encoding limit is not a numerical-accuracy limit. Its original
resolution gate remains FAILED and is visible in every frame. Source DAT/image
hashes, physical times, pixel tests and reproduction tests remain beside the video.

The existing private dashboard enumerates the completed MP4 automatically and
retains its recorded-state slider. No new network endpoint or public sharing was
enabled by this continuation.

## Further numerical continuation

The first attempt to continue the refined10us saved state was refused BEFORE
starting a solver because an ANSYS261.exe process became active. Refused run:
baefedbd-e3f0-4edb-b5b0-e880d52b95ff. No scientific outputs from that attempt
are claimed; no other application was interrupted.

A bounded Prefect wait flow is recorded at:
`14_numerical_verification/refined_continuation_queue_20261115_01/RESULT.json`
with IDd722b4e3-4cc9-4fa5-b762-8990cb729dbb. It waits up to1hour for engineering
applications to finish, then requests one guarded continuationCFD01_L1_A04 from
CFD01_L1_A01, additional1200steps at unchanged5ns to16us. The existing resource
lock and active-process check run again before launch. It neither stops other
processes nor automatically retries a refused or failed solver operation. Read
the live receipt for current state; waiting is not running a simulation.

No other crack case was launched or falsely marked complete. Mechanical shell
rupture, cure and fracture recovery remain blocked by compatible target-data
and model-approval requirements. Their absence does not block the separately
labelled prescribed-opening CFD work.
