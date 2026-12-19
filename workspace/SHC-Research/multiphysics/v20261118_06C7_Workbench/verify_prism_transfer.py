"""Validate a generated Mechanical input against the archived H3 terminal case."""
import argparse
from collections import Counter
import hashlib
import json
import math
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent / "v20261118_06C6/NATIVE/PRISM_H3_OPEN/case.inp"

def parse(path, workbench):
    records = [s.partition("!")[0].strip().lower() for s in path.read_text().splitlines()]
    nodes, solid, surface, point, loads = {}, {}, Counter(), Counter(), {}
    et = 1
    block = None
    for line in records:
        row = line.split(",")
        cmd = row[0]
        if workbench and cmd in {"nblock", "eblock"}:
            block = cmd
            continue
        if block:
            if line.startswith("("):
                continue
            if line.strip() == "-1":
                block = None
                continue
            values = line.split()
            if block == "nblock":
                nodes[int(values[0])] = tuple(map(float, values[1:4]))
            else:
                shape = tuple(map(int, values[1:]))
                if len(shape) == 8:
                    solid[int(values[0])] = shape
                elif len(shape) == 4:
                    surface[min(shape[i:]+shape[:i] for i in range(4))] += 1
            continue
        if cmd == "type" and row[1].isdigit():
            et = int(row[1])
        if not workbench and cmd == "n":
            nodes[int(row[1])] = tuple(float(x)*1000 for x in row[2:5])
        if cmd == "en":
            shape = tuple(map(int, row[2:]))
            if len(shape) == 1:
                point[shape[0]] += 1
            elif len(shape) == 4 and not workbench and et == 2:
                surface[min(shape[i:]+shape[:i] for i in range(4))] += 1
            elif len(shape) == 8 and not workbench and et == 1:
                solid[int(row[1])] = shape
        if cmd in {"d", "f"} and row[1].isdigit():
            value = float(row[3])
            if not workbench:
                value *= 1e3 if cmd == "d" else 1e6
            loads[(cmd, int(row[1]), row[2])] = value
    return nodes, solid, surface, point, loads, [re.sub(r"\s+", "", s) for s in records]

def compare(path):
    n0, e0, t0, c0, l0, _ = parse(SOURCE, False)
    n1, e1, t1, c1, l1, lines = parse(path, True)
    delta_x = max(abs(a - b) for i in n0.keys() & n1.keys() for a, b in zip(n0[i], n1[i]))
    shared = l0.keys() & l1.keys()
    # Workbench omits zero nodal forces. A missing zero constraint changes the problem.
    significant = {k for k in l0.keys() ^ l1.keys() if k[0] == "d" or
                   abs(l0.get(k, l1.get(k, 0))) > 1e-13}
    bad_values = [k for k in shared if not math.isclose(l0[k],l1[k],rel_tol=5e-9,abs_tol=5e-13)]
    expected = ("keyopt,2,2,4", "keyopt,2,15,1", "rmodif,2,4,-5e-7",
                "rmodif,2,24,-1e-6", "eqslv,sparse", "nsubst,8,128,4", "time,3.")
    checks = {"mesh_nodes":n0.keys()==n1.keys() and delta_x<1e-9,
              "solid_connectivity":e0==e1,"oriented_target_facets":t0==t1,
              "contact_nodes":c0==c1,"terminal_loads":not significant and not bad_values,
              "solver_settings":all(x in lines for x in expected) and lines.count("solve")==1}
    return {"pass":all(checks.values()),"checks":checks,"source_sha256": hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
            "mechanical_deck":path.name,"deck_sha256":hashlib.sha256(path.read_bytes()).hexdigest(),
            "nodes":len(n1),"solid_elements":len(e1),"target_facets":sum(t1.values()),"contact_nodes":sum(c1.values()),
            "max_coordinate_error_mm":delta_x,"unmatched_load_count":len(significant),
            "unmatched_load_examples":sorted(significant)[:10],"load_value_mismatches":len(bad_values),
            "missing_settings":[x for x in expected if x not in lines]}

if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("deck", type=Path)
    cli.add_argument("receipt", type=Path)
    args = cli.parse_args()
    result = compare(args.deck)
    with args.receipt.open("x") as f:
        json.dump(result, f, indent=2)
    print(json.dumps(result, indent=2))
    raise SystemExit(0 if result["pass"] else 1)
