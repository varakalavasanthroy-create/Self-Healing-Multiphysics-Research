"""Read-only verification of formulae, saved numerical results and fail-closed admission."""

import math
import unittest

import numpy as np
from ansys.mapdl import reader

from common import BASE, HERE, data, rows, safe, sha
from fracture_results import release_rates
from hertz_deck import A_MM, FORCE_N, PEAK_MPA, quality, quarter_square
from hertz_results import compare, minimum_segment_gap, native_csv


class IndependentNumericalChecks(unittest.TestCase):
    def test_hertz_reference_pressure_integrates_to_force(self):
        # r=a sin(theta) removes the square-root endpoint from Da=2pi r dr.
        s,w=np.polynomial.legendre.leggauss(18)
        th=(s+1)*math.pi/4
        check=2*math.pi*A_MM**2*PEAK_MPA*math.pi/4*np.dot(w,np.sin(th)*np.cos(th)**2)
        self.assertAlmostEqual(check,FORCE_N,places=13)

    def test_exact_arc_stationary_point_and_segment_limit(self):
        a,b=.01,.04
        alpha=.025
        rotate=lambda x: alpha*(x-a)
        g=minimum_segment_gap(a,b,rotate(a),rotate(b),1,.0004,.1)
        tangency=alpha/math.sqrt(1+alpha**2)
        self.assertTrue(a<tangency<b)
        exact=1-.0004-math.sqrt(1-tangency*tangency)-rotate(tangency)
        self.assertAlmostEqual(g,exact,places=14)
        self.assertTrue(math.isnan(minimum_segment_gap(a,b,rotate(a),rotate(b),1,.0004,.005)))

    def test_shape_regular_hertz_mesh_conserved_area(self):
        x,c,*_=quarter_square(8)
        p=x[c-1]
        orient=np.roll(p,-1,axis=1)
        a=.5*np.sum(p[:,:,0]*orient[:,:,1]-p[:,:,1]*orient[:,:,0],axis=1)
        self.assertTrue(np.all(a>0))
        self.assertAlmostEqual(a.sum(),1.,places=13)
        _,det=quality(x,c)
        self.assertGreaterEqual(det,.70)

    def test_potential_gradient_counts_both_tips_once(self):
        a=np.array([.95,1.,1.05])
        t=1.3
        expected=4.321
        p=-expected/1000*t*a*a+3.4
        r=release_rates(a,p,t)
        self.assertAlmostEqual(r["central_J_m2"],expected,places=9)
        self.assertAlmostEqual(release_rates(a,[1.2]*3,t)["central_J_m2"],0.)
        with self.assertRaises(ValueError):
            release_rates([1,1,2],[3,4,5],t)

    def test_package_path_rejects_ambient_access(self):
        self.assertEqual(safe(HERE,"A/B"),safe(HERE,"A\\B"))
        for bad in ("../outside","A/../outside","C:/test","/outside",""):
            with self.assertRaises(ValueError):
                safe(HERE,bad)


class NativeEvidenceChecks(unittest.TestCase):
    def test_historical_hertz_free_force_is_conserved_in_audit(self):
        d=data(HERE/"ORIGINAL_HERTZ_INDEPENDENT_FORCE_AUDIT.json")
        r=d["bulk_top_element_on_node_resultant_Y_N"]+d["surface_contact_element_on_node_resultant_Y_N"]
        self.assertAlmostEqual(r,d["free_surface_summed_residual_Y_N"],places=13)
        self.assertAlmostEqual(d["bottom_reaction_N"]+d["pilot_reaction_N"],r,places=7)
        self.assertGreater(abs(r),.04)

    def test_three_native_hertz_force_and_pressure_histories(self):
        for n in (8,16,32):
            p=HERE/"NATIVE"/f"HERTZ_AL_N{n:02d}"
            m=data(p/"METRICS.json")
            h=native_csv(p/"work_history.csv")
            self.assertAlmostEqual(h[-1,0],1.,places=12)
            self.assertAlmostEqual(max(abs(h[:,2]+h[:,3]))/FORCE_N,m["native_force_balance_max_over_ref"],places=12)
            self.assertLess(m["native_force_balance_max_over_ref"],.001)
            self.assertTrue(all(m["checks"].values()))
            tr=rows(p/"PRESSURE_TRACE.csv")
            pressure=math.fsum(float(x["native_pressure_MPa"])*float(x["current_area_weight_mm2"]) for x in tr)
            self.assertAlmostEqual(pressure,m["integrated_native_pressure_N"],places=13)
        c=compare("HERTZ_AL_N16","HERTZ_AL_N32")
        self.assertLess(c["pressure_L2_relative_to_fine"],.06)
        self.assertLess(c["force_relative_to_fine"],.05)

    def test_three_coarse_residual_sites_reproduced_by_independent_assembly(self):
        audit=data(HERE/"ORIGINAL_PRISM_INDEPENDENT_DISCRETE_AUDIT.json")
        rows_=rows(HERE/"ORIGINAL_PRISM_PERIMETER_AUDIT.csv")
        indices=[i for i,r in enumerate(rows_) if int(r["native_status"])>=2]
        self.assertEqual(len(indices),3)
        self.assertEqual(audit["Bbar"]["active"],indices)
        for i in indices:
            r=rows_[i]
            self.assertEqual(float(r["reference_gap_m"]),0.)
            self.assertLess(float(r["derived_Bbar_unconstrained_gap_m"]),0.)
        self.assertAlmostEqual(audit["Bbar"]["relative_opening_L2"],.233425,places=6)

    def test_refined_opening_improves_and_perimeter_stays_visible(self):
        rr=rows(HERE/"PRISM_OPENING_CONVERGENCE.csv")
        opening=[float(r["opening_L2_fraction"]) for r in rr]
        force=[float(r["terminal_force_N"]) for r in rr]
        self.assertGreater(opening[0],.20)
        self.assertGreater(.10,opening[1])
        self.assertGreater(opening[1],opening[2])
        self.assertGreater(force[0],force[1])
        self.assertGreater(force[1],force[2])
        self.assertGreater(force[2],1e-5)
        self.assertTrue(all(float(q["terminal_positive_reference_gap_force_N"])==0 for q in rr))

    def test_six_native_fracture_results_reproduce_total_potential(self):
        record=data(HERE/"CONTACT_COMPATIBLE_FRACTURE.json")
        for mode in ("I","II"):
            phases={}
            for side in ("L","C","R"):
                p=HERE/"NATIVE"/f"FRACTURE_{mode}_{side}"
                m=data(p/"INPUT.json")
                r=reader.read_binary(p/"case.rst")
                self.assertEqual(r.nsets,len(m["states"]))
                for i,state in enumerate(m["states"]):
                    N,U=r.nodal_solution(i)
                    lookup={int(a):b for a,b in zip(N,U)}
                    fw=math.fsum(np.dot(load[1:],lookup[load[0]]) for load in state["forces_N"])
                    ids,v,_=r.element_solution_data(i,"ENG")
                    u=math.fsum(float(e[1]) for k,e in zip(ids,v) if e is not None and k<=m["solids"])
                    self.assertLess(abs(2*u-fw)/max(1.e-12,abs(fw)),5e-5)
                    phases.setdefault(state["name"],[]).append(u-fw)
            for key,v in phases.items():
                exact=release_rates([.95,1,1.05],v,1.)["central_J_m2"]
                self.assertAlmostEqual(exact,record["benchmarks"][key]["central_J_m2"],places=7)
        self.assertEqual(record["decision"],"VERIFIED_SCOPED_HOMOGENEOUS_2D")

    def test_g01_remains_preflight_only(self):
        g=data(HERE/"STAGE6D_CASE_PLAN.json")
        q=data(HERE/"STAGE6C6_ADMISSION.json")
        cases=rows(HERE/"CORRECTED_240_CASE_REGISTRY.csv")
        self.assertEqual(len(cases),240)
        self.assertEqual({r["case_id"] for r in cases},
                         {f"G{x:02d}_C{y:02d}_M{z}" for x in range(1,13) for y in range(1,6) for z in range(1,5)})
        self.assertEqual([r["case_id"] for r in g["cases"]],[f"G01_C01_M{i}" for i in range(1,5)])
        self.assertTrue(all(c["historical_reference_matched"] for c in g["cases"]))
        self.assertFalse(g["authorizes_native_dispatch"])
        self.assertFalse(q["capsule_solver_dispatch"])
        self.assertEqual((q["Gate_6A_original"],q["Gate_6A_revised"],q["stage_6D"],q["stage_7"]),
                         ("REJECTED","PROPOSED_NOT_APPROVED","BLOCKED","BLOCKED"))
        self.assertEqual(q["campaign"]["capsule_CFD_admitted"],0)

    def test_pin_and_budget_records(self):
        ledger=rows(HERE/"NATIVE_EXECUTION_LEDGER.csv")
        self.assertEqual(len(ledger),11)
        self.assertEqual(sum(int(r["load_step_solves"]) for r in ledger),14)
        self.assertTrue(all(int(r["solver_exit"])==0 for r in ledger))
        for run in ledger:
            d=HERE/"NATIVE"/run["case"]
            self.assertEqual(sha(d/"case.inp"),run["deck_sha256"])
            self.assertEqual(sha(HERE/"FROZEN_REVISED_ACCEPTANCE_CRITERIA.json"),
                             data(d/"INPUT.json")["historical_criteria_sha256"])


if __name__=="__main__":
    unittest.main(verbosity=2)
