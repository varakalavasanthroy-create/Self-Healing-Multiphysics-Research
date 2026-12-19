"""Reject stale convergence messages echoed before advancing a Fluent step."""
import re


TERMINAL = re.compile(r"Flow time = ([\de.+-]+)s, time step = (\d+)", re.I)
ITERATION = re.compile(
    r"^\s*(\d+)\s+(\d+\.\d+e[+-]\d+)\s+(\d+\.\d+e[+-]\d+)\s+(\d+\.\d+e[+-]\d+)\s+\d+:\d+:\d+\s+(\d+)",
    re.M | re.I,
)


def terminal_step(transcript, expected_time, criteria=1e-5):
    """Require residual and terminal iteration-specific convergence together."""
    previous = 0
    for end in TERMINAL.finditer(transcript):
        if abs(float(end[1])-expected_time) < 1e-13:
            block = transcript[previous:end.start()]
            numbers = list(ITERATION.finditer(block))
            if not numbers:
                raise ValueError("No iteration table for expected physical endpoint")
            endrow = numbers[-1]
            residuals = [float(endrow[i]) for i in (2,3,4)]
            marker = bool(re.search(rf"!\s+{endrow[1]}\s+solution is converged", block[endrow.end():], re.I))
            final_iteration = int(endrow[1])
            actual_updates = (final_iteration-int(numbers[0][1]) + (1 if len(numbers)==1 else 0))
            return dict(step=int(end[2]), time_s=float(end[1]), last_iteration=final_iteration,
                        iteration_delta=actual_updates,residuals=residuals,terminal_converged_marker=marker,
                        passed=marker and all(r<=criteria for r in residuals))
        previous = end.end()
    raise ValueError("Expected physical timestep is absent from the transcript")
