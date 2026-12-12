# Interview solution

Tasks hold a prompt and an outcome check that reads a clean test copy of the backend after each trial. Code graders check the outcome and hard path rules; a model grader is wrapped so it must reason and give a fixed verdict. Each task runs k times with per-task pass@k and pass^k. In CI a small regression set runs on each pull request and is compared with a stored baseline with a small tolerance; the full set runs nightly. The API key is a limited CI secret, fork PRs do not get it, and runs have a cost budget.
