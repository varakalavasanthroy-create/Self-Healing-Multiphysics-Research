"""Heartbeat logic only. External egress is disabled until documented IT approval."""
from dataclasses import dataclass
import datetime as dt
from urllib.parse import urlparse

@dataclass(frozen=True)
class HeartbeatPolicy:
    interval_seconds:int=60
    grace_seconds:int=180
    enabled:bool=False
    it_approval_reference:str|None=None
    approved_hostname:str|None=None
    def validate_destination(self,url):
        if not self.enabled or not self.it_approval_reference:raise PermissionError('External heartbeat requires documented college IT approval')
        parsed=urlparse(url)
        if parsed.scheme!='https' or parsed.hostname!=self.approved_hostname or parsed.username or parsed.password or parsed.port not in {None,443}:
            raise ValueError('Exact approved HTTPS heartbeat destination required')
        return True
    def missed(self,last_reported,now):
        if not last_reported:return {'state':'NO_BASELINE','alert_eligible':False}
        age=(now-last_reported).total_seconds()
        if age<0:return {'state':'CLOCK_SKEW','alert_eligible':False}
        return {'state':'MISSED' if age>self.interval_seconds+self.grace_seconds else 'REPORTING',
                'age_seconds':age,'alert_eligible':self.enabled and age>self.interval_seconds+self.grace_seconds}

def recovery(previous,current_health):
    return previous=='MISSED' and current_health is True
