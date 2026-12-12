# Exercise solution

Cause: v2 makes the agent repeat get_order_status, so turns rise from 5 to 9; more turns mean more input tokens (cost) and more time (latency). Repeat contacts suggest answers also got worse. Likely trigger: a changed prompt or tool description in v2.

Compare: invoke_agent spans split by agent version, gen_ai.usage.input_tokens per session, number of execute_tool spans per session and their gen_ai.tool.name, and some transcripts side by side.

Action: roll back to v1 (or ship a fix) because cost and quality both suffer; then investigate in a test environment.

Eval tasks: 'Where is order 43?' with max_tool_calls 2 and an outcome check; an address change task with a call budget of 3. Add both to the regression set and add the turn count to the CI report.
