# Optional GitHub auto-merge

Use native GitHub auto-merge, not a custom privileged merge workflow.

## Setup (repository owner)

1. In Settings → General → Pull Requests, enable Allow auto-merge.
2. In Settings → Rules → Rulesets (or Branches → Branch protection), require a pull request before merging into main.
3. Require the documentation build status check. Use its exact name from a successful PR check run. Require up-to-date branches where appropriate.
4. Prevent bypass of these rules and direct pushes by automated authors. Keep the existing deployment approval and PUBLISH_DOCS gate.
5. Verify the rule with a test PR before using auto-merge.

GitHub auto-merge is opt-in per PR and waits for required reviews and status checks. It is not a guarantee of factual correctness. Continue to require owner approval for changes to workflows, permissions, agent rules, schemas and architecture. Do not weaken rules to enable auto-merge. Do not introduce a pull_request_target workflow to merge untrusted code.

The repository currently has Allow auto-merge disabled. The connected integration cannot modify repository settings or verify branch protection. The existing no-auto-merge authoring rule remains in effect until the owner configures and approves an explicit policy change. This document does not enable auto-merge.

Sources: [GitHub auto-merge](https://docs.github.com/en/pull-requests/how-tos/merge-and-close-pull-requests/automatically-merging-a-pull-request), [protected branches](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches), accessed 2026-12-08.
