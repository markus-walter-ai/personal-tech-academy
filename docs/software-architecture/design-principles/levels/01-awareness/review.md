# Review notes — architecture design principles, Level 1

Base revision: 02e98e61ef55176704640de007b9aad94cc77a9e.

## Scope and requirements

KNO-02/03/04/07/08, ASM-01/02, DID-01/03–11/18–22, OPS-03/07. New root domain and one concept; no engine changes. Level 1 only. Levels 2–5 and optional units remain planned. General programming literacy assumed. The profile target roles and 60-minute daily budget informed the reading sessions; no verified skill level inferred and no personal task record changed.

## Skills and templates

Read the repository requirements, architecture, roadmap, learning design, writing standard, agent rules, profile and reference system. Read knowledge-architecture, research-technology, learning-planning, design-curriculum, identify-prerequisites, create-learning-chapter, explain-concept, create-learning-unit, design-visual-explanation, anticipate-questions, design-assessments, review-didactics, review-technical-accuracy, review-documentation, simplified-technical-english and define-technical-terms. Read topic, level, unit and definition templates and topic, exercise and question schemas. No teaching contract changes were necessary; this chapter applies the existing contract.

## Author self-review

- Main page contains the teaching content, not a navigation-only page.
- Three reading sessions progress from local responsibilities to network failures, then retries and scale.
- Ten Mermaid diagrams and 17 definition boxes on the main page; eight revealable checks. One additional exercise diagram.
- Order 42 and key K123 remain consistent. Failure examples distinguish order acceptance from email delivery and payment success. The retry example calls out atomicity and concurrent duplicate requests. Scaling figures are illustrative and conditional.
- Assessment, exercise and interview records have stable IDs and separate solutions. No practical implementation or production competence is claimed.
- Existing canonical locations were checked by path and a repository keyword search; no architecture principles node was found. Full graph validation remains pending.
- Primary reference links are provided; full retrieval of the linked pages was not confirmed in this session. Technical review is provisional.

## Checks not run

No local schema validator, graph validator, link checker, Zensical build, Mermaid rendering, tablet browser test, executable lab or independent learner test was run. No independent reviewer has approved this material. Review the draft before merge. No deployment or auto-merge was requested.

## AWS mapping revision — 2026-12-08

Base: cd46fe84680c1f5c2c3061e002f30dbca393b047. Scope: DID-26 and KNO-07/08, RES-04/07, DID-03–09/18–25. Existing Level 1 content and assessment IDs preserved. Added one AWS example after each of seven concept sections and the combined design. Eight additional Mermaid diagrams. The same order 42, key K123, cart 7 and example throughput values are retained. The generic reading path remains complete.

Loaded current repository rules, design documents, profile, reference system, applicable skills and templates. Aligned AGENTS.md, REQUIREMENTS.md, LEARNING_DESIGN.md, eight skills, level and unit templates, and a new concrete-technology-example template. No changes to the knowledge engine, infrastructure, or existing service configuration.

Primary sources consulted: ECS/Fargate and scaling documentation, RDS overview, SES API and sending process, SQS standard queues and visibility timeout, AWS Prescriptive Guidance transactional outbox, Well-Architected loosely coupled dependencies and reliability principles, PostgreSQL unique constraints, AWS Builders' Library retries. Official source links appear inline. Examples use stable service concepts without a pinned runtime version. The general chapter's earlier unverified-source note is retained for its original sources.

Technical self-review: no claim that SQS and RDS writes are atomic across services; outbox used for reliable handoff. No exactly-once email claim. RDS uniqueness and transaction protect business writes only if application implements the key contract. ECS scaling cannot fix database bottlenecks. SES acceptance is not final delivery. No deployed architecture or cost estimate.

Didactic self-review: AWS examples follow generic examples, reuse one scenario, define new services, explain diagrams, tie the design to the principle, and identify costs and application responsibilities. New transfer check covers SQS limitations. All eight AWS examples now have explicit application responsibility, benefit, limit, diagram and source links. DID-26 coverage: 1 simplicity/ECS-RDS; 2 modularity/ECS-SES; 3 coupling/SES adapter; 4 failure/outbox and worker; 5 asynchronous/SQS; 6 idempotency/RDS constraint; 7 scaling/ECS-ALB; 8 combined design. Independent technical review, CI for this revision, browser rendering, tablet/keyboard checks, AWS deployment and learner validation remain unverified at authoring time.

## Diagram fidelity revision — 2026-12-08

DID-27, DID-23/24, KNO-08, OPS-01. Starting revision of the pending AWS PR: a53bfd3345b013076f9743ef03342dc66b51c9c8. Nine key Mermaid blocks replaced by local, editable SVG teaching assets: responsibilities, coupling, generic/AWS fault isolation, SQS, stateless comparison, ECS scaling, and generic/AWS combined architecture. Nine Mermaid blocks remain, including the sequence diagrams and simple flows. Existing lesson prose, definitions, AWS examples and assessment IDs retained. Assets use a fixed light canvas, semantic palette, role labels, arrowheads, visible captions and alt descriptions. Added reusable flow/comparison SVG templates and Markdown templates, updated requirements, learning design, agent rules, four skills, CSS and CI. The pending AWS PR is extended to prevent overlapping changes and provide one CI run for the final chapter. No new dependencies or active SVG content. Source and built-site validator checks are added; CI results, actual browser rendering at narrow/tablet/desktop widths, and independent visual review remain unverified at authoring time.
