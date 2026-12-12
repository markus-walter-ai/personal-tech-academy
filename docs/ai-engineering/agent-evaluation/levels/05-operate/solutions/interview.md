# Interview solution

I trace each session with spans for the agent run, model calls and tool calls, using the OpenTelemetry GenAI names, and record the agent version. Dashboards and alerts cover cost and tokens per session, p95 latency, tool error rates and turns, split by version. For quality I use outcome signals such as repeat contacts, a sampled model grader, user feedback and weekly human review. Important failures are anonymized and become eval tasks, capability first and regression once they pass reliably.
