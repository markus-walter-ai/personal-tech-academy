# Learning Design v2

## Zweck und Zielgruppe
Die Academy ist ein Selbstlernkurs, keine bloße Enzyklopädie. Zielgruppe sind technisch erfahrene Menschen, die eine konkrete Technologie noch nicht sicher beherrschen. Allgemeines Programmierwissen ist hilfreich, Fachwissen zum neuen Thema wird nicht unterstellt. Ein Lernender soll verstehen, warum eine Komponente existiert, wie sie funktioniert und wie er eine Aussage überprüft. Vollständige Fragefreiheit ist nicht garantierbar; vorhersehbare Verständnislücken sollen systematisch geschlossen werden.

## Drei getrennte Dimensionen
- Topic-Hierarchie: fachliche Heimat im Knowledge Graph.
- Level 1–5: kumulative Tiefe (Awareness, Understanding, Implementation, Production, Expertise).
- Learning Unit: kleine sequenzielle Unterrichtseinheit innerhalb eines Levels. Eine Unit ist kein neuer Knowledge Node. Sie hat einen stabilen Dateinamen/ID und explizite Navigation. Unit-IDs können später von Aufgaben und Assessments referenziert werden.

## Entwurf vor Recherche
1. Definiere beobachtbare Fähigkeiten am Ende des Levels. Wähle die Zielgruppe und diagnostiziere Vorwissen, ohne es zu erfinden.
2. Erstelle eine Begriffs- und Abhängigkeitsliste: Welche Frage entsteht zuerst? Welche Begriffe sind dafür notwendig? Ordne Einheiten so, dass jede Erklärung auf bereits eingeführtem Wissen aufbaut.
3. Verwende ein konkretes Problem aus dem [Order-Service-Referenzsystem](docs/reference-system/index.md). Neue Technologien kommen erst hinzu, wenn ein Bedarf entstanden ist.
4. Recherchiere Primärquellen, vermerke URL, Abrufdatum und bei versionsabhängigen Aussagen die Version. Keine unüberprüften Behauptungen als Fakten.
5. Lege für jedes Ziel mindestens einen Abruf- oder Transfercheck fest. Aufwand realistisch schätzen, Pausen ermöglichen.

## Einheit
Verwende templates/unit/index.md. In 10–30 Minuten typischerweise ein Hauptkonzept, mit einer klaren Frage. Einstieg: Problem und Ausgangszustand. Danach Intuition, präzise Definition, schrittweiser Ablauf, Beispiel mit konkreten Zahlen/Objekten, Diagramm falls hilfreich, Abgrenzung, typische Fragen und Fehlerbilder. Definiere Begriffe bei erster Verwendung. Kleine Übungen sind auch ohne Rechner möglich; Lösung nach Versuch anzeigen. Beende mit Zusammenfassung, überprüfbarem Lernziel, Vor/Zurück und Überleitung. Keine künstliche Mindestwortzahl. Komplexe Konzepte aufteilen, nicht komprimieren.

## Level-Einstieg
Ein Level-Index ist ein selbstständig lesbares Lehrbuchkapitel mit tatsächlichem Fachinhalt. Er beginnt unmittelbar mit einer verständlichen Erklärung und führt ohne Pflichtnavigation bis zum Lernziel. Kursplan, Vorwissen-Links, Zeit, Übungen und Interview/Quiz unterstützen den Text, ersetzen ihn aber nicht. Die Wissensübersicht eines Topics bleibt separat. Einheiten liegen als Markdown unter levels/NN-name/units/; die bestehenden YAML-Records für Übungen/Fragen bleiben kanonisch. Kleine formative Checks stehen direkt in der Unit, Abschlussfragen behalten IDs/Rubriken. Für wiederverwendbare strukturierte Fragen künftig eine einzige Quelle und generierte Ansichten; bestehende Parallelseiten konsistent halten.

## Tiefe
L1: Problem, Nutzen, mentale Modelle, Grenzen, einfache Zuordnung. L2: interne Komponenten, Schnittstellen, konkrete Zustände, Ursache-Wirkung, vollständiger Ablauf. L3: eigenständige Implementierung mit Setup, prüfbarem Ergebnis und Cleanup. L4: Störung, Diagnose, Evidenz, Mitigation und Verifikation. L5: Alternativen, Architekturentscheidung, Risiken, quantitative Annahmen und Tests. Vertiefung nur optional vorziehen.

## Durchgängige Architektur
Referenzsystem ist ein fiktiver Order Service. Start mit einer HTTP-Anwendung, erweitere schrittweise: Container, Cluster, stabile Erreichbarkeit, Datenhaltung, Identity, Delivery, Telemetrie. Nur aktuell benötigte Bausteine im Diagramm zeigen. Geplante Komponenten und demonstrative Ersatzanwendungen markieren. Keine realen Arbeitgeberdaten. Keine zusätzliche Plattform nötig, um Theorie zu lesen.

## Didactic Quality Gate
Der Review ist unabhängig von der Autorrolle, soweit möglich; ein Selbstreview ersetzt keinen Lernertest. Prüfe jede Einheit gegen DID-01–15: Terminologie vor Gebrauch, lückenlose Kausalkette, Diagrammtexte, konsistente Beispielwerte, passende Quellen, erreichbare Links, Ziel-Check-Mapping, Lösungen, realistischer Aufwand. Dokumentiere konkrete Fundstellen und Korrekturen, fehlende Prüfungen und offene Fragen. Technische CI validiert Strukturen, nicht Verständnis. Human feedback remains important; never claim an unperformed learner test. Reviewed routine changes may merge after successful CI under the owner's standing authorization in AUTO_MERGE.md; do not bypass required reviews.

## Feedback
Nach jeder Einheit: Was konnte ich erklären? Wo musste ich suchen? Welche Begriffe oder Pfeile waren unklar? Nenne die Unit-ID und konkrete Stelle. Korrektur im Quelltext, nicht bloß mehr Umfang. Persönliche Ergebnisse privat halten. Die Academy misst nachgewiesene Kompetenz getrennt von gelesenen Seiten.

## Referenzen
- [Kubernetes Level 1](docs/cloud-infrastructure/container-orchestration/kubernetes/levels/01-awareness/index.md)
- [Kubernetes Level 2](docs/cloud-infrastructure/container-orchestration/kubernetes/levels/02-understanding/index.md)
- [Unit-Template](templates/unit/index.md)

## Ergänzung v2.1 – Praxisorientierter Einstieg für erfahrene Entwickler
Trenne die Lernreise vom fachlichen Wissensbaum. Ein Topic mit Praxis-Einstieg zeigt zuerst einen einzigen primären Startlink, beobachtbares Ergebnis, Zeit und notwendige Umgebung. Die detaillierte Referenz bleibt verlinkt; vorhandene IDs und Inhalte bleiben erhalten. Erkläre allgemeine Softwaregrundlagen nur bei Bedarf. Für technische Tools zunächst eine kleine, sichere Aktion mit Beispielausgabe, dann die entstandene Frage erklären. Pro Schritt: Ziel, konkreter Befehl, erwartete Beobachtung, Erklärung, Fehlerhilfe und nächste Aktion. Biete bei Infrastruktur-Tools möglichst einen optionalen Browser- oder Lesepfad an. Ein Playground darf nicht mit einem echten eigenen Cluster verwechselt werden. Vor schreibenden Befehlen Kontext und Namespace absichern; Cleanup erklären. Keine neue Engine oder UI allein für diese Lernreise. Ein Pilot aus drei Lektionen muss durch tatsächliches Lernfeedback evaluiert werden, bevor er auf weitere Themen übertragen wird.

## Ergänzung v2.2 – Content first, Navigation second
Die Auswahl eines Levels muss bereits das fachliche Lernen ermöglichen. Ein Inhaltsverzeichnis, eine Liste von Lernzielen, ein Link auf eine Unit oder ein optionales Praxis-Tutorial allein ist kein vollständiges Level. Schreibe pro Level eine zusammenhängende Kernerklärung, die direkt auf der Level-Seite sichtbar ist: Definition, Problem, schrittweise Herleitung, konkrete Beispiele, Diagramme, Grenzen und Fragen mit Antworten. Erkläre jede für das Ziel notwendige Aussage auf dieser Seite. Units vertiefen, üben oder liefern zusätzliche Beispiele; sie bleiben optional für das Verständnis des Kerntexts. Vermeide identische Textkopien und nutze vorhandene Inhalte als Basis einer eigenständigen Synthese. Das gilt auch für Level 2–5 und andere Technologien. Lesepfad und Hands-on-Pfad ergänzen sich; Installation ist keine Voraussetzung für das Verstehen. Ein kurzer Einstiegsabsatz muss bereits einen fachlichen Erkenntnisgewinn liefern. Prüfe im Review die tatsächliche Einstiegsseite ohne Links anzuklicken und ohne die generierte Navigation mitzuzählen. Erhalte bestehende IDs und URLs. Keine Engine-Erweiterung erforderlich.

## Version 2.3 – Simple English and definitions
English is the default for all new or revised learning material. Apply [WRITING_STANDARD.md](WRITING_STANDARD.md) and DID-20–23. Use short sentences, one main idea at a time and consistent technical names. The style draws on ASD-STE100 but does not claim formal compliance. Do not reduce the learning objectives or omit important limits. Explain each new core technical term in a visible definition box at its first substantial use. Use templates/unit/definition.md. Give a concrete example where it helps. Keep the main level page self-contained and use optional units for depth. All changes to the teaching approach must also update applicable skills and templates. Migrate legacy pages incrementally; English navigation alone is not a translated course.

## Version 2.4 – Visual and interactive learning
Follow [VISUAL_DESIGN.md](VISUAL_DESIGN.md) and DID-24–25. The level page is still a complete chapter. Use diagrams, definition boxes, short sections and clear typography to support reading. Use interactive examples for state changes and calculations when they add value. The explanation and static worked example must remain available without JavaScript. Keep the presentation layer separate from the knowledge model. Reuse native Zensical features and reviewed widget implementations. Do not generate decorative widgets or mandatory extra navigation.

## Version 2.5 – Generic concept and concrete implementation
Apply DID-26 to architecture principles, patterns and relevant distributed-system concepts. Teach the vendor-neutral problem and solution first. Then show an AWS example directly after the generic example. Reuse the same Order Service scenario, data and failure where possible. AWS is the default concrete cloud mapping for this learning path, not a universal recommendation. Do not force a mapping onto a concept that has no useful AWS equivalent.

Use [the concrete example template](templates/unit/concrete-technology-example.md). Explain the role of each service before its diagram. Trace the operation and the failure. State why the service fits, what the application must still implement, and one trade-off. Separate a conceptual example from a runnable lab. Link the official AWS service documentation or Well-Architected guidance, with retrieval date and version when applicable. Keep the generic reading path complete and the provider example optional for a reader who wants only theory. When the Academy has a canonical service chapter, link it instead of duplicating its full explanation. Do not invent a missing topic or link.

The reference implementation begins with ECS on Fargate, an Application Load Balancer and RDS for PostgreSQL. Add an outbox, SQS and SES only when a scenario needs them. Mark alternative architectures explicitly. New cloud deployments, costs, and operational guarantees require separate evidence and approval. Review checks every relevant principle for the paired example or an explicit exception.

## Version 2.6 – Instructional diagram fidelity
Apply DID-27 and VISUAL_DESIGN.md. Plan the question each diagram answers. Prefer a curated SVG for before/after comparisons and key system diagrams that need precise placement. Use Mermaid for simple flows, sequences and graphs where automatic layout is clear. Use the diagram templates; no new renderer or arbitrary executable SVG content. Preserve the same scenario, actor names and arrow semantics across generic and AWS examples. Provide a visible caption, meaningful alternative text, and a complete written explanation. Review the rendered result, not only the source. Automated structural checks cannot prove layout quality.

## Version 2.7 – Learner-first pre-commit verification
Apply DID-28 and RES-10 before committing learning content, not only during the PR review. Use the `verify-learning-content` skill as the final reviewer after the author and specialized reviews. Read the resulting chapter as an experienced developer who is new to the topic. Do not rely on the author's intention or a link directory. Explain the mechanism back from the text alone, then attempt the smallest worked example and one transfer question. A minimal example has a clear initial state, concrete input, action, observable output and explanation; include a contrast or failure where useful. For runnable examples include the command or code, expected output, prerequisites and safe cleanup as relevant. For conceptual examples a small scenario or diagram is sufficient; do not force runnable code into awareness-level material.

Check the actual diagrams, their labels and arrows, the order of terms, progressive disclosure and generic/AWS mappings where relevant. Identify precise blocking findings. Repair them before committing, then reread the entire affected section in context and repeat the check. The default budget is one initial review and two repair/review rounds; a remaining blocker stops commit and push. Record final evidence and file identity using LEARNING_VERIFICATION.md and the receipt template. Do not replace evidence with a numerical readability score or diagram count. Source/structural checks, rendered browser checks, execution and a real learner test are different kinds of evidence. A review receipt is an author/reviewer declaration; CI verifies its coverage and freshness, not its truthfulness. Prefer a separate reviewer context; self-review is a disclosed fallback.

## Version 2.8 — Orientation before examples

**This section takes precedence over earlier problem-first wording in v2.1–2.7.** Content-first means an immediately useful answer to the topic, not an unexplained scenario. A topic entry and each theory level must first answer the learner's question at the appropriate depth. A fictional example is a teaching device, not the definition of the topic.

### The first three minutes

1. **What it is:** give a direct, vendor-neutral definition in familiar words. Explain why the topic exists and where it appears in real systems. Start without fictional actors, case-specific data, commands or unexplained acronyms.
2. **Overview:** show the small set of important approaches, parts or dimensions and what distinguishes them. Give each a one-line meaning before listing specific technologies. Mark names for recognition only when their details are deferred. Explain overlap and boundaries. A table of contents or a flat glossary is not a concept map. For a narrow tool, use a map of its core components or workflow instead of inventing competing approaches.
3. **Reading path:** identify the first useful goal, what knowledge is assumed and what can be skipped. Use a short core reading estimate; separate the time for optional material. No need to memorize a catalogue.

The topic overview should be useful by itself in about three minutes. The first core lesson should deliver one complete mental model and worked example in a short session. Times are design targets, not measured promises.

### From overview to detail

Use question-shaped section titles. Introduce the smallest necessary set of terms. Then label the example explicitly: fictional/conceptual or runnable, its purpose, each actor and the initial state. Explain the mechanism in plain prose and only then show the diagram, request, code or detailed configuration. Give an observable result, one contrast and an immediate check. A definition box is not a substitute for connecting ideas.

Use two reading modes: a guided core path and an optional lookup reference. Keep every level's essential teaching, checks and assessed outcomes on its index. Move exhaustive taxonomies, legacy comparisons, secondary cases, provider configuration and extended labs to clearly labeled optional units when they interrupt the path. Do not lose valid existing knowledge. Link directly to the reference section or page, with a way back. An optional AWS mapping still follows its corresponding generic explanation (DID-26); mark it optional and keep the generic narrative complete without it. A brief mapping can remain inline.

At Level 3, start with **What you will build**, then **Overview**: a small build plan, result, prerequisites, setup boundaries. Explicitly label the lab and introduce its actors before code. The optional practice-first route may lead quickly to a safe action, but it does not skip orientation.

### Cold-start review

Before reading beyond the overview, the verifier must act as a new learner opening that page directly. Answer from the actual prefix only: What is this? Why do I need it? What are the main families or parts and how are they related? What should I read first? Identify the first unintroduced concept or unexplained actor. Do not use knowledge from later sections or from the author's intended answer. If the prefix cannot support these answers, return NEEDS_REVISION. Only then read the whole page and perform the existing technical and didactic review. Record concrete prefix evidence, the first example introduction, and a core-vs-reference separation finding in the existing receipt. Heading presence is a structural proxy only.

### Regression example

Unacceptable opening: "The Billing Service must read order 42 from the Order Service." This assumes a scenario before defining the subject. Better: "Machine-to-machine authentication lets software prove its identity to another system without a human signing in." Explain why and map shared secrets, tokens, key proof and platform identity. Then label the fictional Order Service example and introduce its actors. See templates/unit/learning-entry.md. Treat this as a reusable design pattern, not a requirement to use authentication categories in other topics.

## Version 2.9 — Essential depth, not encyclopedic depth

The orientation-first contract v2.8 remains in effect. Breadth and depth are separate design decisions. A learner needs a meaningful technology map, but does not need a full course for every historic or proprietary mechanism.

### Design the scope before authoring

Use map-technology-landscape and design-learning-progression. Identify the main families, important components, distinct dimensions and their overlaps. Inspect the existing graph before choosing canonical nodes. Classify each meaningful item as:

- Essential: required for the learner's current goal and level. Teach it with a mechanism, worked result, failure/limit and check.
- Recognition: a name, plain meaning, typical use and important boundary; no mandatory deep dive.
- Deferred: relevant but outside this level or request. State what is planned rather than claiming coverage.

Select a small essential set (normally one to six learning objectives for a level). Explain the choice using learning goals, practical relevance, prerequisite value and conceptual coverage, not claimed popularity without evidence. A narrow technology need not invent alternatives. Deep dives for independent, reusable technologies belong in their canonical topic, with links from broader topics. Reuse an existing topic; do not duplicate it under every family. Use the existing five levels and stable paths. Never mark levels available before their teaching, assessment and solution files exist.

### Derive the problem, then the mechanism

After the orientation, show the smallest initial situation without the new technology. Name the intended result and demonstrate what goes wrong. Introduce the simplest reasonable correction; show its result and remaining limitation. Introduce another mechanism only when that limitation or changed requirement creates a reason. Do not frame modern technology as always safer or force artificial historical stages. Use the same fictional actors and operation for the contrast. For M2M, two callers send the same unprotected GET; a per-service key makes the receiver distinguish them; key distribution and copied keys motivate limited tokens and proof of possession; platform identity changes how credentials are sourced.

### Technical deep dive

Use templates/unit/technology-deep-dive.md. An essential Level 2 technology page explains purpose, prerequisites, actors and trust boundaries, exact sequence and data, validation and permission decisions, failure, lifecycle and a comparison with an alternative. Include a small conceptual example, diagram when useful, and a transfer check; add AWS mapping when relevant. Level 3 adds runnable implementation with evidence, Level 4 production diagnosis, Level 5 architecture decisions. Do not describe a conceptual HTTP example as an executed lab or claim production depth. A glossary/table row is recognition, not a deep dive. Avoid overlong required paths; place independent technology chapters behind navigable links, keeping parent-level outcomes self-contained.

### Coverage gate

The reviewer must trace each essential objective to the actual section, explain the mechanism and a concrete example result, and identify a meaningful failure or limit. Record a named coverage decision in structure/consistency evidence, not a count of mentions. Check that deferred depth is honestly labeled. A promised essential topic without teaching or a false deep-dive label requires revision. For comparisons use the same operation, comparable requirements and explicit assumptions. See DID-32–35.

The single-topic Level 1 pilot plans its own essential objectives and recognition items; it must not generate extra topics or higher levels automatically. Its existing planning and final-review calls carry the scope plan and evidence. No extra model call, new runtime or relaxed publication policy is required.
