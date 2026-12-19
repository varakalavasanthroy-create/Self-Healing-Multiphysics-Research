"""Review actual solver exports. Never creates missing results or grants validation.

Usage: python review_results.py generated/capsule_R40_m1
       python review_results.py generated/crack_I_II_III_m1
"""
import argparse
import csv
import json
import math
from pathlib import Path


def rows(path):
    if not path.is_file():
        raise FileNotFoundError(f"Actual solver export missing: {path}")
    with path.open(newline="",encoding="utf-8-sig") as f:
        data=list(csv.DictReader(f))
    if not data:
        raise ValueError(f"Empty solver export: {path}")
    result=[]
    for row in data:
        converted={k.strip():float(v) for k,v in row.items()}
        if not all(math.isfinite(v) for v in converted.values()):
            raise ValueError(f"Nonfinite solver export: {path}")
        result.append(converted)
    return result


def review(path):
    manifest=json.loads((path/"manifest.json").read_text(encoding="utf-8"))
    report={"status":"ACTUAL_EXPORTS_REVIEWED_NOT_VALIDATED", "validation_granted":False,
            "provenance_requirement":"Archive actual command, solver version, license status, .out/.err/.rst and timestamp; inspect solver errors first"}
    if manifest["kind"] == "intact_capsule_axisymmetric":
        hydro=rows(path/"hydro_stress.csv"); dev=rows(path/"deviator_stress.csv")
        if len(hydro)!=len(dev) or len(hydro)!=len(manifest["elements"]):
            raise ValueError("Mesh/row counts differ; tensor superposition rejected")
        combined=[]
        for h,d in zip(hydro,dev):
            eid=int(h["element"])
            if eid!=int(d["element"]) or h["material"]!=d["material"]:
                raise ValueError("Superposition requires identical element/material identifiers")
            if int(h["material"])!=2:
                continue
            rr,zz,hh,rz=[h[k]+d[k] for k in ("sxx_Pa","syy_Pa","szz_Pa","sxy_Pa")]
            mid=(rr+zz)/2; delta=math.hypot((rr-zz)/2,rz)
            principal=sorted((mid+delta,mid-delta,hh),reverse=True)
            conn=manifest["elements"][eid-1]["nodes"][:4]
            x,y=[sum(manifest["nodes"][str(n)][j] for n in conn)/4 for j in (0,1)]
            radius=math.hypot(x,y); nx,ny=x/radius,y/radius
            tr,tz=rr*nx+rz*ny,rz*nx+zz*ny
            combined.append({"element":eid,"x_m":x,"y_m":y,"srr_Pa":rr,"szz_Pa":zz,"shoop_Pa":hh,"srz_Pa":rz,
                             "s1_Pa":principal[0],"max_shear_Pa":(principal[0]-principal[2])/2,
                             "radial_normal_traction_Pa":nx*tr+ny*tz,"radial_tangential_traction_Pa":ny*tr-nx*tz})
        output=path/"reviewed_element_mean_shell.csv"
        with output.open("w",newline="",encoding="utf-8") as f:
            writer=csv.DictWriter(f,fieldnames=list(combined[0]));writer.writeheader();writer.writerows(combined)
        closure=rows(path/"liquid_closure.csv")[0]
        residual=rows(path/"liquid_residual.csv")[0]
        report.update(peak_element_mean_s1_Pa=max(r["s1_Pa"] for r in combined),
                      peak_element_mean_shear_Pa=max(r["max_shear_Pa"] for r in combined),
                      fluid_pressure_gauge_Pa=closure["pfluid_gauge_Pa"],
                      liquid_closure_residual_Pa=residual["closure_residual_Pa"],
                      limitations="Element-mean peak is not converged Gauss-point peak. Radial tractions are at element centres, not interface-continuity traces. Check cavitation independently.")
    else:
        data=rows(path/"fracture.csv")
        target=manifest["K_Pa_sqrt_m"]; E,nu=manifest["E_Pa"],manifest["nu"]
        mu=E/(2*(1+nu)); Ep=E/(1-nu*nu)
        G=(target[0]**2+target[1]**2)/Ep+target[2]**2/(2*mu)
        scale=math.sqrt(sum(k*k for k in target))
        for r in data:
            r["K_vector_relative_error"]=math.sqrt(sum((r[k]-t)**2 for k,t in zip(("KI_Pa_sqrt_m","KII_Pa_sqrt_m","KIII_Pa_sqrt_m"),target)))/scale
            r["J_relative_error"]=abs(r["J_J_m2"]-G)/G
        report.update(expected_G_J_m2=G,contours=data,
                      limitations="Review contour plateau, crack direction, mesh/domain/front-length studies and field errors before accepting numerical verification; this is no physical validation.")
    (path/"review_report.json").write_text(json.dumps(report,indent=2),encoding="utf-8")
    return report


if __name__ == "__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("case",type=Path)
    print(json.dumps(review(p.parse_args().case),indent=2))
