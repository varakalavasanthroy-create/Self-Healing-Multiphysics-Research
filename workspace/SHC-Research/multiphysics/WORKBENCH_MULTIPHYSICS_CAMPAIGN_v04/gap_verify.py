"""Independent affine and zero-field checks on the actual crack-face mesh."""

import json
from pathlib import Path

import numpy as np

from gap_common_projection import BASE, CASE, HERE, Trace


def verify():
    trace=Trace(BASE/CASE[0],0)
    q=np.array([[trace.xhi-5e-6,0],[trace.xhi-10e-6,10e-6],[trace.xhi-2e-9,-70e-6]])
    u=np.zeros_like(trace.xyz)
    dc=[]
    for ids,tangent,height in ((trace.lo_ids,.00075,-.0001),(trace.hi_ids,-.0005,.0002)):
        nodes=np.unique(ids)
        advance=trace.xhi-trace.xyz[nodes,0]
        u[nodes,0]=-tangent*advance
        u[nodes,1]=height*advance
        dc.append(height/(1.+tangent))
    correct=(dc[1]-dc[0])*(trace.xhi-q[:,0])/np.sqrt(1+dc[0]**2)
    screen,_,gap=trace.state(u,q,1.)
    assert np.max(abs(gap-correct))<1e-20
    assert screen["continuum_guarded_nonnegative"]
    positive_residual=float(np.max(abs(gap-correct)))
    u[:,1]*=-1
    screen,_,gap=trace.state(u,q,1.)
    assert np.max(abs(gap+correct))<1e-20
    assert not screen["continuum_guarded_nonnegative"] and screen["physical_sample_negative_count"]==len(q)
    negative_residual=float(np.max(abs(gap+correct)))
    screen,_,gap=trace.state(np.zeros_like(u),q,0.)
    assert np.all(gap==0) and screen["continuum_guarded_nonnegative"]
    result={
        "tests":["positive affine opening with independent tangential shifts",
                 "negative affine opening rejects each sample and continuum certificate",
                 "identical zero field retains exact zero across both surfaces"],
        "status":"PASS", "positive_affine_absolute_error_m":positive_residual,
        "negative_affine_absolute_error_m":negative_residual,
        "scope":"Synthetic prescribed affine checks applied to the actual L0 crack chart. They are geometry and software tests, independent of the native solution.",
    }
    with (HERE/"G01_PHYSICAL_GAP_SELF_TESTS.json").open("x",encoding="utf-8") as stream:
        json.dump(result,stream,indent=2)
    print(json.dumps(result,indent=2))


if __name__=="__main__":
    verify()
