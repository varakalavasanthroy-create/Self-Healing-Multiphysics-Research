"""One diagnosis-driven correction per affected benchmark, within six attempts."""
import argparse
import math
import hashlib

from common import HERE, load, save, sha
from build_basic_benchmarks import write_case


def corrected(name):
    source = HERE / "BENCHMARKS" / name
    payload = load(source / "INPUT.json")
    deck = (source / "case.inp").read_text(encoding="ascii").splitlines()
    if sha(source / "case.inp") != payload["deck_sha256"]:
        raise ValueError("Source benchmark input hash discrepancy")
    if name == "FLAT_CYCLE":
        if deck.count("R,1,,,1,-5e-10") != 1:
            raise ValueError("Incorrect flat pair source")
        slot = deck.index("R,1,,,1,-5e-10")
        # CONTA174 real constant 23 is TNOP. Negative input is absolute.
        deck.insert(slot+1,"RMODIF,1,23,-1e-6")
        key = "FLAT_CYCLE_TNOP"
        diagnosis = "Saved stat2 and -4.25 MPa during unloading, consistent with default TNOP allowing tensile retention. Set absolute TNOP 1 Pa to the frozen pressure limit. Geometry, mesh, pressure and displacement path unchanged."
    else:
        E = payload["material"]["E_Pa"]
        nu = payload["material"]["nu"]
        R = payload["sphere_radius_m"]
        delta = payload["indentation_m"]
        force_N = 4*E/(1-nu**2)*math.sqrt(R)*delta**1.5/3
        slot = deck.index("EQSLV,SPARSE")
        deck.insert(slot+1,f"CNVTOL,F,{force_N/1e6:.17e},1e-5,2,1e-12")
        key = "HERTZ_N08_EQUIL"
        diagnosis = "Read-only native POST1 revealed a bottom-to-pilot reaction discrepancy at the default 50 N force convergence criterion. Use physical Hertz load scale and 1e-5 force tolerance. Stiffness, mesh, loading and benchmark criteria unchanged."
    deck.insert(deck.index("/EXIT,NOSAVE"),"SAVE")
    doc = {
        "source_case": name, "source_deck_sha256": payload["deck_sha256"],
        "native_FE_hypothesis": diagnosis, "review_of_A01_native_POST1_sha256": sha(HERE/"NATIVE_READONLY/A01/probe.out"),
        "scientific_criteria_sha256_unchanged": sha(HERE/"FROZEN_REVISED_ACCEPTANCE_CRITERIA.json"),
    }
    save(HERE/"BENCHMARK_CORRECTIONS"/(key+".json"),doc)
    return write_case(key,deck,{**payload,**doc})


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("name",choices=("FLAT_CYCLE","HERTZ_N08"))
    print(corrected(p.parse_args().name))

