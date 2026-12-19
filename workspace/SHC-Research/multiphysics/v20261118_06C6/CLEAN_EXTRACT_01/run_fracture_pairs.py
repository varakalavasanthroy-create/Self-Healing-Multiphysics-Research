"""Sequentially execute the remaining four predeclared stationary references."""

from common import HERE, data
from fracture_results import aggregate, evaluate
from guarded_mapdl import execute


def main():
    for family in ("I","II"):
        center = data(HERE/"NATIVE"/f"FRACTURE_{family}_C"/"FRACTURE_STATE.json")
        if not all(all(v["checks"].values()) for v in center["states"].values()):
            raise RuntimeError(f"Central {family} reference has an unqualified native state")
        for side in ("L","R"):
            name=f"FRACTURE_{family}_{side}"
            execute(name)
            values=evaluate(name)
            if not all(all(v["checks"].values()) for v in values.values()):
                raise RuntimeError(f"Stop perturbation family on a failed native state: {name}")
    aggregate()


if __name__=="__main__":
    main()
