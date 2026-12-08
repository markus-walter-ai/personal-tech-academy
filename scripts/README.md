# Knowledge Engine

Der Build bleibt vollständig in GitHub Actions. Das Skript benötigt keine KI-API und keine Datenbank.

## Datenfluss

docs/ (kanonisch) → Scanner/JSON Schema → NetworkX MultiDiGraph → Hierarchie-DAG + Learning-DAG → temporäre Seiten und Navigation → Zensical → site/.

- Stabile IDs, genau ein parent oder null für eine Top-Level-Domäne; docs/index.md ist die synthetische Wurzel. Die physische Ordnerstruktur darf von der fachlichen Hierarchie abweichen.
- Verwandte Beziehungen und gegenseitige Querverweise dürfen zyklisch sein; Eltern und Lernvoraussetzungen nicht.
- prerequisite: topic_id und min_level; optional for_level (Default 1). Eine Voraussetzung gilt ab diesem Level und transitiv über alle höheren Levels. Alle fünf Levels werden graphisch modelliert, auch wenn Inhalte erst geplant sind.
- Unbekannte IDs sind Fehler, vorhandene Topics mit fehlendem Mindestlevel werden als fehlende Inhalte angezeigt.
- Pro verfügbarem Level: index.md, exercises.yml, interview-questions.yml, assessment.yml und Lösungen; IDs und Follow-ups werden validiert. Verfügbare Levels sind kumulativ; fachliche Freigabe ist davon getrennt.
- Themenübersicht, Breadcrumbs, Kinder, Level-Navigation, Voraussetzungen und Backlinks werden nur in die Build-Kopie geschrieben.
- Dependency Explorer zeigt eine mögliche topologische Lernreihenfolge, noch keine individuelle Priorisierung.
- JSON-Export unter _academy/graph.json für spätere interaktive Visualisierung. Kein persönliches Profil oder Lernfortschritt wird eingelesen.
- Explizite Zensical-Navigation wird nach parent und Levels generiert. Lösungen bleiben aus der Sidebar heraus, sind aber öffentlich abrufbar.
- Keine automatische Erfindung fehlender Themen oder Beziehungen. Semantische Duplikate müssen weiterhin fachlich geprüft werden.

## Befehle (CI oder optional lokale Entwicklung)

    python -m pip install -r requirements.txt
    python -m unittest discover -s tests -v
    python scripts/knowledge_engine.py --validate-only
    python scripts/knowledge_engine.py
    zensical build --clean --config-file zensical.generated.toml

Generiert werden build/knowledge-docs/ und zensical.generated.toml. Beide sind ignorierte Build-Ausgaben; niemals von Hand bearbeiten oder committen. docs/_academy ist reserviert. docs/ und die Basis-Konfiguration bleiben unverändert.

## Grenzen

Schema- und Graphprüfungen decken strukturelle Fehler ab, nicht alle Markdown-Links, Fakten, Mermaid-Rendering, semantische Duplikate oder die Qualität von Übungen. Kein Browser- oder Offline-Test. Lernaufgaben und persönliche Assessments folgen in späteren Meilensteinen.
