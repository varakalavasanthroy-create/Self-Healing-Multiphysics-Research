"""Refine the frozen manufactured cracked-prism problem without changing its loads."""

import argparse
import importlib.util
import sys
from contextlib import contextmanager
from functools import lru_cache

from common import BASE, HERE, data, new_deck, safe, sha


def load_from(path, alias):
    spec = importlib.util.spec_from_file_location(alias, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@contextmanager
def module_aliases(**aliases):
    absent = object()
    old = {name: sys.modules.get(name, absent) for name in aliases}
    sys.modules.update(aliases)
    try:
        yield
    finally:
        for name, module in old.items():
            if module is absent:
                sys.modules.pop(name, None)
            else:
                sys.modules[name] = module


@lru_cache(maxsize=1)
def legacy():
    """Use actual sealed 6C5 field, load and projection functions in their original namespaces."""
    stage = BASE if (BASE / "DELIVERED_MANIFEST.json").is_file() else HERE / "BASELINE" / "v20261118_06C5"
    seal = {r["path"]: r["sha256"] for r in data(stage / "DELIVERED_MANIFEST.json")}
    def trusted(file, alias):
        path = safe(stage, file)
        if sha(path) != seal[file]:
            raise ValueError("Historic numerical source changed: " + file)
        return load_from(path, alias)
    old_common = trusted("common.py", "s6c5_common")
    with module_aliases(common=old_common):
        basic = trusted("build_basic_benchmarks.py", "s6c5_basic")
        lift = trusted("lifting.py", "s6c5_lifting")
        with module_aliases(build_basic_benchmarks=basic, lifting=lift):
            maker = trusted("build_cracked_benchmark.py", "s6c5_prism")
            with module_aliases(build_cracked_benchmark=maker):
                evaluator = trusted("evaluate_cracked_benchmark.py", "s6c5_prism_eval")
    maker.HERE = stage
    return maker, evaluator


def build(scale, opening_only=False):
    maker, _ = legacy()

    def new_prism(_name, apdl, meta):
        scenario = "Same manufactured continuum loads and SOLID185/CONTA175 settings with matched refined Q1 geometry."
        if opening_only:
            # A separate path-independent terminal load check avoids repeating the qualified ramp.
            start = next(i for i, line in enumerate(apdl) if line.startswith(("D,", "*DIM,dtab")))
            apdl = apdl[:start]
            for (n, axis), value in zip(meta["support_DOFS"], meta["prescribed_displacements_m"][-1]):
                apdl.append(f"D,{n},{('UX','UY','UZ')[axis]},{value:.16e}")
            for n, force in enumerate(meta["applied_forces_N_by_time"][-1]):
                for a, value in enumerate(force):
                    if n > 0 and abs(value) > 1e-14:
                        apdl.append(f"F,{n},{('FX','FY','FZ')[a]},{value/1e6:.16e}")
            apdl.extend(["FINISH","/SOLU","ANTYPE,STATIC","NLGEOM,OFF","EQSLV,SPARSE","NROPT,FULL",
                         "CNVTOL,F,2e-6,1e-5,2,1e-12","AUTOTS,ON","TIME,3","NSUBST,8,128,4","NEQIT,40",
                         "OUTRES,ALL,LAST","SOLVE","SAVE","FINISH","/EXIT,NOSAVE"])
            scenario = "Same terminal manufactured continuum force and boundary field applied directly. Static reopening verification without the previous ramp. Same small-strain formulation and contact tolerance."
        apdl.insert(0, "/BATCH")
        i = apdl.index("FINISH")
        apdl.insert(i, "/GOPR")
        apdl.insert(1, "/NOPR")
        return new_deck(f"PRISM_H{scale}" + ("_OPEN" if opening_only else ""), apdl, {
            **meta, "family": "PRISM", "units": "m,MN,MPa",
            "native_load_step_solve_commands": 1,
            "baseline_reference_implementation_sha256": sha(BASE / "build_cracked_benchmark.py"),
            "native_solver_scenario": scenario, "opening_only": opening_only,
        })

    maker.write_case = new_prism
    return maker.build(scale)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("scale", type=int, choices=(2, 3))
    p.add_argument("--opening-only", action="store_true")
    a = p.parse_args()
    print(build(a.scale, a.opening_only))
