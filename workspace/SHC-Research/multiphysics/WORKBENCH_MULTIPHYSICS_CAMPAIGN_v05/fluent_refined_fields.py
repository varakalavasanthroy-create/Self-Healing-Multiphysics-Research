"""Read native Fluent cell and face data using the conforming local mesh."""
import numpy as np
from scipy.spatial import cKDTree


class RefinedFields:
    def __init__(self, solver, grid):
        self.solver = solver
        self.sv = solver.fields.solution_variable_data
        with np.load(grid/"circle_cell_fractions.npz") as data:
            self.points = data["points"]
            self.centers = data["centers"]
            self.areas = data["areas"]
        with np.load(grid/"faces.npz") as data:
            self.faces = {int(zone):data[zone] for zone in data.files}
        self.ordered = self.registration(self.centers,self.values("SV_CENTROID").reshape(-1,2))
        assert np.allclose(self.values("SV_VOLUME")[self.ordered],self.areas,rtol=1e-6,atol=1e-20)

    @staticmethod
    def registration(indices, observed):
        distance, native_to_stored = cKDTree(indices).query(observed)
        assert distance.max() < 1e-13 and len(np.unique(native_to_stored)) == len(indices) == len(observed)
        return np.argsort(native_to_stored)

    def values(self, variable, zone="fluid", domain="mixture"):
        return np.asarray(self.sv.get_data(variable_name=variable,zone_names=[zone],domain_name=domain)[zone])

    def capture(self, controls):
        order = self.ordered
        alpha = self.values("SV_VOF",domain="phase-2")[order]
        assert np.isfinite(alpha).all() and alpha.min() >= -1e-8 and alpha.max() <= 1+1e-8
        densities = np.asarray([controls["fluid_materials"][key]["density"]["value"]
                                 for key in ("phase-1","phase-2")])
        velocity = np.column_stack([self.values(component)[order] for component in ("SV_U","SV_V")])
        zones = np.zeros(len(alpha),dtype=int)
        mixture,liquid = np.zeros(len(alpha)),np.zeros(len(alpha))
        outlets = {}
        for zone,name in ((3,"interior"),(6,"gas_vent"),(7,"crack_exit")):
            faces = self.faces[zone]
            centers = self.points[faces[:,:2]-1].mean(axis=1)
            position = self.registration(centers,self.values("SV_CENTROID",name).reshape(-1,2))
            normal = self.values("SV_AREA",name).reshape(-1,2)[position]
            owner, neighbor = faces[:,2]-1,faces[:,3]-1
            internal = neighbor >= 0
            direction = centers - self.centers[owner]
            direction[internal] = self.centers[neighbor[internal]] - self.centers[owner[internal]]
            orientation = np.sign((normal*direction).sum(axis=1))
            assert (orientation != 0).all()
            mf, lf, gf = [self.values("SV_FLUX",name,domain)[position]*orientation
                          for domain in ("mixture","phase-2","phase-1")]
            assert abs(mf-lf-gf).max() < 1e-12
            for field,flux in ((mixture,mf),(liquid,lf)):
                np.add.at(field,owner,flux)
                np.add.at(field,neighbor[internal],-flux[internal])
            if zone != 3:
                zones[owner] = zone
                outlets[name] = {key:float(value.sum()) for key,value in
                                 (("mixture",mf),("liquid",lf),("gas",gf))}
        fields = {}
        stored = {}
        for domain in ("mixture","phase-1","phase-2"):
            listed = self.solver.fields.solution_variable_info.get_variables_info(
                zone_names=["fluid"],domain_name=domain).solution_variables
            fields[domain] = [name for name in listed if "CURV" in name]
            for name in fields[domain]:
                data = self.values(name,domain=domain)[order]
                if data.shape == alpha.shape and np.isfinite(data).all():
                    stored[domain.replace("-","")+"_"+name] = data
        return {
            "time_s":float(self.solver.settings.solution.run_calculation.transient_controls.flow_time.get_state()),
            "xy_m":self.centers, "volume_per_depth_m2":self.values("SV_VOLUME")[order],
            "alpha":alpha, "pressure_Pa":self.values("SV_P")[order], "velocity_m_s":velocity,
            "density":densities[0]+(densities[1]-densities[0])*alpha,"constant_phase_densities":densities,
            "net_mass_flux":mixture,"liquid_net_flux":liquid,"outlet_zone":zones,**stored
        },outlets,fields
