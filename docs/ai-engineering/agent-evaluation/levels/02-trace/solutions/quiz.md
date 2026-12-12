# Quiz solutions

- agent-evaluation-l2-passk: pass@k is the chance that at least one of k trials succeeds: 1 - 0.2^2 = 0.96. pass^k is the chance that all k succeed: 0.8^2 = 0.64.
- agent-evaluation-l2-path: Agents can reach a correct result by different valid paths, so an exact sequence check fails good runs and makes tests brittle. Check the path only for hard rules such as forbidden tools or call limits.
