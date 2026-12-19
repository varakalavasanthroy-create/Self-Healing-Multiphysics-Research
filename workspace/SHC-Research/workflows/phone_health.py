"""Small supported Prefect job to verify phone job lifecycle without a solver."""
from prefect import flow,task
from prefect.cache_policies import NO_CACHE
from shc.desktop_health import utc

@task(retries=0,cache_policy=NO_CACHE)
def verified_health_checkpoint(controlled_failure=False):
    if type(controlled_failure) is not bool:raise ValueError('Boolean test flag required')
    if controlled_failure:raise RuntimeError('CONTROLLED PHONE MONITOR FAILURE TEST: no solver executed')
    return {'observed_at':utc(),'operation':'Fixed metadata health checkpoint; no simulation launched','verified':True}

@flow(name='shc-phone-health-verification',retries=0,persist_result=True)
def phone_health(controlled_failure: bool=False):
    return verified_health_checkpoint(controlled_failure)
