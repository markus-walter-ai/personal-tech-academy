# Checked auto-merge policy

**Owner preference (2026-12-09):** Routine requested learning changes should be merged after review and successful CI without another manual confirmation. This replaces the earlier blanket no-auto-merge policy.

**Owner preference (2026-12-12):** The owner does not want to be asked before merging. Every change the owner requests in a chat, including new topics and changes to the learning design, skills, templates or agent prompts, is merged after the learning verifier, the receipt check and green CI for the exact head. The explicit request in the chat is the owner authorization for that particular change. Secrets, permissions and paid API execution still need their own explicit request.

## Default for supervised authoring

1. Create a feature branch. Run the required learning verifier and record exact file identities.
2. Push and open or update the pull request.
3. Prefer native GitHub auto-merge for that PR only if the repository setting and enforced required checks are verified. GitHub waits for required reviews and checks.
4. If native auto-merge is not configured, inspect the current PR head and the documentation build and every applicable check for that exact head. If they pass, the PR is mergeable and required reviews are satisfied, merge through GitHub's PR API with the expected head SHA. Do not use an administrative bypass.
5. Repair failures and re-review changed learning files. Do not merge while checks are missing, pending or failed. If the head or base changes, recheck the final candidate. Report any unresolved blocker and the actual merge result.

Routine learning changes include documentation, examples, diagrams, exercises and their verified review receipts. Changes to workflows, permissions, secrets, schemas, agent rules, merge policy or architecture need explicit owner authorization for the particular change. This policy does not waive any GitHub-required review, owner opt-in for paid research, deployment approval, or confidentiality checks. Do not add a privileged merge workflow or push directly to main.

## One-time GitHub setup (repository owner)

1. Settings → General → Pull Requests → Allow auto-merge.
2. Settings → Rules → Rulesets (or Branches → Branch protection): require PRs into main and require the documentation build status check (use the exact check name shown by the successful build, currently build in Build and publish documentation). Require up-to-date branches where appropriate.
3. Prevent bypass by automated authors. Keep the existing deployment approval and PUBLISH_DOCS gate.
4. Verify with a test PR before enabling native auto-merge on unattended agent output.

The owner-approved paid Knowledge Creator pilot currently opens a PR, not an unattended merge. The owner label still authorizes API usage, not permission to change infrastructure. Use the supervised exact-head merge process until native auto-merge and enforced checks are verified.

## Last verified configuration

2026-12-09: GitHub reported allow_auto_merge=false and main protected=false, with no required status checks in the returned branch metadata. The connected integration cannot change repository settings; detailed branch-protection access was denied. The policy is approved, but native auto-merge is not configured. Until setup is complete, the agent must explicitly inspect successful PR CI before merging. Do not claim that changing this Markdown file enables GitHub auto-merge.

Sources: [GitHub auto-merge](https://docs.github.com/en/pull-requests/how-tos/merge-and-close-pull-requests/automatically-merging-a-pull-request), [repository auto-merge settings](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/configuring-pull-request-merges/managing-auto-merge-for-pull-requests-in-your-repository), [protected branches](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches), accessed 2026-12-09.
