# Architektur
Status: Vorschlag, nicht deployt.

```mermaid
flowchart TD
 U[Lernender] --> I[Research Inbox]
 I --> W[GitHub Actions Worker]
 W --> K[Knowledge Architect]
 K --> L[Learning Planner]
 L --> R[Research Agent]
 R --> V[Technical and didactic review]
 V --> Q[Pre-commit learning verifier]
 Q -->|Needs revision| R
 Q -->|Ready| C[Commit and push with receipt]
 Q -->|Budget exhausted| X[Blocked]
 C --> PR[Pull Request and CI]
 PR --> H[Owner authorization and green checks]
 H --> G[Git main]
 G --> B[Graph und HTML Build]
 B --> S[Private Reading UI]
 G --> A[Assessment Engine]
 U --> A
 A --> P[(Private Progress Store)]
 P --> L
 L --> T[Learning Task Board]
 A --> T
 U --> T
```

## Wissen
Jeder Node besitzt stabile ID, genau einen parent außer Root, Metadaten, index.md und 0–5 kumulative Levels. Kinder und Backlinks aus parent/relations ableiten. Pfad ist keine Identität. Prerequisite enthält topic_id/min_level. Verweise und Zyklen auf (topic,level)-Ebene prüfen, inklusive Vorstufen. Hierarchie und Lerntiefe unabhängig. Eine kanonische Heimat; andere Themen verlinken. Pro Level Theorie, Ziele, Praxis, Interview, Assessment, Quellen; Lösungen separat.

## Build
Scanner liest topic.yml, validiert JSON-Schemas, erstellt Graph, prüft IDs, Relationen, Levels, Erreichbarkeit und Zyklen. Generiert Breadcrumbs, Themenbaum, Tiefennavigation, Backlinks, Dependency Explorer, Lernpfade. Zensical ist vorgeschlagener Renderer; responsive und Offline-Paket testen. Keine öffentliche Website ohne explizite Freigabe: privates Repo garantiert keine private Pages-Seite. Generierte Navigation ist kein zweiter kanonischer Bestand.

## Research Pipeline
Issue (Stichwörter/Fokus/Level) → bewusstes Label research → Worker prüft Initiator und Request-ID → Feature Branch → AGENTS/Skills laden → Knowledge Architect plant → Learning Planner bestimmt Ziellevel → Recherche mit Quellen → Inhalte/Labs/Fragen/Tasks → Review und Validator → Pre-commit learning verifier → repair loop or blocked → commit/push with evidence receipt → CI and PR + Issue-Link. Owner authorization, green checks, Merge, Build (see AUTO_MERGE.md). Aufgaben idempotent erst nach Merge aktivieren. Externe Inhalte als Daten behandeln. Kein ungeprüfter Shell-Code. Begrenzte Kosten, Laufzeit, Umfang, Retry und Konfliktprüfung. LLM-API separat abgerechnet; Secret nur an vorgesehenen API-Client. GITHUB_TOKEN-Trigger und Freigaben prüfen, später optional GitHub App. Zunächst ein Orchestrator mit Skills statt vieler Prozesse.

## Learning & Assessment
Fachinhalt unabhängig vom persönlichen Profil. LearningTask referenziert Node, Level, Aufgabe, Fragen, Prio, Dauer, Abhängigkeiten, DoD. Board: zunächst YAML oder GitHub Projects nach Entscheidung, später SQLite; nur eine Statusquelle. Private Rohantworten/Evidenz außerhalb des Fachrepos und HTML. Ist-Kompetenz je Dimension; unbekannt = null. Ziellevel kumulativ, praktische Evidenz notwendig. Adaptive Session filtert bearbeitete Levels, Zeit, Zielrelevanz und fällige Wiederholungen, bevorzugt schwache Kompetenzen, variiert Fragen. Diagnose explizit. Nach Antwort: Rubrik, Teilpunkte, Feedback, Unsicherheit, Follow-up, event mit Frage-ID/Revision, Datum, Dimension. Wiederholungsintervalle initial 1/3/7/14/30 Tage als Vorschlag, später erprobten Scheduler evaluieren. Keine automatische Gleichsetzung Quizscore = Produktionskompetenz. Tagesbudget 60 min, 1–2 Hauptaufgaben plus Wiederholung.

## Entscheidungen
| ADR | Entscheidung | Trade-off |
|---|---|---|
| 01 | Markdown/YAML/Git | Portabel statt DB-first |
| 02 | Baum + typisierter Graph | Querverweise ohne Duplikate |
| 03 | Fünf kumulative Levels | Taxonomie unabhängig von Kompetenz |
| 04 | Zensical zunächst | Statische UI, austauschbar |
| 05 | Review, PR and checked merge | Owner-approved routine PRs can merge after successful checks; see AUTO_MERGE.md |
| 06 | Private Progress-Daten separat | Datenschutz und Export |
| 07 | Ein Orchestrator zuerst | Debugging und Kosten |
| 08 | Später FastAPI/SQLite | Erst bei interaktiver Notwendigkeit |

## Sicherheit und Tests
PR-Checks Schema, Graph, Links, Markdown/Mermaid, HTML, isolierte Labs und Secrets. PR-Beschreibung mit Anforderungen, Quellen, Skills, Tests und Risiken. Secrets nie committen, minimaler Rechteumfang, keine Arbeitgeberdaten. Deployment-Ziel erst freigeben. Alle Komponenten außer Dateien/Schemas/Beispiel sind geplant.

## Learning Design v2 (ADR 09)
Guided learning units are ordered Markdown pages inside each level, separate from the topic graph. Explicit course-index and previous/next links enable reading without new infrastructure. Existing schema and assessment IDs are unchanged. Static per-unit formative checks complement structured level assessment. The [didactic contract](LEARNING_DESIGN.md) and [reference system](docs/reference-system/index.md) are mandatory inputs for generation. Research, curriculum design and technical/didactic review are distinct roles, not necessarily separate processes. Learner feedback precedes automated scaling. Prefer existing libraries; no engine rewrite required for this milestone.

## ADR 10 – Static presentation and teaching models
Use native Zensical grids, admonitions and Mermaid. Add one shared CSS file and a small, dependency-free JavaScript file for registered interactive learning models. The knowledge graph, schemas and level content remain independent of the presentation. Models have static fallbacks, use no network or persistent storage, and do not execute infrastructure commands. Unit tests cover model calculations. A built-site smoke check verifies assets and model markup. Browser and learner review remain separate. No framework migration or backend is needed.

## ADR 11 – Hybrid instructional diagrams
Keep Mermaid for simple and sequence diagrams. Add curated static SVG assets for high-value teaching visuals under the DID-27 contract. Markdown references local SVG files; Zensical copies them as assets. No client-side diagram framework or external rendering dependency is added. A small standard-library validator checks the SVG subset and built image references. Browser visual review remains separate. Trade-off: precise layout and reproducible visuals require manual author/reviewer effort; use Mermaid when sufficient.

## ADR 12 – Pre-commit learning verifier and evidence receipt
Use a separate semantic verification stage before the first commit of candidate learning content. Specialized skills provide factual and didactic checks; verify-learning-content makes a final learner-first decision and returns blocking findings for at most two repair rounds. A review receipt lists exact Git blob IDs of changed learning files, including deleted paths. A standard-library checker compares the staged index or a PR's commit range with new/changed receipts. Optional versioned local hooks check commit and push; CI checks the PR even when an API bypasses hooks. This avoids adding a paid LLM call to the current CI and does not pretend deterministic code measures understanding. The future research worker must run the semantic stage before its commit operation and stop on blockers. No new runtime or merge service is introduced; checked merging follows AUTO_MERGE.md.

## ADR 13 – Knowledge Creator pilot
Implement the research pipeline as one bounded Python orchestrator (agents/knowledge_creator.py) with separate stateless model requests for planning, web research, curriculum/authoring, technical/didactic review and final verification. Use a provider adapter around the Responses API and its web search; only the research stage can use web search. The remaining stages return JSON data, not shell commands. Load the mandatory skills and templates from the trusted checked-out revision; include the existing topic catalogue for duplicate/parent checks. The pilot accepts one new Level 1 topic under an existing parent. Materialize files only in that new topic after semantic review, run trusted schema/graph/SVG/build checks, stage exact receipt and audit, then commit and open a PR in a separate workflow step. No model-issued command is executed. Owner-labeled issue, opt-in repository variable, fixed branch per issue, bounded calls/rounds/size/time and an owner-approved PR. The pilot currently opens PRs without enabling unattended merge; use native auto-merge only after enforced checks are configured (AUTO_MERGE.md). API keys are not in the repository or prompts. No runtime execution of generated examples, browser inspection or autonomous higher-level generation in this pilot. GitHub token approval and live model verification remain deployment prerequisites.

## ADR — Orientation-first learning entries

Keep the existing topic graph, level paths and renderer. Within the reading experience, separate an orienting entry, a self-contained guided core and optional lookup units. This is a didactic revision, not a new taxonomy or UI. The Knowledge Creator pilot adds an opening-section structural guard and explicit prefix-only review instructions with a separate prefix-only review before the full technical/didactic and final review. The maximum of eleven API calls and three review rounds remains unchanged: an extra review per attempted round may exhaust the call budget sooner, in which case the worker blocks rather than publishing. No scope expansion, dependency or automatic publication. The semantic reviewer remains responsible for meaning. See DID-29–31 and LEARNING_DESIGN.md v2.8.

## ADR — Essential technology scope and evidence

Keep the existing recursive topic graph and cumulative levels. Use independent canonical topic nodes for reusable essential technologies and links from broader surveys. A recognition catalogue is supplementary, not a list of mandatory deep dives. The pilot planning request returns a bounded essential/recognition/deferred scope plan. The final review returns one evidence record per essential objective with the actual core section and mechanism/example/limit evidence. The worker checks exact scope and section presence; the reviewer judges meaning. Store coverage in existing receipt structure evidence and audit plan. No receipt-schema migration, additional model call, expanded generation scope or deployment change. See DID-32–35.

## ADR 14 – Must, Should and Free instead of one fixed lesson form

Status: accepted by the owner, 2026-12-27. Supersedes the obligation to use fixed levels and the lesson recipe (ADR 03, ADR 09 and the orientation and scope ADRs). These texts remain as optional guidance.

**Context:** The rules had grown to 88 requirements and about 19,000 words. Every level needed seven files. Small topics such as decision records showed four empty levels as "planned". A strict check accepted diagrams that were unreadable on a phone.

**Options:** (a) keep the fixed form, (b) remove all rules, (c) separate a few Must rules from recommendations and leave the structure free per topic.

**Decision:** (c). CONTENT_RULES.md is the only source of obligations for content. Each Must rule has a reason and a check. Free form is the default format. Levels stay available for large topics. Existing topics are not converted.

**Consequences:** Topics fit their question better and need fewer files. Pages look less uniform. Quality depends more on the topic plan and the reading pass. The opt-in pilot keeps the strict recipe, because nobody guides it.

**Review this decision** when new topics repeatedly miss something that a former rule prevented.
