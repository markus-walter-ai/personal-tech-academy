# Exercise solution

async def validate_address(input_data, tool_use_id, context):
    address = input_data['tool_input'].get('new_address', '').strip()
    if not address or len(address) > 100:
        return {'hookSpecificOutput': {'hookEventName': input_data['hook_event_name'], 'permissionDecision': 'deny', 'permissionDecisionReason': 'The new address must have 1 to 100 characters.'}}
    return {}

In options(): HookMatcher(matcher=CHANGE_TOOL, hooks=[block_shipped_orders, validate_address]).

Tests: call validate_address with new_address '' and assert permissionDecision == 'deny'; call it with 'Hill Street 3' and assert the result == {}; optionally assert len(o.hooks['PreToolUse'][0].hooks) == 2. Result when this solution was run on 2026-12-13: 8 passed.
