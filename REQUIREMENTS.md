# Anforderungen

> [CONTENT_RULES.md](CONTENT_RULES.md) hat Vorrang für alle Inhalte (Entscheidung des Owners, 2026-12-27). Plattform-Anforderungen (KNO, RES, PLN, ASM, OPS) gelten weiter. Ausnahmen: Lerntiefen (KNO-03), Templates je Stufe (KNO-07) sowie Übungen und Fragen je Stufe (ASM-01, ASM-02) sind ein Angebot. Alle DID-Anforderungen sind Empfehlungen; ihre IDs bleiben für ältere Reviews erhalten.

Entwurf zur Freigabe. IDs bleiben stabil. Alle Kriterien beschreiben Sollzustände, keine Testergebnisse.

| ID | Anforderung | Akzeptanzkriterium |
|---|---|---|
| KNO-01 | Markdown/Git als kanonische Wissensquelle, YAML-Metadaten | Inhalt ohne proprietäre Plattform lesbar |
| KNO-02 | Rekursiver selbstähnlicher Knowledge Node mit Übersicht, stabiler ID und Kindern | Domäne, Thema und Detail haben denselben Vertrag |
| KNO-03 | Fünf Lerntiefen als verzweigter Lernpfad, unabhängig von Baumtiefe | Level 1 Understand, 2 Trace, 3 Decide, 4 Build, 5 Operate (Ordner 01-understand bis 05-operate); Pfad 1 → 2 → 3 und 2 → 4 → 5; fehlende Stufen sichtbar |
| KNO-04 | Eine kanonische Heimat pro Konzept, Querverweise statt Kopien | IDs eindeutig, alle Referenzen auflösbar |
| KNO-05 | Typisierte Beziehungen parent, prerequisite mit Mindestlevel, related, alternative, used_by, implementation, extends | Graph prüft Eltern- und Voraussetzungspfad auf Zyklen |
| KNO-06 | Automatische Übersichten, Breadcrumbs, Topic Explorer, Dependency Explorer, Backlinks, Level-Wechsel, Lernpfade, Volltextsuche | Neue Nodes ohne manuelle Navigationspflege sichtbar |
| KNO-07 | English by default; STE-inspired plain language; motivation, architecture, flows, examples, trade-offs, failures and sources | Jede Stufe erfüllt passendes Template; Ausnahmen begründet |
| KNO-08 | Mermaid/C4 and curated SVG diagrams; realistic enterprise examples | Diagramme rendern, fachlicher Review |
| KNO-09 | Tablet-taugliche HTML-Oberfläche und Offline-Lesen | Navigation/Suche auf Zielgeräten getestet |
| RES-01 | Research Inbox für Stichwörter, mehrere Themen, Fokus und optionales Ziellevel | Jeder Auftrag hat ID, Status und Ergebnislink |
| RES-02 | Hintergrundverarbeitung mit GitHub Actions | Freigegebenes Issue startet Worker unabhängig vom Laptop |
| RES-03 | Knowledge Architect prüft Bestand, Einordnung, Voraussetzungen, Redundanz | Plan benennt neue/geänderte Nodes und Begründung |
| RES-04 | Research Agent nutzt offizielle Quellen, Standards, Primärquellen | Quellen-URL, Versionsstand, Prüfdatum, Unsicherheit dokumentiert |
| RES-05 | Agent erstellt Kapitel, Diagramme, Übungen und Interviewfragen bis zum benötigten Ziellevel | PR mit vollständigem Diff; Auto-Merge nach erfolgreicher Prüfung gemäß OPS-03 |
| RES-06 | Review Agent prüft Fakten, Didaktik, Struktur, Sicherheit und Redundanz | Review und deterministische Checks vor Freigabe |
| RES-07 | AGENTS.md und aufgabenspezifische SKILL.md samt Templates verpflichtend laden | PR nennt Skills, Ausgangsrevision und Checks; fehlende Regeln blockieren |
| RES-08 | Deduplikation, Budget, Timeout, Wiederanlauf, Fehlerstatus | Doppelte Events erzeugen keine doppelten PRs |
| RES-09 | Externe Quellen und Issues als untrusted data behandeln | Keine fremden Anweisungen ausführen; begrenzte Rechte und Schreibpfade |
| RES-11 | Bound and authorize the Knowledge Creator pilot | Only an owner-created, owner-labeled research issue with explicit activation starts the worker. One new Level 1 topic under an existing parent; fixed issue branch, no existing-topic overwrite, no generated code execution, at most eleven model requests and three reviews, exact source and review audit, PR only. Block unsupported requests and failed checks. |
| RES-10 | Verify learning content before commit and push | The agent loads verify-learning-content; reviews the candidate before its first commit, corrects blockers and rechecks the final files. If the repair budget is exhausted, stop with blocked status. An evidence receipt covers exact changed file blob IDs; CI rejects missing, stale or non-ready receipts. Git hooks are optional local enforcement, not a substitute for agent review. |
| PLN-01 | Separates persönliches Profil für Zielrollen, Ist/Soll, Zeit, Präferenzen | Profiländerung verändert keine fachlichen Nodes |
| PLN-02 | Learning Planner leitet Ziellevel und Priorität aus Zielrolle, Lücke, Relevanz, Lerngelegenheit, Abhängigkeit, Interesse ab | Begründung, Score falls bekannt, manuelle Übersteuerung |
| PLN-03 | Ist-Kompetenz differenziert nach Theorie, Architektur, Implementierung, Betrieb, Troubleshooting und Interview | Unbekannt nicht mit null Kompetenz verwechseln |
| PLN-04 | P0–P3, Lernzeit, Voraussetzungen, Abhängigkeiten | Task Board nach Status, Prio, Thema und Level filterbar |
| PLN-05 | Konkrete 15–60-minütige Tasks mit Inhaltslink, Übung/Prüfung und DoD | Tagesplanung 1–2 Hauptaufgaben in ca. 60 min |
| PLN-06 | Persistentes Board mit Backlog, Ready, In Progress, Blocked, Done und Wiederholung; Skill-Matrix, Roadmap | Genau eine Statusquelle, geräteübergreifend |
| PLN-07 | Zeitkritische reale Lerngelegenheiten bevorzugen | Frist berücksichtigen, keine vertraulichen Arbeitgeberdaten übernehmen |
| PLN-08 | Lernfortschritt aktualisiert Aufgaben und Zielplanung | Erledigte Aktivität ist nicht automatisch nachgewiesene Kompetenz |
| ASM-01 | Praxisübungen je verfügbarer Stufe mit Ziel, Voraussetzungen, Setup, Zeit, Erfolgskriterien, Hinweisen, separater Lösung | L1 Einordnung, L2 Diagramm und Vorhersage, L3 Architekturentscheidung, L4 Implementierung, L5 Fehleranalyse |
| ASM-02 | Interview- und Wissensfragen je Stufe, stabile IDs, erwartete Konzepte, Rubrik und Follow-ups | Antworten erst nach eigenem Versuch anzeigen |
| ASM-03 | Adaptives Quiz nach bearbeiteten Levels, Wissenslücken, Zielprofil, Wiederholungen und Zeit | Neue Inhalte nur als explizite Diagnose; Fragen einzeln |
| ASM-04 | Quick Quiz, Interview, Architecture Review, Troubleshooting, Hands-on, Flashcards | 5/15/30/60-min Sessions, adaptive Nachfragen |
| ASM-05 | Rubrikbewertung mit Teilpunkten, fehlenden Konzepten, Feedback und Unsicherheit | Korrigierbare Bewertung, nachvollziehbare Evidenz |
| ASM-06 | Praktische Kompetenz durch praktische Nachweise statt Quiz allein | Kompetenzdimensionen getrennt bewerten |
| ASM-07 | Spaced Repetition und Nachlernaufgaben | Fehler verkürzen Intervall; Wissenslücke erzeugt Task-Vorschlag |
| ASM-08 | Mündliche Interviewsimulation optional | Kontextbezogene Nachfragen, transparente Bewertung |
| ASM-09 | Persönliche Antworten, Evidenz und Lernfortschritt getrennt, privat, exportierbar und löschbar | Keine Rohantworten in Fachrepo/HTML |
| OPS-01 | PR-CI: Schema, Graph, Links, Markdown/Mermaid, Build, Codebeispiele, Secrets | Ruleset blockiert Merge bei Fehlern |
| OPS-02 | HTML-Deployment erst nach Merge auf main; geschütztes Ziel | Private Repo-Sichtbarkeit nicht mit Website-Sichtbarkeit gleichsetzen |
| OPS-03 | Feature branch, PR and owner-approved checked merge | Routine requested learning PRs may merge after exact-head semantic review and successful CI. Native auto-merge only with enforced required checks; sensitive changes require specific approval. No direct push or bypass. See AUTO_MERGE.md. |
| OPS-04 | Least privilege, Secrets, gepinnte Abhängigkeiten, Budget, Logs | Keine Zugangsdaten im Repo oder Prompt |
| OPS-05 | Portable Datenformate und austauschbare LLM-Anbieter | Wissensbasis ohne Agenten verwendbar |
| OPS-06 | Zensical zunächst, später optional FastAPI/SQLite | Statisches Lesen ohne Backend möglich |
| OPS-07 | Nur allgemeines bzw. zulässiges Wissen | Keine internen Arbeitgeber-Repos, Logs, Schnittstellen oder Kundendaten |

## Didaktische Anforderungen (ab Learning Design v2)

| ID | Anforderung | Akzeptanzkriterium |
|---|---|---|
| DID-01 | Geführter Einstieg ohne vorausgesetzte Fachkenntnisse des Themas | Startseite nennt Zielgruppe, Startpunkt, Zeit, Voraussetzungen und erste Lerneinheit |
| DID-02 | Kleine, geordnete Lerneinheiten je Level | Jede Einheit hat stabile ID, 10–30 Minuten Richtwert, messbares Lernziel, Vorgänger und nächsten Schritt |
| DID-03 | Problemorientierte Herleitung | Neue Konzepte beantworten eine zuvor formulierte konkrete Frage; Motivation vor Definition |
| DID-04 | Begriffsklarheit | Fachbegriffe beim ersten Gebrauch erklären; benötigte Grundlagen direkt verlinken; keine unerklärten Abkürzungen |
| DID-05 | Durchgängiges Referenzsystem | Order-Service-Szenarien konsistent; Abweichungen und illustrative Annahmen ausdrücklich benennen |
| DID-06 | Visuelle Erklärung | Diagramme nach Einführung ihrer Elemente; Pfeile, Grenzen, Steuerungs- und Datenpfad im Text erklärt |
| DID-07 | Progressive Disclosure | Essentials im Lernpfad; Vertiefungen als optionale Links; kein Vorgriff als notwendiges Wissen |
| DID-08 | Aktiver Abruf und Transfer | Jede Einheit enthält mindestens einen Verständnischeck mit Lösung nach eigenem Versuch; jedes Level eine zusammenhängende Übung und Interviewfragen |
| DID-09 | Verständnisfragen und Fehlerbilder | Naheliegende Warum-/Wie-/Was-wenn-Fragen beantwortet; Grenzen und häufige Fehlannahmen explizit |
| DID-10 | Abschlussdiagnose | Kriterien pro Level, Aufgaben mit Lösung, prüfbare Evidenz; Wiederholung bei Lücke statt automatischer Behauptung von Kompetenz |
| DID-11 | Eigenständiger Didactic Review | Review protokolliert Begriffsreihenfolge, Lernziele, Frageabdeckung, Beispielkonsistenz, Quellen, offene Lücken und nicht ausgeführte Tests |
| DID-12 | Navigation auf Tablet | Geordnete Kursübersicht, Vor/Zurück auf jeder Einheit, keine Installation für Theorie und Denkübungen; Browser-Test als eigener Nachweis |
| DID-13 | Wiederverwendbare Lernbausteine | YAML/Markdown bleiben portabel; bestehende Topic-/Assessment-IDs erhalten; kanonische Einheiten statt duplizierter Artikel |
| DID-14 | Standardbibliotheken bevorzugen | Neue technische Abhängigkeiten oder eigene Infrastruktur nur mit begründetem ADR; statische Kursseiten zunächst ohne Engine-Erweiterung |
| DID-15 | Lernfeedback als Qualitätsnachweis | Tatsächlicher Lernender testet Einstieg und erklärt Konzepte ohne Vorlage; Feedback und offene Fragen führen zu Korrektur-PR |
| DID-16 | Praxisorientierter Einstieg für erfahrene Entwickler | Ein klarer Startlink führt ohne Auswahl einer Lerntiefe zu einem beobachtbaren Ergebnis; Referenzwissen bleibt separat erreichbar |
| DID-17 | Schrittweises Tutorial | Befehle, erwartete Ausgaben, Erklärung, Fehlerhilfe, sichere Umgebung und Cleanup; optionaler Lesepfad bei fehlender Umgebung |
| DID-18 | Vollständiger fachlicher Lesepfad pro Level | Die Level-Seite selbst vermittelt Definition, Motivation, Mechanismus, Beispiele, Grenzen und Verständnisprüfung für ihre Lernziele; keine obligatorischen Klicks in Units |
| DID-19 | Inhalt vor Navigation | Der erste sichtbare Abschnitt enthält eine konkrete fachliche Erklärung; Navigation und optionale Vertiefungen unterstützen sie. Review prüft die Seite isoliert ohne Navigation oder Setup. |
| DID-20 | English is the default learning language | New and revised lessons, diagrams, exercises, questions, solutions and learning tasks use English; legacy migration is explicit |
| DID-21 | STE-inspired clear technical language | One idea per sentence, active voice, consistent terms; target 20 words per instruction and 25 per descriptive sentence; exceptions reviewed |
| DID-22 | Visible definitions for new technical terms | A definition box explains each new core term at first substantial use; examples and boundaries where useful; rendering checked |
| DID-23 | Keep the authoring system aligned | Each change to learning design updates relevant skills, templates and requirements in the same PR; review reports actual changes |
| DID-24 | Consistent responsive visual learning design | Shared styles, readable diagrams, visible definitions, native course cards; desktop/tablet and keyboard checks documented |
| DID-25 | Interactive models when pedagogically useful | Model inputs and results are labeled, limitations and static fallback are visible, calculation tests pass, no tracking or external runtime dependency |
| DID-26 | Connect general architecture concepts to a concrete technology | For each relevant architecture principle, pattern or distributed-system concept, show a generic example first and a concrete AWS example directly after it. Use the same scenario, labeled diagram, service roles, remaining application responsibilities, limitations and verified primary sources. If no useful mapping exists, state why. |
| DID-27 | High-quality instructional diagrams | Choose a format per teaching goal. Prefer curated SVG for key comparisons and explanatory architectures; retain Mermaid for simple flows and sequences. Use the shared visual grammar, accessible labels, local safe SVG assets, responsive rendering and captions. CI validates SVG structure and built references; document actual visual review and untested viewports. |
| DID-28 | Learner-first verification and bounded repair | Every changed lesson is read in its final context. Verify comprehension, terminology, a minimal worked example, useful visualization, progressive structure, technical accuracy and active transfer. Record evidence by file/section, specific defects and corrections. No unresolved blocker may pass. Distinguish verified content from unperformed execution, rendering and human learner tests. |

## Orientation and reading-path requirements (DID-29–31)

| ID | Requirement | Acceptance evidence |
| --- | --- | --- |
| DID-29 | Orientation before example | Topic and theory-level entries start with a plain general definition, motivation, meaningful concept overview and clear reading path. Every example is explicitly identified and its actors introduced before use. Implementation entries explain the result and plan before the lab. |
| DID-30 | Separate guided reading from lookup | The core path is short, coherent, and sufficient for all declared outcomes and checks. Exhaustive comparison and optional provider/legacy detail have a labeled reference path; preserve useful knowledge and existing stable IDs. |
| DID-31 | Cold-start verification | Reviewer answers what/why/main families or parts/next step using only the actual opening, then performs full-page review. Missing orientation, unexplained actors or a mandatory reference detour block READY. Receipt records prefix and example evidence; the pilot rejects missing or out-of-order opening sections mechanically without claiming comprehension. |

## Breadth, problem derivation and essential depth (DID-32–35)

| ID | Requirement | Acceptance evidence |
| --- | --- | --- |
| DID-32 | Navigable technology landscape and prioritized scope | Map families/parts and overlaps; distinguish essential objectives from recognition and deferred depth. Existing canonical nodes reused; relevant missing depth explicitly planned. |
| DID-33 | Derive the problem before introducing the solution | Labeled minimal baseline, intended result, actual failure, simplest correction, remaining limit and reason for the next mechanism. Do not invent a failure or claim every newer option is better. |
| DID-34 | Real depth for essential concepts | Each selected technology has level-appropriate mechanism, actors, concrete input/action/result, failure or limitation, alternatives and check. Level 2 includes technical sequence/data and lifecycle; runnable and production depth are separate. No claim of depth from a glossary row. |
| DID-35 | Depth and coverage gate | Plan names current-level essentials and recognition/deferred items. Review evidence maps each essential to a real section, mechanism, worked example/result and failure/limit. Missing coverage blocks READY; comparisons use a consistent scenario. Do not require exhaustive deep dives. |

## Lesson recipe requirements (DID-36–39, Learning Design v3)

| ID | Requirement | Acceptance |
|---|---|---|
| DID-36 | Fixed lesson recipe and step shape | Each theory level page has What it is, Overview (map diagram and numbered path), 3 to 6 steps, Putting it together, Check your understanding, Next steps, Sources. Each step has a question title, one-sentence key idea, short explanation, one visual, one concrete example and one quick check. Key ideas alone tell the story. |
| DID-37 | Hard readability limits | Level 1 core prose at most 1,500 words, Level 2 to 5 at most 2,500; sentences at most 20 words; at most 2 new terms per step and 10 per Level 1 page; no unused acronyms; diagrams at most 7 nodes; at most one warning box per step. Review records the counts. |
| DID-38 | No known anti-patterns | No caveat overload, no term before its definition, no passing acronyms, no deeper-level material at Level 1, no repeated generic diagrams, no unconnected definition blocks (LEARNING_DESIGN.md section 4). |
| DID-39 | Varied check questions | 5 to 8 hidden-answer questions per level page mixing recall, explain, predict, spot the mistake and transfer; every key idea tested; answers follow from the page. |
| DID-40 | Branching level path with Decide after Trace | Level names, guiding questions, can-do outcomes and check types as in LEARNING_DESIGN.md section 7. Decide (Level 3) needs only Trace (Level 2); Build (4) and Operate (5) are an optional branch chosen per topic. Level 3 uses the Decide recipe with a decision map, decision guide, example ADR and scenario questions. |
| DID-41 | Phone-first diagram rules and page components | Diagram type chosen from the toolbox; caption question; fixed role classes and names; LR flowcharts at most 4 nodes, flowcharts at most 7, sequences at most 4 participants and 8 messages, tables at most 4 columns, code blocks at most 15 lines; fixed components for key idea, definition, deep dive, pitfall, optional detail and checks (LEARNING_DESIGN.md section 6). Checked by check_lesson_limits.py. |
| DID-42 | Overview topics and technology topics | An overview topic (level_model: overview) has Map, Understand and Decide; Decide requires its technology subtopics' Level 2 and holds the comparison, combinations and cross-cutting operations. Technology topics carry Trace, Build and Operate. No explanation is repeated; levels link with Deep dive boxes. The knowledge engine enforces the level model. |
| DID-43 | Minimal examples and question bank | Wherever possible, a named artifact (request, token, certificate, policy, check in code, configuration, command) is shown as a minimal realistic instance with its result (LEARNING_DESIGN.md section 2). The knowledge engine generates one "All questions" page per topic with every check question, quiz, interview and exercise. |
| DID-44 | Study aids | Generated key-idea summary per level page and glossary of all definitions; review mode and self-check marks in the browser only (no network, no repository records); all optional, the static page stays complete without JavaScript. |
