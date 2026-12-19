import importlib.util
from pathlib import Path
import math,pytest
s=importlib.util.spec_from_file_location('paper_reproduction',Path(__file__).resolve().parents[1]/'scripts/reproduce_recovered_papers.py')
m=importlib.util.module_from_spec(s);s.loader.exec_module(m)

def test_time_base_uses_seconds_and_kelvin():
    E=46730;T=408.5;R=8.31
    expected=(5/60)*E/(R*T*T)*math.exp(E/(R*T))
    assert m.kissinger_A(5,E,T)==pytest.approx(expected)
    assert 1.59e5/expected==pytest.approx(60,rel=.01)

def test_invalid_temperature_or_heating_rate_rejected():
    with pytest.raises(ValueError):m.kissinger_A(5,46730,0)
    with pytest.raises(ValueError):m.kissinger_A(-1,46730,408.5)
    with pytest.raises(ValueError):m.kissinger_A(float('nan'),46730,408.5)
    with pytest.raises(ValueError):m.kissinger_A(5,46730,1e-9)
