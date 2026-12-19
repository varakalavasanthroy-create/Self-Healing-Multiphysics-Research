"""Certify and sample the signed physical gap of the native paired TRI6 faces.

At a common projected point q the lower and upper preimages can differ.
Both in-plane displacement maps are contractions relative to the reference
plane when their displacement Lipschitz constants are below one. This gives
an inverse-distance bound and a sufficient full-face Bernstein gap check.
"""

import argparse
import csv
from dataclasses import dataclass
import hashlib
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.tri as mtri
import numpy as np


HERE = Path(__file__).resolve().parent
STAGE = HERE.parent / "v20261115_02"
BASE = STAGE / "runs/G01_C01_M1"
CASE = {0: "L0_A03", 1: "L1_A01"}
AXIS = [0, 2]
ADJACENT_EDGES = [(0, 1, 3), (1, 2, 4), (2, 0, 5)]
REF = np.array([[0., 0.], [1., 0.], [0., 1.], [.5, 0.], [.5, .5], [0., .5]])
COORD_ALLOWANCE = 2e-15  # engineering floating-data guard, not a FEM uncertainty


def polys(p):
    r, s = p.T
    return np.stack([r*0+1, r, s, r*r, r*s, s*s], axis=-1)


def deriv(p):
    r, s = p.T
    z, o = r*0, r*0+1
    return np.stack([np.stack([z,o,z,2*r,s,z], axis=-1),
                     np.stack([z,z,o,z,r,2*s], axis=-1)], axis=-2)


INTERPOLATION = np.linalg.inv(polys(REF))


def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def bernstein(values):
    """TRI6 vertex/mid-edge values -> degree-two Bernstein coefficients."""
    ctrl = values.copy()
    for i, j, k in ADJACENT_EDGES:
        ctrl[:, k] = 2.*values[:, k] - .5*(values[:, i] + values[:, j])
    return ctrl


def cell_certificates(opening, tangential, factor):
    """Sufficient cell bound with exact topological zeros."""
    b_open = bernstein(opening)
    b_tan = bernstein(tangential)
    nominal = b_open - factor*np.linalg.norm(b_tan, axis=-1)
    # A zero coefficient is exact if both source DOFs are identical. In this
    # caller the zeros are also checked to belong to shared front supports.
    zero = (b_open == 0) & (b_tan == 0).all(axis=-1)
    guarded = nominal - np.where(zero, 0., COORD_ALLOWANCE)
    return nominal, guarded, zero


@dataclass
class Sample:
    height: np.ndarray
    gradient: np.ndarray
    roundtrip_error: np.ndarray
    cell: np.ndarray


class Trace:
    def __init__(self, path, level):
        self.path = path
        self.level = level
        archive_path = path / "actual_aperture.npz"
        archive = np.load(archive_path)
        mesh_path = STAGE / "meshes" / f"L{level}" / "mesh.npz"
        mesh = np.load(mesh_path)
        self.xyz = mesh["xyz"]
        self.lo_ids, self.hi_ids = archive["lower_ids"]-1, archive["upper_ids"]-1
        self.shared = self.lo_ids == self.hi_ids
        self.ref = self.xyz[self.lo_ids]
        assert np.max(abs(self.ref-self.xyz[self.hi_ids])) < 1e-16
        assert np.max(abs(self.ref[...,1])) < 1e-16
        assert np.max(abs(self.ref[:,3:] - (self.ref[:,[0,1,2]]+self.ref[:,[1,2,0]])*.5)) < 1e-16
        xy = self.ref[...,AXIS]
        vertices = xy[:,:3]
        self.offset = vertices[:,0]
        basis = np.swapaxes(vertices[:,1:] - vertices[:,0,None], -1, -2)
        self.inverse = np.linalg.inv(basis)
        det = np.linalg.det(basis)
        self.xlo, self.zlo = xy.min(axis=(0,1))
        self.xhi, self.zhi = xy.max(axis=(0,1))
        self.front_x = float(mesh["tip_m"])
        assert abs(self.xhi - self.front_x) < 1e-16
        assert np.all(self.shared == np.isclose(xy[...,0], self.front_x, rtol=0, atol=1e-16))
        assert abs(np.sum(abs(det))/2 / ((self.xhi-self.xlo)*(self.zhi-self.zlo)) - 1) < 1e-12
        self.build_finder(vertices, det)
        native = path / "model.rst"
        export = path / "displacement.csv"
        configuration = read_json(path / "input.json")
        execution = read_json(path / "execution.json")
        transfer = read_json(path / "transfer.json")
        self.sources = {q.relative_to(STAGE).as_posix():sha(q) for q in (archive_path,mesh_path,native,export)}
        assert self.sources[mesh_path.relative_to(STAGE).as_posix()] == configuration["mesh_sha256"]
        assert self.sources[native.relative_to(STAGE).as_posix()] == transfer["source_rst_sha256"] == archive["source_rst_sha256"].item()
        assert self.sources[export.relative_to(STAGE).as_posix()] == execution["outputs"]["displacement.csv"]
        assert configuration["core_bulk_Pa"] == 1.5e9
        old = read_displacements(export, len(self.xyz))[0]
        assert np.max(abs(self.ref+old[self.lo_ids]-archive["lower_m"])) < COORD_ALLOWANCE
        assert np.max(abs(self.ref+old[self.hi_ids]-archive["upper_m"])) < COORD_ALLOWANCE
        self.base_u = old
        self.shared_front_nodes = len(np.unique(self.lo_ids[self.shared]))
        self.mesh_max_edge = np.linalg.norm(vertices-np.roll(vertices,1,axis=1),axis=-1).max()

    def build_finder(self, vertices, det):
        """Verify the rectangular triangulated disk before using global bounds."""
        vertex_keys = np.round(vertices, decimals=16)
        coords, vertex = np.unique(vertex_keys.reshape(-1,2),axis=0,return_inverse=True)
        tri = vertex.reshape(-1,3)
        tri[det < 0] = tri[det < 0][:,[0,2,1]]
        # Check common edge-node IDs in the unpermuted native face chart.
        edge_midpoints = {}
        _, rawtri = np.unique(vertex_keys.reshape(-1,2),axis=0,return_inverse=True)
        for nid,row in zip(self.lo_ids,rawtri.reshape(-1,3),strict=True):
            for i,j,k in ADJACENT_EDGES:
                edge_midpoints.setdefault(tuple(sorted((int(row[i]),int(row[j])))),[]).append(int(nid[k]))
        for pair, dofs in edge_midpoints.items():
            assert len(dofs) in (1,2) and len(set(dofs)) == 1
            if len(dofs)==1:
                points=coords[list(pair)]
                assert any(np.all(abs(points[:,axis]-bound)<1e-15)
                           for axis,bound in ((0,self.xlo),(0,self.xhi),(1,self.zlo),(1,self.zhi)))
        assert len(coords)-len(edge_midpoints)+len(tri)==1
        finder = mtri.Triangulation(coords[:,0],coords[:,1],tri).get_trifinder()
        assert np.array_equal(finder(*vertices.mean(axis=1).T),np.arange(len(tri)))
        self.find = finder

    def coefficients(self,u,side):
        ids = self.lo_ids if side=="lower" else self.hi_ids
        return np.einsum("ij,fjk->fik",INTERPOLATION,u[ids])

    def bounds(self,coef):
        # The displacement Jacobian is affine on each triangle. Convexity
        # of the norms certifies that the vertex maximum bounds all points.
        d = np.einsum("vka,fkj,fal->fvlj",deriv(REF[:3]),self.inverse,coef)
        dxz = np.linalg.norm(d[:,:,AXIS,:],axis=(-2,-1)).max()
        dy = np.linalg.norm(d[:,:,1,:],axis=-1).max()
        guard = 16*COORD_ALLOWANCE*np.linalg.norm(self.inverse,axis=(-2,-1)).max()
        return float(dxz+guard),float(dy+guard)

    def local(self,coef,p,cell):
        chart=np.einsum("fij,fj->fi",self.inverse[cell],p-self.offset[cell])
        uv=np.einsum("fi,fij->fj",polys(chart),coef[cell])
        return chart,uv

    def inverse_sample(self,coef,points):
        # For samples strictly within the common clipping rectangle, solve
        # p = q-u_parallel(p) and record the true physical roundtrip error.
        p=points.copy()
        for _ in range(8):
            patch=self.find(*p.T)
            assert np.min(patch)>=0, "Point left the shared graph domain"
            _, uv=self.local(coef,p,patch)
            p=points-uv[:,AXIS]
        patch=self.find(*p.T)
        assert np.min(patch)>=0
        chart,uv=self.local(coef,p,patch)
        local_g=np.einsum("fki,fij,fkl->fjl",deriv(chart),coef[patch],self.inverse[patch])
        # Chain grad(u) by inverse of the full deformed x-z tangent map.
        inverse_deformed=np.linalg.inv(np.eye(2)+local_g[:,AXIS,:])
        gradient=np.einsum("fi,fij->fj",local_g[:,1,:],inverse_deformed)
        return Sample(uv[:,1],gradient,np.linalg.norm(p+uv[:,AXIS]-points,axis=1),patch)

    def state(self,u,points,time):
        lower,upper=(self.coefficients(u,k) for k in ("lower","upper"))
        xl,yl=self.bounds(lower)
        xu,yu=self.bounds(upper)
        assert max(xl,xu)<1, "No injective common physical graph certificate"
        factor=max(yl/(1.-xl),yu/(1.-xu))
        du=u[self.hi_ids]-u[self.lo_ids]
        gap,shift=du[...,1],du[...,AXIS]
        nominal,guarded,zero=cell_certificates(gap,shift,factor)
        # Bernstein edge functions have support on both endpoints/mid-node
        # of their edge. Exact zeros require the shared identity at all
        # three nodes, or the algebraic zero-field (time zero) state.
        exact=self.shared.copy()
        for i,j,k in ADJACENT_EDGES:
            exact[:,k]=self.shared[:,k] & self.shared[:,i] & self.shared[:,j]
        if not np.all(u==0):
            assert np.all(~zero|exact), "Unexplained zero Bernstein coefficient"
        a,b=(self.inverse_sample(coef,points) for coef in (lower,upper))
        lower_normal=np.column_stack([-a.gradient[:,0],np.ones(len(points)),-a.gradient[:,1]])
        lower_normal/=np.linalg.norm(lower_normal,axis=1)[:,None]
        upper_normal=np.column_stack([-b.gradient[:,0],np.ones(len(points)),-b.gradient[:,1]])
        upper_normal/=np.linalg.norm(upper_normal,axis=1)[:,None]
        vertical=b.height-a.height
        signed=vertical*lower_normal[:,1]
        numerics=yl/(1-xl)*a.roundtrip_error+yu/(1-xu)*b.roundtrip_error+COORD_ALLOWANCE
        native_scope=dict(
            mesh_level=self.level, time=float(time), triangles=len(self.lo_ids),
            exactly_shared_front_nodes=self.shared_front_nodes,
            reference_max_triangle_edge_m=float(self.mesh_max_edge),
            trace_u_xz_lipschitz_upper_bounds=[xl,xu], trace_u_y_lipschitz_upper_bounds=[yl,yu],
            tangential_to_normal_clearance_bound_factor=factor,
            minimum_unshared_nodal_matched_gap_m=float(gap[~self.shared].min()),
            continuum_guarded_nonnegative=bool(np.all(guarded>=0)),
            continuum_uncertified_triangles=int(np.sum(np.any(guarded<0,axis=1))),
            continuum_nominal_min_bernstein_m=float(nominal.min()),
            continuum_guarded_min_bernstein_m=float(guarded.min()),
            continuum_guarded_min_nonzero_bernstein_m=float(guarded[~zero].min()) if np.any(~zero) else 0.,
            exact_zero_bernstein_coefficients=int(zero.sum()),
            physical_projection_samples=len(points),
            physical_sample_projection_max_roundtrip_m=float(max(a.roundtrip_error.max(),b.roundtrip_error.max())),
            physical_sample_max_vertical_gap_error_guard_m=float(numerics.max()),
            physical_sample_normal_min_m=float(signed.min()),
            physical_sample_normal_max_m=float(signed.max()),
            physical_sample_negative_count=int(np.sum(signed < -numerics)),
            physical_sample_max_normals_dot_difference=float(np.max(abs(1.-np.sum(lower_normal*upper_normal,axis=1)))),
            normal_orientation="Both normals oriented toward global +y for comparison. The upper outward normal into the crack is their negative.",
            front_treatment="Shared node IDs on the entire crack front give identical traces and exact zero separation.",
        )
        samples=np.column_stack([points[:,0],points[:,1],a.height,b.height,lower_normal,upper_normal,vertical,signed,
                                 numerics,a.roundtrip_error,b.roundtrip_error,a.cell,b.cell])
        return native_scope,samples,signed


def read_displacements(path, n, required=None):
    """Read POST1 columns node, ux, uy, uz[, set, time] in original SI units."""
    with path.open(encoding="utf-8-sig",newline="") as stream:
        header=next(csv.reader(stream))
    cols=[k.strip().lower() for k in header]
    ids=cols.index("node")
    uv=[cols.index(k) for k in ("ux","uy","uz")]
    numbers=np.loadtxt(path,delimiter=",",skiprows=1,ndmin=2)
    sets=np.unique(numbers[:,cols.index("set")]) if "set" in cols else [1.]
    records=[]
    for ident in sets:
        row=numbers[numbers[:,cols.index("set")]==ident] if "set" in cols else numbers
        row=row[(row[:,ids]<=n)&(row[:,ids]>0)]
        select=np.argsort(row[:,ids])
        if required is not None:
            select=select[np.isin(row[select,ids],required+1)]
        assert np.array_equal(row[select,ids],np.arange(1,n+1) if required is None else required+1)
        time=float(row[0,cols.index("time")]) if "time" in cols else float(ident)
        u=row[select[:,None],uv]
        assert np.isfinite(u).all() and np.max(abs(u))<1e-5
        if required is not None:
            full=np.zeros((n,3))
            full[required]=u
            u=full
        records.append((u,time))
    return records[0] if len(records)==1 else records


def run(history=None, prefix="G01_PHYSICAL_GAP"):
    traces=[Trace(BASE/name,level) for level,name in CASE.items()]
    first=traces[0]
    x=first.xhi
    offsets=np.unique(np.concatenate([np.linspace(.25e-6,x-first.xlo-.25e-6,91),
                                      np.geomspace(.002e-6,.25e-6,19)]))
    span=np.linspace(first.zlo+.25e-6,first.zhi-.25e-6,81)
    qp=np.stack(np.meshgrid(x-offsets,span),axis=-1).reshape(-1,2)
    scope, baseline_gap=[], []
    names="x_m,z_m,lower_y_m,upper_y_m,lower_nx,lower_ny,lower_nz,upper_nx,upper_ny,upper_nz,vertical_opening_m,signed_lower_normal_gap_m,vertical_numerical_guard_m,lower_xz_residual_m,upper_xz_residual_m,lower_triangle,upper_triangle"
    for trace in traces:
        cover,samples,sgap=trace.state(trace.base_u,qp,1.)
        with (HERE/f"{prefix}_L{trace.level}_PROJECTION.csv").open("x",encoding="utf-8") as f:
            np.savetxt(f,samples,delimiter=",",header=names,comments="",fmt="%.16e")
        scope.append(cover)
        baseline_gap.append(sgap)
    pins={p:h for t in traces for p,h in t.sources.items()}
    checkpoint_history=[]
    path_check=None
    if history is not None:
        required=np.union1d(first.lo_ids,first.hi_ids)
        entries=read_displacements(history,len(first.xyz),required)
        if isinstance(entries,tuple):
            entries=[entries]
        pins[str(history.resolve())]=sha(history)
        times=np.array([t for _,t in entries])
        assert times.min()>=0 and np.all(np.diff(times)>0)
        for states,(u,t) in enumerate(entries,1):
            if np.max(abs(u[first.lo_ids]-first.base_u[first.lo_ids])) < 1e-15 and abs(t-1.)<1e-12:
                certificate=scope[0].copy()
            else:
                certificate,_,_=first.state(u,qp,t)
            certificate["saved_set_sequence"]=states
            checkpoint_history.append(certificate)
        if len(entries)>1 and times[-1]>0:
            common_factor=max(row["tangential_to_normal_clearance_bound_factor"] for row in checkpoint_history)
            # Each linear interpolant between stored states has a convex
            # combination of endpoint Bernstein coefficients. Supportwise
            # concavity of bY-C||bT|| bounds the complete interpolant.
            path_margins=[]
            path_deviations=[]
            for u,t in entries:
                u_face = u[required]
                du = u[first.hi_ids]-u[first.lo_ids]
                _,margin,_=cell_certificates(du[...,1],du[...,AXIS],common_factor)
                path_margins.append(float(margin.min()))
                path_deviations.append(float(np.max(np.linalg.norm(u_face-t/times[-1]*entries[-1][0][required],axis=1))))
            path_check=dict(
                sample_times=times.tolist(), common_tangential_to_normal_bound_factor=common_factor,
                minimum_sampled_margin_using_common_factor_m=min(path_margins),
                piecewise_linear_interpolation_nonnegative_certificate=all(v>=0 for v in path_margins),
                max_deviation_from_proportional_end_field_at_saved_sets_m=max(path_deviations),
                interpretation="Convex-combination certificate for interpolated stored fields and the exact zero initial displacement. This does not assert that an unsaved nonlinear solver trajectory follows the interpolant.",
            )
    diff=baseline_gap[1]-baseline_gap[0]
    field=dict(shared_physical_points=len(qp),max_absolute_gap_change_m=float(abs(diff).max()),
               rms_gap_change_m=float(np.sqrt(np.mean(diff**2))),
               finest_rms_gap_m=float(np.sqrt(np.mean(baseline_gap[1]**2))),
               relative_rms_change=float(np.linalg.norm(diff)/np.linalg.norm(baseline_gap[1])))
    near=qp[:,0]>x-.5e-6
    field["near_front_within_0p5_um"]={
        "shared_physical_points":int(sum(near)),
        "max_absolute_gap_change_m":float(abs(diff[near]).max()),
        "rms_gap_change_m":float(np.sqrt(np.mean(diff[near]**2))),
    }
    records=scope+checkpoint_history
    result=dict(historical_terminal=scope,saved_set_history=checkpoint_history,
                history_interpolation_check=path_check,
                common_projected_mesh_comparison=field,
                all_evaluated_FE_states_nonpenetrating=all(row["continuum_guarded_nonnegative"] for row in records),
                reference_axis="Common global x-z projection. Signed aperture projects the common-coordinate height difference onto each lower local unit normal.",
                numerical_scope="The global sufficient lower bound is on the represented continuous TRI6 geometry. A 2 fm engineering arithmetic guard is not a physical discretization error estimate or directed-rounding proof.",
                between_sets_scope="No unsaved states are treated as observations; a solver-verified proportionality argument is required to cover the continuous load path.",
                sources_sha256=pins)
    with (HERE/f"{prefix}.json").open("x",encoding="utf-8") as stream:
        json.dump(result,stream,indent=2)
    print(json.dumps({"results":records,"common_projected_mesh_comparison":field},indent=2))


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--history",type=Path)
    parser.add_argument("--prefix",default="G01_PHYSICAL_GAP")
    args=parser.parse_args()
    run(args.history,args.prefix)
