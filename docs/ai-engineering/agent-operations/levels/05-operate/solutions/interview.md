# Interview solution

First I decide who runs the loop and the tools: self-hosted for data and control, or a managed service to save platform work, if compliance allows. I estimate peak tokens per minute from traces, compare with the rate limits, and add queues and limit increases. Cost is measured per completed task and reduced with caching, shorter context and budgets. Prompt and model changes go through evals, a small canary and a rollback switch. For provider outages I rely on retries and queues, a fallback only if it passed the evals, and a reliable handover to people.
