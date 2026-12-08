# Review: learner-first pre-commit verification

Base: c0892031dbb57c2be5e82291fd65c79b1bfa8ec8. Scope: DID-28, RES-10, DID-23, OPS-01/03. No learning pages or assessment IDs changed. The new authoring rules apply prospectively to changed learning files; existing pages are not re-certified.

## Authoring and design review

The new verify-learning-content skill is the final semantic gate and reuses the technical/didactic review skills. Requirements, AGENTS.md, learning design, writing/visual standards, authoring/review skills, templates, architecture and roadmap are aligned. A single receipt format records readiness, precise scope and evidence, repair rounds, test limitations and exact Git blob IDs. The deterministic check requires a new or changed receipt matching each changed learning path, including removals. It checks staged data instead of working-tree data and compares the PR diff with its merge base. Optional local hooks cover commit and push. The GitHub API bypasses local hooks, so agent instructions require semantic verification before any learning-content commit-creating write and CI checks receipt freshness.

## Verification scope and limitations

This is a policy/tooling PR, not a learning-content PR. The new receipt is not required for its own policy files. The semantic skill has not yet been evaluated with a real learner or independent model. Its judgment is an attestation, not a proof of didactic quality; a malicious author could forge a receipt. Browser, human learner and autonomous worker tests have not been performed. Local hooks require installation; branch protection needs owner configuration. Unit/integration tests and the CI workflow check the deterministic component. CI evidence is to be checked on the final PR. No new dependency, model call, deployment setting, public learner data or auto-merge.
