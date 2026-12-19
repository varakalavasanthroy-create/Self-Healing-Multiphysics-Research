"""Audit saved straight-vent meniscus fields without starting Fluent."""
import json
from pathlib import Path
import re

import h5py
import numpy as np

from meniscus_geometry_v07 import FOLDER, HEIGHT, LOWER, RADIUS, UPPER, digest


def read(stem):
    with np.load(stem.with_suffix(".npz")) as raw:
        field = {key:raw[key] for key in raw}
    with h5py.File(str(stem)+".cas.h5","r") as native, h5py.File(str(stem)+".dat.h5","r") as solution:
        mesh = native["meshes/1"]
        zones = mesh["faces/zoneTopology"]
        names = zones["name"][0].decode().split(";")
        area = mesh["nodes/coords/1"][:]
        face_nodes = mesh["faces/nodes/1/nodes"][:].reshape(-1,2).astype(int)-1
        face_owners = mesh["faces/c0/1"][:].astype(int)-1
        interior_neighbors = mesh["faces/c1/1"][:].astype(int)-1
        vertices = area[face_nodes]
        centers = vertices.mean(axis=1)
        cxy = np.zeros((len(field["xy_m"]),2))
        counts = np.zeros(len(cxy))
        np.add.at(cxy,face_owners,centers)
        np.add.at(counts,face_owners,1)
        np.add.at(cxy,interior_neighbors,centers[:len(interior_neighbors)])
        np.add.at(counts,interior_neighbors,1)
        assert np.all(counts==3)
        cxy /= counts[:,None]
        assert np.allclose(cxy,field["xy_m"],rtol=0.,atol=1e-12)
        normal = np.column_stack((vertices[:,1,1]-vertices[:,0,1],vertices[:,0,0]-vertices[:,1,0]))
        oriented = np.einsum("ij,ij->i",normal,centers-cxy[face_owners])
        assert np.all(oriented!=0)
        normal *= np.sign(oriented)[:,None]
        stored = solution["results/1/phase-1/faces"]
        # CFF phase-1 is the mixture here, with shared pressure and velocity in its
        # cell group. CFF phase-2 and phase-3 carry complementary phase fractions.
        assert {"SV_P","SV_U","SV_V"} <= set(solution["results/1/phase-1/cells"])
        assert all("SV_VOF" in solution["results/1/"+phase+"/cells"] for phase in ("phase-2","phase-3"))
        flux = stored["SV_FLUX/1"][:]
        advected = stored["SV_VFLUX/1"][:]
        previous = stored["SV_VFLUX_M1/1"][:]
        assert all(len(a)==len(centers) for a in (flux,advected,previous))
        start = int(stored["SV_U/1"].attrs["minId"][0])-1
        bvel = np.column_stack((stored["SV_U/1"][:],stored["SV_V/1"][:]))
        assert len(bvel)==len(normal[start:]) and start==len(interior_neighbors)
        kinematic_outward = np.zeros(len(centers))
        kinematic_outward[start:] = np.einsum("ij,ij->i",bvel,normal[start:])
        stats = {}
        for name, b, e in zip(names,zones["minId"][:],zones["maxId"][:]):
            sl = slice(int(b)-1,int(e))
            result = {key:{"nonzero":int(np.count_nonzero(seq[sl])),
                           "native_order_net":float(seq[sl].sum()),
                           "native_order_L1":float(abs(seq[sl]).sum()),
                           "native_min_max":[float(seq[sl].min()),float(seq[sl].max())]}
                      for key,seq in (("SV_FLUX",flux),("SV_VFLUX",advected),("SV_VFLUX_M1",previous))}
            if name!="interior":
                result["face_velocity_dot_outward_area"] = {
                    "signed_kinematic_volume_rate_m2_s":float(kinematic_outward[sl].sum()),
                    "L1_kinematic_volume_rate_m2_s":float(abs(kinematic_outward[sl]).sum())}
            stats[name] = result
        res = None
        if "results/residuals/phase-1/continuity" in solution:
            hist = solution["results/residuals/phase-1/continuity"]
            z = hist["data"][:]
            i = hist["iterations"][:]
            if len(z):
                raw,scale = map(float,z[-1,:2])
                assert scale>0
                res = {"iteration":int(i[-1]),"continuity_raw_history_column":raw,
                       "saved_global_continuity_scale":scale,"scaled_continuity":raw/scale,
                       "history_initial_five_max_raw":float(z[:5,0].max())}
    name = "phase2_SV_VOF_CURVATURE"
    x,y = field["xy_m"].T/HEIGHT
    a = field["alpha"]
    mixed = (a>.01)&(a<.99)&(x>LOWER-.7)&(x<UPPER+.55)
    wall = mixed&(abs(y)>.425)
    k_error_sq = (abs(field[name]) * HEIGHT * RADIUS - 1.)**2
    return field, {"time_s":float(field["time_s"]),"residual_history":res,"CFF_face_diagnostics":stats,
                   "mixed_curvature_samples":int(mixed.sum()),"mixed_wall_curvature_samples":int(wall.sum()),
                   "fraction_squared_curvature_error_within_1p5um_of_wall":float(k_error_sq[wall].sum()/k_error_sq[mixed].sum()),
                   "native_phi_cell_arrays":{"CFF_CAS_SHA256":digest(Path(str(stem)+".cas.h5")),
                                             "CFF_DAT_SHA256":digest(Path(str(stem)+".dat.h5")),
                                             "NPZ_SHA256":digest(stem.with_suffix(".npz"))}}


def audit(prefix, source, endpoint, outcome):
    old, initial = read(source)
    new, terminal = read(endpoint)
    expected = json.loads(outcome.read_text(encoding="utf-8"))
    if "terminal" in expected:
        residuals = expected["terminal"]["residuals"]
        assert abs(terminal["residual_history"]["scaled_continuity"]/residuals[0]-1)<1e-5
    variables = ("alpha","net_mass_flux","liquid_net_flux","gas_net_flux","density","velocity_m_s","pressure_Pa")
    change = {k:{"identical":bool(np.array_equal(old[k],new[k])),
                 "max_absolute_change":float(abs(old[k]-new[k]).max())} for k in variables}
    result = {"scope":"Same straight-vent stationary reference. Native CFF face variables and pressure are snapshots.",
              "start":initial,"end":terminal,"native_field_changes":change,
              "interpretation":"SV_VFLUX is a separate mixture face field, while SV_FLUX is the mass-flux storage exposed by the native phase sampler. Face-speed dot outward area is a reconstructed kinematic volume rate. None supplies a documented time-integrated per-phase VOF flux from the internal advection update."}
    target=FOLDER/prefix
    with target.open("x",encoding="utf-8") as out:
        json.dump(result,out,indent=2)
    print(f"{target.name} verified through {terminal['time_s']*1e9:.3g} ns")


def timing_check():
    first, second = FOLDER/"CASE", FOLDER/"FIXTURE_TRANSPORT_01"
    native_controls = json.loads((first/"INITIAL_SETTINGS_AND_READBACK.json").read_text(encoding="utf-8"))
    controls = native_controls["controls"]
    rho_g = controls["fluid_materials"]["phase-1"]["density"]["value"]
    with (h5py.File(first/"endpoint.dat.h5","r") as start,
          h5py.File(second/"endpoint.dat.h5","r") as end,
          h5py.File(second/"endpoint.cas.h5","r") as native):
        zones = native["meshes/1/faces/zoneTopology"]
        earlier = start["results/1/phase-1/faces/SV_VFLUX/1"][:]
        later = end["results/1/phase-1/faces/SV_FLUX/1"][:]
        gas_earlier_native = start["results/1/phase-2/faces/SV_VOF/1"][:]
        liquid_later_native = end["results/1/phase-3/faces/SV_VOF/1"][:]
        report = {}
        names = zones["name"][0].decode().split(";")
        for name, b,e in zip(names,zones["minId"][:],zones["maxId"][:]):
            if name not in ("gas_vent","crack_exit"):
                continue
            sl = slice(int(b)-1,int(e))
            assert np.array_equal(gas_earlier_native[sl],np.ones(len(earlier[sl])))
            assert np.array_equal(liquid_later_native[sl],np.zeros(len(later[sl])))
            difference = later[sl]-rho_g*earlier[sl]
            assert not np.any(difference)
            report[name] = {"registered_gas_only_faces":len(difference),
                            "max_abs_difference_mass_rate_kg_s_per_m":float(abs(difference).max()),
                            "signed_mass_rate_from_later_native_SV_FLUX_kg_s_per_m": float(later[sl].sum())}
        raw = native["settings/Rampant Variables"][0].decode(errors="replace")
        smoothing = dict(re.findall(r"^\((vof/surf-tens/(?:curv-smooth|smooth)[^\s]*|mp/dynamic-contact-angle\?|curvature-correction\?) ([^\r\n]*)\)$",raw,re.M))
        assert smoothing["vof/surf-tens/curv-smooth?"] == "#f"
        assert smoothing["vof/surf-tens/curv-smooth/w-adh?"] == "#f"
    phase = json.loads((second/"PHASE_FLUX_EVIDENCE.json").read_text(encoding="utf-8"))["cell_balance"]["phases"]
    contrasts = {p:{rule: values["quadrature"][rule] for rule in ("left","right","trapezoid")}
                 for p,values in phase.items()}
    result = {"interval_s":[1.5e-9,3e-9],"native_CFF_boundary_phase_mapping":report,
              "native_CURVATURE_settings":smoothing,"numerically_verified_endpoint_rule":contrasts,
              "scope":"The right endpoint stored mass flux matches the previous kinematic face field on the gas-only outlets, and the right endpoint rule closes the phase storage update in each cell on this one first-order explicit fixture step.",
              "limits":"This identifies timing for the measured fixture. It does not expose the solver's internal stage or time-integrated per-phase accumulator, establish general equivalence, or qualify A03."}
    with (FOLDER/"NATIVE_MENISCUS_TRANSPORT_TIMING.json").open("x",encoding="utf-8") as out:
        json.dump(result,out,indent=2)


if __name__ == "__main__":
    import argparse
    options = argparse.ArgumentParser(description=__doc__)
    options.add_argument("--source",type=Path,default=FOLDER/"CASE/initial")
    options.add_argument("--endpoint",type=Path,default=FOLDER/"CASE/endpoint")
    options.add_argument("--outcome",type=Path,default=FOLDER/"CASE/EXECUTION.json")
    options.add_argument("--report",default="NATIVE_MENISCUS_READBACK_1P5NS.json")
    options.add_argument("--timing-only",action="store_true")
    args = options.parse_args()
    if args.timing_only:
        timing_check()
    else:
        audit(args.report,args.source,args.endpoint,args.outcome)
