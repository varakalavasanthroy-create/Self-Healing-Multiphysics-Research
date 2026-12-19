"""Plot native samples against independently calculated references."""
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from verify_campaign import HERE, json_at, rows


def main():
    mat = json_at(HERE/"MATLAB_REFERENCE_RESULTS.json")
    hertz = rows(HERE/"HERTZ_NATIVE_CONTACT_TRACE.csv")
    prism = rows(HERE/"PRISM_POSITIVE_NATIVE_CONTACT.csv")
    residual = json_at(HERE/"INTEGRATION_NUMERICAL_CHECKS.json")

    def array(table, key):
        return np.array([float(row[key]) for row in table])

    figure, axes = plt.subplots(1, 3, figsize=(13, 3.9), layout="constrained")
    axis = axes[0]
    radius = np.linspace(0, 25, 400)
    a = 1e6*mat["hertz"]["axisym_radius_m"]
    p_ref = mat["hertz"]["peak_Pa"]/1e6 * np.sqrt(np.maximum(0, 1-(radius/a)**2))
    axis.plot(radius, p_ref, color="#903C5A", label="MATLAB Hertz")
    axis.scatter(1e3*array(hertz, "r_mm"), array(hertz, "pressure_MPa"), s=13,
                 color="#087D8B", alpha=.8, label="Mechanical N08")
    axis.set(xlabel="Radial position (µm)", ylabel="Normal pressure (MPa)", xlim=(0, 25),
             title="Hertz pressure trace")
    axis.legend(fontsize=8)

    axis = axes[1]
    x = np.linspace(-1, 0, 300)
    axis.plot(x, mat["prism"]["reference_max_nm"]*x*x, color="#903C5A", label="MATLAB profile")
    axis.scatter(array(prism, "x_mm"), array(prism, "paired_nm"), s=10, alpha=.48,
                 color="#087D8B", label="Mechanical paired nodes")
    axis.set(xlabel="Crack-face position (mm)", ylabel="Normal opening (nm)",
             title="Positive-opening prism")
    axis.legend(fontsize=8)

    axis = axes[2]
    trials = [residual[k] for k in ("pressure_amg", "half_step")]
    dt = [f'{r["time_step_s"]*1e9:g} ns' for r in trials]
    axis.bar(dt, [r["terminal_continuity"]*1e5 for r in trials], color="#B25155", width=.52)
    axis.axhline(1, color="#343A42", ls="--", label="Frozen tolerance")
    axis.set(xlabel="Fluent timestep", ylabel="Scaled continuity (×10⁻⁵)", ylim=(0, 2),
             title="Failed Fluent endpoint, 16.5 ns")
    axis.legend(fontsize=8)
    figure.savefig(HERE/"NATIVE_REFERENCE_COMPARISONS.png", dpi=160)


if __name__ == "__main__":
    main()
