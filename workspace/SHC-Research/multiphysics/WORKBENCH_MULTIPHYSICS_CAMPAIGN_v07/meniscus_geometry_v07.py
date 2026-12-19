"""Exact-area VOF initializer for a two-meniscus slug in the actual A03 vent."""
import json
from pathlib import Path
import sys

import numpy as np
from scipy.integrate import quad

HERE = Path(__file__).resolve().parent
V04 = HERE.with_name("WORKBENCH_MULTIPHYSICS_CAMPAIGN_v04")
V06 = HERE.with_name("WORKBENCH_MULTIPHYSICS_CAMPAIGN_v06")
sys.path.insert(0, str(V04))
from fluent_interface_audit import MESH, ROOT, digest, load_inputs

FOLDER = HERE/"FLUENT_STATIC_VENT_MENISCUS"
# Dimensionless axes divide native x and y by the measured vent height.
HEIGHT = 20e-6
LOWER, UPPER = -6.65, -5.10
HALF = .5
SIGMA, THETA = load_inputs()
RADIUS = HALF/np.cos(THETA)
CHORD = np.sqrt(RADIUS**2-HALF**2)
GAP_PRESSURE = SIGMA/(HEIGHT*RADIUS)


def profile(y):
    sag = np.sqrt(RADIUS**2-y*y)-CHORD
    return LOWER+sag, UPPER-sag


def crossing_breaks(intercept, slope, low, high):
    """Circle-line intersection ordinates for either analytic interface."""
    result = []
    for x_center in (LOWER-CHORD, UPPER+CHORD):
        a = 1+slope**2
        b = 2*slope*(intercept-x_center)
        c = (intercept-x_center)**2-RADIUS**2
        disc = b*b-4*a*c
        if disc > 0:
            result.extend(float(y) for y in ((-b-np.sqrt(disc))/(2*a),(-b+np.sqrt(disc))/(2*a))
                          if low < y < high)
    return result


def intersect(triangle):
    low, high = max(triangle[:,1].min(),-HALF), min(triangle[:,1].max(),HALF)
    if low >= high:
        return 0.
    edges = []
    breaks = [low, high, *[float(y) for y in triangle[:,1] if low < y < high]]
    for node, nxt in zip(triangle, np.roll(triangle,-1,axis=0)):
        if abs(nxt[1]-node[1]) < 1e-13:
            continue
        slope = (nxt[0]-node[0])/(nxt[1]-node[1])
        intercept = node[0]-slope*node[1]
        first,last = sorted([node[1],nxt[1]])
        edges.append((intercept,slope,first,last))
        breaks.extend(crossing_breaks(intercept,slope,max(first,low),min(last,high)))

    def span(y):
        a,b = profile(y)
        hits = [intercept+slope*y for intercept,slope,first,last in edges if first < y < last]
        if len(hits) != 2:
            raise ValueError("Invalid triangle section")
        return max(0., min(b,max(hits))-max(a,min(hits)))

    return quad(span,low,high,points=sorted(set(breaks))[1:-1],epsabs=2e-14,epsrel=1e-10)[0]


def prepare():
    frozen = V06/"A03_VOF_EACH_ITERATION_01/BASELINE_SETTINGS.json"
    native = json.loads(frozen.read_text(encoding="utf-8"))
    outlets = native["boundary"]["pressure_outlet"]
    assert set(outlets) == {"gas_vent","crack_exit"}
    assert all(outlet["phase"]["mixture"]["momentum"]["gauge_pressure"]["value"] == 0
               and outlet["phase"]["phase-2"]["multiphase"]["backflow_volume_fraction"]["value"] == 0
               for outlet in outlets.values())
    with np.load(MESH) as mesh:
        vertices = mesh["points"][mesh["triangles"]]/HEIGHT
        points = mesh["points"]/HEIGHT
        xyz = mesh["centres"]
        areas = mesh["areas"]
    assert len(areas)==14981
    wall = points[(points[:,0] <= -4.48) & np.isclose(abs(points[:,1]),HALF,rtol=0,atol=1e-10)]
    assert set(wall[:,1].round(11)) == {-HALF,HALF}
    assert wall[:,0].min() < LOWER < UPPER < wall[:,0].max()
    near = (vertices[:,:,0].min(axis=1) < UPPER)&(vertices[:,:,0].max(axis=1) > LOWER)
    assert np.max(abs(vertices[near,:,1])) <= HALF+1e-12
    alpha = np.zeros(len(areas))
    for index in np.flatnonzero(near):
        alpha[index]=intersect(vertices[index])*HEIGHT**2/areas[index]
    assert float(alpha.min()) >= -2e-12 and float(alpha.max()) <= 1+2e-12
    alpha = np.clip(alpha,0,1)
    alpha[alpha < 1e-12] = 0.
    alpha[alpha > 1-1e-12] = 1.
    expected = HEIGHT**2*(UPPER-LOWER - 2*(RADIUS**2*np.arcsin(HALF/RADIUS)-HALF*CHORD))
    actual = float(alpha@areas)
    assert abs(actual/expected-1) < 1e-10
    mixed = (alpha>1e-8)&(alpha<1-1e-8)
    assert mixed.sum()>25
    diagnostics = {
        "classification":"Independent stationary wetting-slug fixture on the unchanged full A03 native geometry.",
        "physical_distinction":"Finite liquid volume only in the straight vent, with gas on both sides at original 0 Pa outlets. Production checkpoint remains unchanged.",
        "fields": {"planar_dimension":2,"wall_contact_angle_rad":float(THETA),"surface_tension_N_m":SIGMA,
                   "vent_height_m":HEIGHT,"historical_crack_height_m":1e-5,"arc_radius_m":float(RADIUS*HEIGHT),
                   "uniform_liquid_gauge_Pa":float(-GAP_PRESSURE),"gas_minus_liquid_Pa":float(GAP_PRESSURE),
                   "straight_crack_gas_minus_liquid_Pa":float(2*GAP_PRESSURE),
                   "fluid_wall_contact_x_m":[LOWER*HEIGHT,UPPER*HEIGHT],
                   "meniscus_centreline_x_m":[float(x*HEIGHT) for x in profile(0.)]},
        "mesh_cells":len(areas),"mixed_initial_cells":int(mixed.sum()),
        "geometric_liquid_area_per_unit_depth_m2":float(expected),
        "initialized_liquid_area_per_unit_depth_m2":actual,
        "mesh_sha256":digest(MESH),"v06_boundary_receipt_sha256":digest(frozen)
    }
    FOLDER.mkdir()
    np.savez_compressed(FOLDER/"MENISCUS_INITIAL_GEOMETRY.npz",areas=areas,alpha=alpha,centres=xyz)
    (FOLDER/"MENISCUS_REFERENCE.json").write_text(json.dumps(diagnostics,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(diagnostics,indent=2))


if __name__=="__main__":
    prepare()
