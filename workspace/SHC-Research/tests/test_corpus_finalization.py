import importlib.util
from pathlib import Path
SPEC=importlib.util.spec_from_file_location('fixed_corpus_finalizer',Path(__file__).resolve().parents[1]/'scripts/finalize_corpus_math.py')
MODULE=importlib.util.module_from_spec(SPEC);SPEC.loader.exec_module(MODULE)

def test_never_run_while_review_or_resource_is_active():
    assert not MODULE.safe_to_run('RUNNING',0,False)
    assert not MODULE.safe_to_run('COMPLETED',1,False)
    assert not MODULE.safe_to_run('COMPLETED',0,True)

def test_confirmed_quiescent_terminal_review_allows_only_fixed_math():
    assert MODULE.safe_to_run('COMPLETED',0,False)
    assert MODULE.safe_to_run('FAILED',0,False)
