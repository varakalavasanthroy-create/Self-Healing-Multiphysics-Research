"""Input-generator verification only: no solver execution, no FEA validation."""
import json
import math
import tempfile
from pathlib import Path
from generate_cases import HERE, FAMILIES, capsule_mesh, crack_deck, crack_displacement, validate


def verify():
    c=json.loads((HERE/"verification_parameters.json").read_text())
    validate(c)
    a,b=c["inner_radius_m"],c["outer_radius_m"]
    nodes,elements,outer,weights=capsule_mesh(a,b,40*b,8,18,32)
    assert set(m for m,_ in elements)=={1,2}
    min_area=float("inf")
    for mat,nn in elements:
        corners=[nodes[n] for n in nn[:4]]
        area=sum(corners[i][0]*corners[(i+1)%4][1]-corners[(i+1)%4][0]*corners[i][1] for i in range(4))/2
        assert area>0
        min_area=min(min_area,area)
        rs=[math.hypot(*nodes[n]) for n in nn[:4]]
        assert max(rs)<=b*(1+1e-12) if mat==2 else min(rs)>=b*(1-1e-12)
    # Pressure on half-sphere has axial resultant pi*a^2 and exact linear
    # volume variation 3*epsilon for a uniform radial displacement epsilon*r.
    fz=sum(v[1] for v in weights.values())
    force_error=abs(fz/(math.pi*a*a)-1)
    volume=sum(nodes[n][0]*v[0]+nodes[n][1]*v[1] for n,v in weights.items())
    volume_error=abs(volume/(2*math.pi*a**3)-1)
    assert force_error<1e-7 and volume_error<1e-7
    E,nu=c["matrix_E_Pa"],c["matrix_nu"];K=c["KI_reference_Pa_sqrt_m"]
    r=.0002;mu=E/(2*(1+nu));Ep=E/(1-nu*nu)
    errors={}
    for family,w in FAMILIES.items():
        kvals=[K*x for x in w]
        up=crack_displacement(r,math.pi,E,nu,kvals)
        low=crack_displacement(r,-math.pi,E,nu,kvals)
        target=[8*kvals[1]/Ep*math.sqrt(r/(2*math.pi)),8*kvals[0]/Ep*math.sqrt(r/(2*math.pi)),4*kvals[2]/mu*math.sqrt(r/(2*math.pi))]
        error=max(abs((up[i]-low[i])-target[i]) for i in range(3))
        assert error<1e-18
        errors[family]=error
    # Build actual 3D topology, check open duplicate faces and positive prisms.
    with tempfile.TemporaryDirectory() as tmp:
        d=Path(tmp);crack_deck(c,d,[K,K,K],8,24,4,.001)
        m=json.loads((d/"manifest.json").read_text())
        nd={int(k):v for k,v in m["nodes"].items()}
        for conn in m["elements"]:
            bottom=[nd[n] for n in conn[:4]]
            area=sum(bottom[i][0]*bottom[(i+1)%4][1]-bottom[(i+1)%4][0]*bottom[i][1] for i in range(4))/2
            assert area>0 and nd[conn[4]][2]>nd[conn[0]][2]
        # More than one geometrically coincident node behind tip proves no merge.
        seam=[n for n,v in nd.items() if v[0]<0 and abs(v[1])<1e-15 and v[2]==0]
        assert len(seam)==16
        inp=(d/"crack.inp").read_text()
        assert "NUMMRG" not in inp and "CINT,TYPE,SIFS,2" in inp
        assert "CHECK,ESEL\nALLSEL,ALL" in inp
        assert "(I" not in inp and "(A)" not in inp
    return {"status":"INPUT_GENERATOR_CHECKS_PASSED", "solver_executed":False,
            "capsule_elements_checked":len(elements),"minimum_positive_meridional_area_m2":min_area,
            "pressure_resultant_relative_error":force_error,"pressure_volume_relative_error":volume_error,
            "face_jump_absolute_errors_m":errors,
            "checks":["explicit shell/matrix material tags","positive mesh orientation","pressure-only cavity work",
                      "seven-family signed displacement jumps","3D crack duplicate face nodes and positive prisms"],
            "not_checked":["MAPDL parser/runtime","solver convergence","interaction-integral accuracy","FEA/CFD/experimental validation"]}


if __name__ == "__main__":
    report=verify()
    (HERE/"generator_verification.json").write_text(json.dumps(report,indent=2))
    print(json.dumps(report,indent=2))
