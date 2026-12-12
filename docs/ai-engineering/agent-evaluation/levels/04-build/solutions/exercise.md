# Exercise solution

def failure_summary(agent, tasks, k):
    summary = {}
    for t in tasks:
        counts = {}
        for i in range(k):
            for name, ok in grade(t, agent(t.prompt, seed=i)).items():
                counts[name] = counts.get(name, 0) + (not ok)
        summary[t.id] = counts
    return summary

Test: assert failure_summary(fake_agent, [ADDRESS], k=8) == {'change-address-43': {'outcome': 3, 'no_forbidden_tool': 0, 'within_budget': 0}}. Result when this solution was run on 2026-12-12: 7 passed.
