import pytest
from shc.local_mcp_tool_gate import validate_call
def message(name='scientific_role_context',args=None):return {'tool_calls':[{'function':{'name':name,'arguments':args or {'role':'science'}}}]}
def test_exact_readonly_role_context_is_accepted():
    assert validate_call(message(),'science')['arguments']=={'role':'science'}
def test_shell_or_solver_calls_never_dispatch():
    with pytest.raises(PermissionError):validate_call(message('run_code',{'code':'solver.iterate()'}),'science')
def test_extra_arguments_and_cross_role_are_rejected():
    with pytest.raises(PermissionError):validate_call(message(args={'role':'fluent'}),'science')
    with pytest.raises(PermissionError):validate_call(message(args={'role':'science','path':'private'}),'science')
def test_missing_or_multiple_tool_calls_fail_closed():
    with pytest.raises(ValueError):validate_call({},'science')
    with pytest.raises(ValueError):validate_call({'tool_calls':message()['tool_calls']*2},'science')
