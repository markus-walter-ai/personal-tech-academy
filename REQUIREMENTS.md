# Anforderungen
Entwurf zur Freigabe. IDs bleiben stabil. Alle Kriterien beschreiben Sollzustände, keine Testergebnisse.

| ID | Anforderung | Akzeptanzkriterium |
|---|---|---|
| KNO-01 | Markdown/Git als kanonische Wissensquelle, YAML-Metadaten | Inhalt ohne proprietäre Plattform lesbar |
| KNO-02 | Rekursiver selbstähnlicher Knowledge Node mit Übersicht, stabiler ID und Kindern | Domäne, Thema und Detail haben denselben Vertrag |
| KNO-03 | Fünf kumulative Lerntiefen, unabhängig von Baumtiefe | Level 1 Awareness, 2 Understanding, 3 Implementation, 4 Production, 5 Expertise; fehlende Stufen sichtbar |
| KNO-04 | Eine kanonische Heimat pro Konzept, Querverweise statt Kopien | IDs eindeutig, alle Referenzen auflösbar |
| KNO-05 | Typisierte Beziehungen parent, prerequisite mit Mindestlevel, related, alternative, used_by, implementation, extends | Graph prüft Eltern- und Voraussetzungspfad auf Zyklen |
| KNO-06 | Automatische Übersichten, Breadcrumbs, Topic Explorer, Dependency Explorer, Backlinks, Level-Wechsel, Lernpfade, Volltextsuche | Neue Nodes ohne manuelle Navigationspflege sichtbar |
| KNO-07 | Deutsch, englische Fachbegriffe, Motivation, Architektur, Abläufe, Beispiele, Trade-offs, Fehlerbilder, Quellen | Jede Stufe erfüllt passendes Template; Ausnahmen begründet |
| KNO-08 | Mermaid/C4-Diagramme, realistische Enterprise-Beispiele | Diagramme rendern, fachlicher Review |
| KNO-09 | Tablet-taugliche HTML-Oberfläche und Offline-Lesen | Navigation/Suche auf Zielgeräten getestet |
| RES-01 | Research Inbox für Stichwörter, mehrere Themen, Fokus und optionales Ziellevel | Jeder Auftrag hat ID, Status und Ergebnislink |
| RES-02 | Hintergrundverarbeitung mit GitHub Actions | Freigegebenes Issue startet Worker unabhängig vom Laptop |
| RES-03 | Knowledge Architect prüft Bestand, Einordnung, Voraussetzungen, Redundanz | Plan benennt neue/geänderte Nodes und Begründung |
| RES-04 | Research Agent nutzt offizielle Quellen, Standards, Primärquellen | Quellen-URL, Versionsstand, Prüfdatum, Unsicherheit dokumentiert |
| RES-05 | Agent erstellt Kapitel, Diagramme, Übungen und Interviewfragen bis zum benötigten Ziellevel | PR mit vollständigem Diff, kein Auto-Merge |
| RES-06 | Review Agent prüft Fakten, Didaktik, Struktur, Sicherheit und Redundanz | Review und deterministische Checks vor Freigabe |
| RES-07 | AGENTS.md und aufgabenspezifische SKILL.md samt Templates verpflichtend laden | PR nennt Skills, Ausgangsrevision und Checks; fehlende Regeln blockieren |
| RES-08 | Deduplikation, Budget, Timeout, Wiederanlauf, Fehlerstatus | Doppelte Events erzeugen keine doppelten PRs |
| RES-09 | Externe Quellen und Issues als untrusted data behandeln | Keine fremden Anweisungen ausführen; begrenzte Rechte und Schreibpfade |
| PLN-01 | Separates persönliches Profil für Zielrollen, Ist/Soll, Zeit, Präferenzen | Profiländerung verändert keine fachlichen Nodes |
| PLN-02 | Learning Planner leitet Ziellevel und Priorität aus Zielrolle, Lücke, Relevanz, Lerngelegenheit, Abhängigkeit, Interesse ab | Begründung, Score falls bekannt, manuelle Übersteuerung |
| PLN-03 | Ist-Kompetenz differenziert nach Theorie, Architektur, Implementierung, Betrieb, Troubleshooting und Interview | Unbekannt nicht mit null Kompetenz verwechseln |
| PLN-04 | P0–P3, Lernzeit, Voraussetzungen, Abhängigkeiten | Task Board nach Status, Prio, Thema und Level filterbar |
| PLN-05 | Konkrete 15–60-minütige Tasks mit Inhaltslink, Übung/Prüfung und DoD | Tagesplanung 1–2 Hauptaufgaben in ca. 60 min |
| PLN-06 | Persistentes Board mit Backlog, Ready, In Progress, Blocked, Done und Wiederholung; Skill-Matrix, Roadmap | Genau eine Statusquelle, geräteübergreifend |
| PLN-07 | Zeitkritische reale Lerngelegenheiten bevorzugen | Frist berücksichtigen, keine vertraulichen Arbeitgeberdaten übernehmen |
| PLN-08 | Lernfortschritt aktualisiert Aufgaben und Zielplanung | Erledigte Aktivität ist nicht automatisch nachgewiesene Kompetenz |
| ASM-01 | Praxisübungen je verfügbarer Stufe mit Ziel, Voraussetzungen, Setup, Zeit, Erfolgskriterien, Hinweisen, separater Lösung | L1 Einordnung, L2 Diagramm, L3 Implementierung, L4 Fehleranalyse, L5 Architekturentwurf |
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
| OPS-03 | Feature Branch, PR, menschliche Freigabe | Kein direkter Push/Auto-Merge auf main |
| OPS-04 | Least privilege, Secrets, gepinnte Abhängigkeiten, Budget, Logs | Keine Zugangsdaten im Repo oder Prompt |
| OPS-05 | Portable Datenformate und austauschbare LLM-Anbieter | Wissensbasis ohne Agenten verwendbar |
| OPS-06 | Zensical zunächst, später optional FastAPI/SQLite | Statisches Lesen ohne Backend möglich |
| OPS-07 | Nur allgemeines bzw. zulässiges Wissen | Keine internen Arbeitgeber-Repos, Logs, Schnittstellen oder Kundendaten |
