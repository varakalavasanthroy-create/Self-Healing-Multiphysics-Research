"""Fail closed when a native transient solver stops or returns invalid fields."""
import math
import numpy as np
FATAL_PATTERNS=('floating point exception','divergence detected','compute processes interrupted','nan detected')
def validate_step(expected_time,observed_time,transcript,fields=None):
    """Both times in seconds. Call before accepting or saving a solution step."""
    if any(x in transcript.lower() for x in FATAL_PATTERNS):
        raise RuntimeError('Native Fluent failure marker; no further iteration permitted')
    if not math.isfinite(observed_time) or not math.isclose(expected_time,observed_time,rel_tol=1e-9,abs_tol=1e-14):
        raise RuntimeError('Native physical time differs from requested completed time')
    if fields is not None:
        for name,value in fields.items():
            if not np.isfinite(value).all():raise RuntimeError('Nonfinite native field '+name)
        alpha=np.asarray(fields['alpha'])
        if not alpha.size or alpha.min() < -1e-10 or alpha.max()>1+1e-10:
            raise RuntimeError('Empty or unbounded VOF')
    return True
