import pytest
from shc.healing_gates import finite_fixture_admission
def good():return dict(status='VERIFIED_NUMERICALLY_SYNTHETIC_CAPILLARY',mesh_front_relative_change=.01,dt_front_relative_change=.005,results=[{'execution_id':n,'mass_balance_passed':True} for n in ['common_coarse_03','common_middle_03','common_fine_03','time_middle_03','time_fine_03']])
@pytest.mark.parametrize('state',['RUNNING','FAILED','UNAVAILABLE',None])
def test_unconfirmed_prefect_rejected(state):
    with pytest.raises(ValueError):finite_fixture_admission(good(),state)
@pytest.mark.parametrize('update',[{'status':'EXECUTED'},{'mesh_front_relative_change':.021},{'dt_front_relative_change':.011},{'mesh_front_relative_change':float('nan')},{'dt_front_relative_change':-1},{'mesh_front_relative_change':True},{'results':[]},{'results':[{'mass_balance_passed':False}]}])
def test_missing_scientific_gate_rejected(update):
    d=good();d.update(update)
    with pytest.raises(ValueError):finite_fixture_admission(d,'COMPLETED')
def test_numerical_gate_does_not_authorize_healing_claims():
    scope=finite_fixture_admission(good(),'COMPLETED')
    assert not scope['structural_rupture_approved'] and not scope['curing_approved'] and not scope['mechanical_recovery_approved']
    assert scope['physical_validation']=='NOT_ESTABLISHED'
