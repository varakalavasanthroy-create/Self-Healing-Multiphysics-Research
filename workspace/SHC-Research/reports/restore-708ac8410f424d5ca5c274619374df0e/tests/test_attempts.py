import json
from pathlib import Path
from shc import core

def test_attempt_preservation(tmp_path,monkeypatch):
    monkeypatch.setattr(core,'ROOT',tmp_path)
    first=core.output_dir('case');core.save_json(first/'validated.json',{'value':1})
    second=core.output_dir('case');core.save_json(second/'failure.json',{'reason':'synthetic failure'})
    assert first!=second
    assert json.loads((first/'validated.json').read_text())=={'value':1}

