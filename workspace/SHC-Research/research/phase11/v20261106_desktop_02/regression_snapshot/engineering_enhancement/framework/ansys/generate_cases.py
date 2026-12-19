"""Generate reviewable, unexecuted MAPDL verification inputs. Python standard library.

This script never starts a solver and never creates solver-result rows. The
axisymmetric intact-capsule benchmark and 3D capsule-free crack benchmark are
different boundary-value problems. See ../../documentation/ANSYS_ALL_MODES.md.
"""
from __future__ import annotations

import argparse
import csv
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
FAMILIES = {"I": (1, 0, 0), "II": (0, 1, 0), "III": (0, 0, 1),
            "I_II": (1, 1, 0), "I_III": (1, 0, 1),
            "II_III": (0, 1, 1), "I_II_III": (1, 1, 1)}


def finite_positive(name, value):
    if not isinstance(value, (int, float)) or not math.isfinite(value) or value <= 0:
        raise ValueError(f"{name} must be finite and positive")


def validate(c):
    for key in ("outer_radius_m", "inner_radius_m", "matrix_E_Pa", "shell_E_Pa",
                "core_bulk_Pa", "KI_reference_Pa_sqrt_m", "standoff_m"):
        finite_positive(key, c[key])
    if c["inner_radius_m"] >= c["outer_radius_m"]:
        raise ValueError("inner_radius_m must be below outer_radius_m")
    for key in ("matrix_nu", "shell_nu"):
        if not -1 < c[key] < .5:
            raise ValueError(f"{key} must lie in (-1, .5)")
    for key in ("shell_layers", "angular_cells", "matrix_layers"):
        if any(not isinstance(n, int) or n < 2 for n in c[key]):
            raise ValueError(f"{key} must contain integer counts >=2")
    if not len(c["shell_layers"]) == len(c["angular_cells"]) == len(c["matrix_layers"]):
        raise ValueError("capsule mesh arrays must have matching lengths")
    for factor in c["domain_factors"]:
        finite_positive("domain_factor", factor)
        if factor <= 1:
            raise ValueError("domain radius must exceed capsule radius")


def write(path, lines):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines) + "\n", encoding="ascii")


def nodes_export(name, ids, dims=2):
    lines = [f"*CFOPEN,{name},csv", "*VWRITE,'node,ux_m,uy_m,uz_m'", "%C"]
    for n in ids:
        lines += [f"*GET,ux,NODE,{n},U,X", f"*GET,uy,NODE,{n},U,Y"]
        lines += [f"*GET,uz,NODE,{n},U,Z"] if dims == 3 else ["uz=0"]
        lines += [f"*VWRITE,{n},ux,uy,uz", "(F10.0,3(',',E22.14))"]
    return lines + ["*CFCLOS"]


def stresses_export(name, nelem, dims=2):
    # ETABLE is an element mean, not a Gauss-point or nodally smoothed maximum.
    components = [("xx", "X"), ("yy", "Y"), ("zz", "Z"), ("xy", "XY")]
    if dims == 3:
        components += [("yz", "YZ"), ("xz", "XZ")]
    lines = ["ALLSEL,ALL", "RSYS,0", "ETABLE,ERAS"]
    lines += [f"ETABLE,s{label},S,{component}" for label, component in components]
    lines += [f"*CFOPEN,{name},csv",
              "*VWRITE,'element,material," + ",".join("s"+k+"_Pa" for k, _ in components) + "'",
              "%C", f"*DO,ee,1,{nelem}", "*GET,mm,ELEM,ee,ATTR,MAT"]
    lines += [f"*GET,v{i},ELEM,ee,ETAB,s{label}" for i, (label, _) in enumerate(components)]
    lines += ["*VWRITE,ee,mm," + ",".join(f"v{i}" for i in range(len(components))),
              f"(F10.0,',',F3.0,{len(components)}(',',E17.9))", "*ENDDO", "*CFCLOS"]
    return lines


def capsule_mesh(a, b, radius, ns, nm, nt):
    # Quadratic mapped quads: omit cell-centre nodes. The shell/matrix boundary
    # has shared nodes; no Boolean operations or ambiguous region selections.
    radii = [a + (b-a)*i/(2*ns) for i in range(2*ns+1)]
    radii += [b*(radius/b)**(i/(2*nm)) for i in range(1, 2*nm+1)]
    nodes, lookup = {}, {}
    for ir, r in enumerate(radii):
        for it in range(2*nt+1):
            if ir % 2 and it % 2:
                continue
            t = math.pi*it/(4*nt)
            n = len(nodes)+1
            nodes[n] = (r*math.sin(t), r*math.cos(t))
            lookup[ir, it] = n
    elements = []
    for ir in range(0, len(radii)-1, 2):
        for it in range(0, 2*nt, 2):
            # Counterclockwise in global X-Y; PLANE183 I,J,K,L,M,N,O,P.
            ij = [(ir,it), (ir,it+2), (ir+2,it+2), (ir+2,it),
                  (ir,it+1), (ir+1,it+2), (ir+2,it+1), (ir+1,it)]
            elements.append((2 if ir < 2*ns else 1, [lookup[k] for k in ij]))
    inner = [lookup[0, it] for it in range(2*nt+1)]
    outer = [lookup[len(radii)-1, it] for it in range(2*nt+1)]
    # Consistent axisymmetric pressure load per Pa from a 3-point Gauss rule
    # on each quadratic inner edge: int 2*pi*x*N*(-dy/dxi,dx/dxi) dxi.
    weights = {n: [0., 0.] for n in inner}
    gauss = [(-math.sqrt(3/5), 5/9), (0., 8/9), (math.sqrt(3/5), 5/9)]
    for it in range(0, 2*nt, 2):
        edge = [lookup[0,it], lookup[0,it+1], lookup[0,it+2]]
        for xi, w in gauss:
            N = [xi*(xi-1)/2, 1-xi*xi, xi*(xi+1)/2]
            dN = [xi-.5, -2*xi, xi+.5]
            x = sum(N[k]*nodes[n][0] for k,n in enumerate(edge))
            dx = sum(dN[k]*nodes[n][0] for k,n in enumerate(edge))
            dy = sum(dN[k]*nodes[n][1] for k,n in enumerate(edge))
            for k,n in enumerate(edge):
                weights[n][0] += w*2*math.pi*x*N[k]*(-dy)
                weights[n][1] += w*2*math.pi*x*N[k]*dx
    return nodes, elements, outer, weights


def capsule_deck(c, case_dir, factor, ns, nm, nt):
    a, b = c["inner_radius_m"], c["outer_radius_m"]
    nodes, elems, outer, weights = capsule_mesh(a,b,factor*b,ns,nm,nt)
    Em, nu = c["matrix_E_Pa"], c["matrix_nu"]
    p = c["KI_reference_Pa_sqrt_m"]/math.sqrt(2*math.pi*c["standoff_m"])
    H = (2*p+2*nu*p)/3
    S = 2*nu*p-H
    K, mu = Em/(3*(1-2*nu)), Em/(2*(1+nu))
    lines = ["! Generated input only. No MAPDL run or validation is asserted.",
             "! Intact axisymmetric capsule. Global X=radial, Y=axial, Z=hoop.",
             "! Axis chosen along crack-front principal direction for Mode I ahead-tip state.",
             "/CLEAR", "/FILNAME,capsule", "/PREP7", "ET,1,PLANE183", "KEYOPT,1,3,1",
             f"MP,EX,1,{Em:.15e}", f"MP,PRXY,1,{nu:.15e}",
             f"MP,EX,2,{c['shell_E_Pa']:.15e}", f"MP,PRXY,2,{c['shell_nu']:.15e}"]
    for n, (x,y) in nodes.items():
        lines += [f"N,{n},{x:.15e},{y:.15e},0"]
    for mat, conn in elems:
        lines += [f"MAT,{mat}", "E,"+",".join(map(str,conn))]
    lines += ["ALLSEL,ALL", "CHECK,ESEL", "ALLSEL,ALL", "FINISH"]

    def load(er, ez, pressure):
        out = ["/SOLU", "ANTYPE,STATIC", "NLGEOM,OFF", "DDELE,ALL,ALL", "FDELE,ALL,ALL"]
        tol = b*1e-12
        for n,(x,y) in nodes.items():
            if abs(x)<tol:
                out += [f"D,{n},UX,0"]
            if abs(y)<tol:
                out += [f"D,{n},UY,0"]
        for n in outer:
            x,y = nodes[n]
            out += [f"D,{n},UX,{er*x:.15e}", f"D,{n},UY,{ez*y:.15e}"]
        for n,(fx,fy) in weights.items():
            out += [f"F,{n},FX,({pressure})*({fx:.15e})", f"F,{n},FY,({pressure})*({fy:.15e})"]
        return out+["OUTRES,ALL,ALL", "SOLVE", "FINISH", "/POST1", "SET,LAST"]

    def cavity_volume(parameter):
        out = [f"{parameter}=0"]
        for n,(fx,fy) in weights.items():
            out += [f"*GET,ux,NODE,{n},U,X", f"*GET,uy,NODE,{n},U,Y",
                    f"{parameter}={parameter}+ux*({fx:.15e})+uy*({fy:.15e})"]
        return out+[f"{parameter}={parameter}/({2*math.pi*a**3/3:.15e})"]

    # Discrete liquid closure p=-Kc*DeltaV/V. No shear-bearing core elements.
    lines += load(H/(3*K), H/(3*K), "0") + cavity_volume("epsA") + ["FINISH"]
    lines += load(0, 0, "1") + cavity_volume("epsB")
    lines += [f"Kcore={c['core_bulk_Pa']:.15e}", "pfluid=-Kcore*epsA/(1+Kcore*epsB)",
              "*CFOPEN,liquid_closure,csv", "*VWRITE,'epsA,compliance_per_Pa,pfluid_gauge_Pa'", "%C",
              "*VWRITE,epsA,epsB,pfluid", "(E22.14,2(',',E22.14))", "*CFCLOS", "FINISH"]
    lines += load(H/(3*K), H/(3*K), "pfluid")
    lines += stresses_export("hydro_stress",len(elems)) + nodes_export("hydro_displacement",nodes)
    lines += cavity_volume("epsH")
    lines += ["*CFOPEN,liquid_residual,csv", "*VWRITE,'volume_strain,pfluid_Pa,closure_residual_Pa'", "%C",
              "closure=pfluid+Kcore*epsH", "*VWRITE,epsH,pfluid,closure", "(E22.14,2(',',E22.14))", "*CFCLOS", "FINISH"]
    lines += load(-S/(4*mu), S/(2*mu), "0")
    lines += stresses_export("deviator_stress",len(elems)) + nodes_export("deviator_displacement",nodes)
    lines += cavity_volume("epsD")
    lines += ["*CFOPEN,deviator_volume,csv", "*VWRITE,'deviatoric_cavity_volume_strain'", "%C",
              "*VWRITE,epsD", "(E22.14)", "*CFCLOS", "FINISH"]
    write(case_dir/"capsule.inp", lines)
    manifest = {"kind":"intact_capsule_axisymmetric", "status":"GENERATED_NOT_SOLVED",
                "nodes":nodes, "elements":[{"material":m,"nodes":ns_} for m,ns_ in elems],
                "domain_factor":factor,"shell_layers":ns,"matrix_layers":nm,"angular_cells":nt,
                "remote_sigma_radial_Pa":p,"remote_sigma_axial_Pa":2*nu*p,
                "hydrostatic_Pa":H,"deviator_axial_Pa":S,
                "core":"pressure-only discrete volume closure; no core solid elements",
                "cavitation_status":"UNASSESSED: require initial absolute and vapor/nucleation pressure",
                "stress_export":"ETABLE element means, all components, separated by material",
                "scope":"Uniform local Mode-I tensor; not an explicit crack or arbitrary mixed-mode solution"}
    (case_dir/"manifest.json").write_text(json.dumps(manifest,indent=2),encoding="utf-8")
    return {k:manifest[k] for k in ("domain_factor","shell_layers","matrix_layers","angular_cells")}


def crack_displacement(r, t, E, nu, kvals):
    if r == 0:
        return 0.,0.,0.
    KI,KII,KIII = kvals
    mu = E/(2*(1+nu)); kappa = 3-4*nu
    s,cc = math.sin(t/2),math.cos(t/2)
    A = math.sqrt(r/(2*math.pi))/(2*mu)
    return (A*(KI*cc*(kappa-1+2*s*s)+KII*s*(kappa+1+2*cc*cc)),
            A*(KI*s*(kappa+1-2*cc*cc)-KII*cc*(kappa-1-2*s*s)),
            2*KIII/mu*math.sqrt(r/(2*math.pi))*s)


def crack_deck(c, case_dir, kvals, nr, nt, nz, radius, depth_factor=2):
    E,nu = c["matrix_E_Pa"],c["matrix_nu"]
    depth = depth_factor*radius
    nodes, look = {},{}
    for iz in range(nz+1):
        tip = len(nodes)+1
        nodes[tip] = (0.,0.,-depth/2+depth*iz/nz,0.,0.)
        look[iz,0,0] = tip
        for ir in range(1,nr+1):
            r = radius*(ir/nr)**2
            for it in range(nt+1):
                t = -math.pi+2*math.pi*it/nt
                n = len(nodes)+1
                nodes[n]=(r*math.cos(t),r*math.sin(t),-depth/2+depth*iz/nz,r,t)
                look[iz,ir,it]=n
    def n(iz,ir,it):
        return look[iz,ir,it] if ir else look[iz,0,0]
    elems=[]
    for iz in range(nz):
        for ir in range(nr):
            for it in range(nt):
                if ir == 0:
                    # Documented prism degeneration: K=L and O=P.
                    bot=[n(iz,1,it),n(iz,1,it+1),n(iz,0,0),n(iz,0,0)]
                    top=[n(iz+1,1,it),n(iz+1,1,it+1),n(iz+1,0,0),n(iz+1,0,0)]
                else:
                    bot=[n(iz,ir,it),n(iz,ir+1,it),n(iz,ir+1,it+1),n(iz,ir,it+1)]
                    top=[n(iz+1,ir,it),n(iz+1,ir+1,it),n(iz+1,ir+1,it+1),n(iz+1,ir,it+1)]
                elems.append(bot+top)
    lines=["! 3D capsule-free leading-field manufactured boundary benchmark.",
           "! Crack x<0,y=0; duplicate face nodes remain unmerged.",
           "! Linear SOLID185 prisms at tip: no quarter-point singularity.",
           "/CLEAR","/FILNAME,crack","/PREP7","ET,1,SOLID185","KEYOPT,1,2,2",
           f"MP,EX,1,{E:.15e}",f"MP,PRXY,1,{nu:.15e}","MAT,1"]
    for nn,(x,y,z,r,t) in nodes.items():
        lines += [f"N,{nn},{x:.15e},{y:.15e},{z:.15e}"]
    lines += ["E,"+",".join(map(str,ee)) for ee in elems]
    lines += ["NSEL,NONE"]
    for iz in range(nz+1):
        lines += [f"NSEL,A,NODE,,{n(iz,0,0)}"]
    lines += ["CM,CRACK_FRONT,NODE","ALLSEL,ALL","LOCAL,11,0,0,0,0",
              "CINT,NEW,1","CINT,TYPE,SIFS,2","CINT,CTNC,CRACK_FRONT","CINT,NORM,11,2","CINT,NCON,6",
              "CINT,NEW,2","CINT,TYPE,JINT","CINT,CTNC,CRACK_FRONT","CINT,NORM,11,2","CINT,NCON,6",
              "CINT,PLOT","CHECK,ESEL","ALLSEL,ALL","FINISH","/SOLU","ANTYPE,STATIC","NLGEOM,OFF"]
    boundary=[]
    for nn,(x,y,z,r,t) in nodes.items():
        if math.isclose(r,radius,rel_tol=1e-12) or math.isclose(abs(z),depth/2,rel_tol=1e-12):
            u=crack_displacement(r,t,E,nu,kvals)
            lines += [f"D,{nn},{d},{v:.15e}" for d,v in zip(("UX","UY","UZ"),u)]
            boundary.append(nn)
    lines += ["OUTRES,ALL,ALL","SOLVE","FINISH","/POST1","SET,LAST"]
    lines += nodes_export("displacement",nodes,3)+stresses_export("stress",len(elems),3)
    lines += ["*CFOPEN,fracture,csv","*VWRITE,'tip_node,contour,KI_Pa_sqrt_m,KII_Pa_sqrt_m,KIII_Pa_sqrt_m,J_J_m2'","%C"]
    for iz in range(1,nz):
        tip=n(iz,0,0)
        for contour in range(1,7):
            for label,value in (("v1","K1"),("v2","K2"),("v3","K3")):
                lines += [f"*GET,{label},CINT,1,CTIP,{tip},CONTOUR,{contour},DTYPE,{value}"]
            lines += [f"*GET,v4,CINT,2,CTIP,{tip},CONTOUR,{contour},DTYPE,JINT",
                      f"*VWRITE,{tip},{contour},v1,v2,v3,v4","(F10.0,',',F3.0,4(',',E22.14))"]
    lines += ["*CFCLOS","FINISH"]
    write(case_dir/"crack.inp",lines)
    manifest={"kind":"3D_capsule_free_crack","status":"GENERATED_NOT_SOLVED","E_Pa":E,"nu":nu,
              "K_Pa_sqrt_m":kvals,"radius_m":radius,"depth_m":depth,"radial_cells":nr,"angular_cells":nt,"front_cells":nz,
              "nodes":nodes,"elements":elems,"boundary_nodes":boundary,
              "coordinate_frame":"x ahead of tip, y crack normal, z crack front; positive KII=sxy, KIII=syz ahead",
              "element":"SOLID185 linear; no singular quarter-point; refinement required",
              "end_condition":"Exact leading-field displacements on both ends and outer cylinder; no physical free-end claim",
              "limits":"Single isotropic matrix; no capsule, contact, plasticity or interface inside interaction domain"}
    (case_dir/"manifest.json").write_text(json.dumps(manifest,indent=2),encoding="utf-8")


def generate(config, output):
    validate(config)
    output.mkdir(parents=True,exist_ok=True)
    study=[]
    # Cartesian product: each mesh is genuinely generated on each domain.
    for factor in config["domain_factors"]:
        for level,(ns,nm,nt) in enumerate(zip(config["shell_layers"],config["matrix_layers"],config["angular_cells"])):
            name=f"capsule_R{factor:g}_m{level}"
            row=capsule_deck(config,output/name,factor,ns,nm,nt)
            study.append({"case":name,"kind":"capsule",**row})
    for family,weights in FAMILIES.items():
        kvals=[w*config["KI_reference_Pa_sqrt_m"] for w in weights]
        for radius_factor in config["crack_domain_factors"]:
            for depth_factor in config["crack_depth_radius_ratios"]:
                for level,scale in enumerate(config["crack_refinement_factors"]):
                    name=f"crack_{family}_R{radius_factor:g}_D{depth_factor:g}_m{level}"
                    crack_deck(config,output/name,kvals,8*scale,24*scale,4*scale,
                               config["crack_radius_m"]*radius_factor,depth_factor)
                    study.append({"case":name,"kind":"3D_crack","family":family,"refinement":scale,
                                  "radius_factor":radius_factor,"depth_radius_ratio":depth_factor})
    (output/"study_manifest.json").write_text(json.dumps({"status":"GENERATED_NOT_SOLVED","cases":study,"configuration":config},indent=2),encoding="utf-8")
    return study


if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config",type=Path,default=HERE/"verification_parameters.json")
    parser.add_argument("--output",type=Path,default=HERE/"generated")
    parser.add_argument("--examples",action="store_true",help="Only one representative mesh/domain per family; no convergence claim")
    args=parser.parse_args()
    configuration=json.loads(args.config.read_text(encoding="utf-8"))
    if args.examples:
        configuration.update(domain_factors=[40],shell_layers=[4],matrix_layers=[12],angular_cells=[16],
                             crack_refinement_factors=[1],crack_domain_factors=[1],crack_depth_radius_ratios=[2])
    cases=generate(configuration,args.output)
    print(f"Generated {len(cases)} input cases at {args.output.resolve()}; solver not executed.")
