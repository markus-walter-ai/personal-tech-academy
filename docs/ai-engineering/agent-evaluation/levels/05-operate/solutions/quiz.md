# Quiz solutions

- agent-evaluation-l5-spans: An invoke_agent span for the run, a span per model call with gen_ai.request.model, gen_ai.usage.input_tokens and gen_ai.usage.output_tokens, and an execute_tool span per tool call with gen_ai.tool.name and error status. Add the agent version as an attribute.
- agent-evaluation-l5-quality: It is a quality problem that technical metrics do not show. Read flagged and escalated transcripts, check the sampled model grades by version, and turn the found failure into an eval task.
