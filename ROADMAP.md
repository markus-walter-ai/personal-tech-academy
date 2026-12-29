# Roadmap
Each milestone separate PR. Small tasks fitting roughly one hour per day; no guaranteed duration.
| Milestone | Definition of Done |
|---|---|
| M0 Foundation | Review requirements, architecture, agents, schemas, templates, profile and seed node |
| M1 Knowledge Core | Graph scanner/validator, auto-navigation, Zensical local; one topic fully developed through five levels |
| M2 CI / Reading | PR checks, build artifact, ruleset; explicitly approved protected deployment; offline test |
| M3 Research | Issue template, label/status, bounded API worker, source retrieval, mandatory pre-commit verifier/repair loop and evidence receipt, idempotent PR |
| M4 Planning | Calibrate profile, score, level targets, dependency order, persistent task board |
| M5 Assessment | Exercises/questions/rubrics, adaptive session, evidence and repetition |
| M6 Interactive UI | FastAPI/SQLite if required, auth, sync, export/deletion, interview/quiz UI |
| M7 Hardening | Error cases, budget, backup/restore, security, end-to-end testing |

Next: review M0, implement graph validation with invalid fixtures, set up local Zensical, complete OAuth learning example, establish PR checks. No external API required for M0/M1.

## Didactic checkpoint before Research Agent
Review Kubernetes Level 1/2 as guided courses, verify links/rendering, collect actual learner feedback and refine LEARNING_DESIGN.md. Only then scale automated content generation. Levels 3–5 retain their existing content until upgraded. No change to public hosting or personal progress storage.

## Knowledge Creator pilot status
M3 pilot code supports one new Awareness-level topic per owner-approved issue. The worker, skill loader, source retrieval, review/repair, staging, receipt and PR workflow are implemented in a feature PR. Before scaling: configure opt-in and credentials, run an actual owner-approved pilot issue, review source quality and rendered diagrams with the learner. Extend to existing-topic updates, multiple topics, Levels 2–5, prerequisite planning and private task scheduling only after successful pilot evaluation.

## Content status and next milestone (2026-12-12)

All Kubernetes levels (1 to 5), the M2M Auth overview and its technology topics follow Learning Design v3. Next content milestone: **architecture principles** (P0 backend architecture). The curriculum is in `docs/software-architecture/design-principles/coverage-plan.md`, the task plan in `learning/plans/architecture-principles-plan.yml`. Order: Level 1 of modularity, resilience, data consistency, scalability and evolvability; then their Level 2; then the overview's Level 3 Decide (including backend versus embedded); then Build and Operate labs. One PR per level, each with verifier receipt and green CI. M4 Planning (scoring, board) is still open; the plan file is the interim status source.

AI agents (P1): the framework overview (Level 1 and 3) exists. The deep-dive curriculum (agent loop, tools and MCP, context engineering, patterns, security, evaluation, operations, then LangGraph and Claude Agent SDK labs) is in `docs/ai-engineering/coverage-plan.md`, the task plan in `learning/plans/ai-agents-plan.yml`. It follows the architecture principles milestone unless the owner reprioritizes.

## Open topic requests

Requested by the owner, not started. Remove an entry when its page is merged.

| Topic | Reader question | Scope to cover | Requested |
|---|---|---|---|
| Policy engines: Open Policy Agent (OPA) and Cedar | How do I connect a policy engine to an agent and its tools? | where the engine runs (library, sidecar, service, gateway); what the request and the answer contain; rules in Rego and Cedar for the same support agent; tests and versioning of rules; what happens when the engine is down; when a config file with a small check is enough. Build on [Agent Security, Build](docs/ai-engineering/agent-security/levels/04-build/index.md). | 2026-12-29 |
