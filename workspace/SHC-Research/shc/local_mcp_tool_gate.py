"""Validate one narrow model-requested read-only MCP call before dispatch."""
ROLES={'science','matlab','structural','fluent'}
def validate_call(message,expected_role):
    if expected_role not in ROLES:raise ValueError('Unknown role')
    calls=message.get('tool_calls')
    if not isinstance(calls,list) or len(calls)!=1:raise ValueError('Exactly one read-only context call required')
    function=calls[0].get('function',{})
    if function.get('name')!='scientific_role_context':raise PermissionError('Unapproved model tool; no dispatch')
    if function.get('arguments')!={'role':expected_role}:raise PermissionError('Unexpected role/arguments; no dispatch')
    return {'name':'scientific_role_context','arguments':{'role':expected_role}}
