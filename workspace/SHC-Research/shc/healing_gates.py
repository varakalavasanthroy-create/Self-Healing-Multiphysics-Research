"""Explicit capillary-to-pre-opened-fixture admission. Never authorizes fracture."""
import math
def finite_fixture_admission(report,prefect_state):
    if prefect_state!='COMPLETED':raise ValueError('Authoritative capillary Prefect run is not completed')
    if report.get('status')!='VERIFIED_NUMERICALLY_SYNTHETIC_CAPILLARY':raise ValueError('Capillary numerical verification has not passed')
    for key,limit in [('mesh_front_relative_change',.02),('dt_front_relative_change',.01)]:
        value=report.get(key)
        if type(value) not in (int,float) or not math.isfinite(value) or not 0<=value<=limit:raise ValueError('Refinement gates not passed')
    expected={'common_coarse_03','common_middle_03','common_fine_03','time_middle_03','time_fine_03'}
    rows=report.get('results')
    if not isinstance(rows,list) or len(rows)!=5 or {r.get('execution_id') for r in rows}!=expected:raise ValueError('Complete distinct three-mesh/three-time family evidence required')
    if any(r.get('mass_balance_passed') is not True for r in rows):raise ValueError('Liquid-conservation evidence missing')
    return {'scope':'SYNTHETIC_PRE_RUPTURED_FINITE_INVENTORY_CFD_ONLY','structural_rupture_approved':False,'curing_approved':False,'mechanical_recovery_approved':False,'physical_validation':'NOT_ESTABLISHED'}
