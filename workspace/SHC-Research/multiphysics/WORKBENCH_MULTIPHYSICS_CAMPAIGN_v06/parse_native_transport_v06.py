"""Interpret Fluent's implicit-VOF terminal rows, including its phase residual."""
import re


def implicit_endpoint(transcript, expected_time=16.5e-9, limit=1e-5):
    terminal = re.compile(r"Flow time =\s*([\d.e+-]+)s, time step =\s*(\d+)",re.I)
    previous_end = 0
    for match in terminal.finditer(transcript):
        if abs(float(match[1])-expected_time) >= 1e-15:
            previous_end = match.end()
            continue
        block = transcript[previous_end:match.start()]
        if not re.search(r"iter\s+continuity\s+x-velocity\s+y-velocity\s+vf-phase-2",block):
            raise ValueError("Missing implicit-VOF residual column")
        number = r"(\d\.\d+e[+-]\d+)"
        row = re.compile(r"^\s*(\d+)\s+"+r"\s+".join([number]*4)+r"\s+\d+:\d+:\d+\s+(\d+)[ \t]*$",
                         re.M|re.I)
        rows = list(row.finditer(block))
        if not rows:
            raise ValueError("No residuals at this native time")
        last = rows[-1]
        iteration = int(last[1])
        residuals = [float(last[k]) for k in range(2,6)]
        marked = bool(re.search(rf"!\s+{iteration}\s+solution is converged",block[last.end():],re.I))
        return {"step": int(match[2]), "time_s": float(match[1]), "last_iteration": iteration,
                "iteration_delta": iteration-int(rows[0][1]),
                "residual_names": ["continuity","x-velocity","y-velocity","vf-phase-2"],
                "residuals": residuals, "terminal_converged_marker": marked,
                "passed": marked and all(r <= limit for r in residuals[:3])}
    raise ValueError("Implicit-VOF observed time does not match")
