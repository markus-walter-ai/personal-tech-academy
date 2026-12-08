# Hosting: GitHub Pages

Kein lokales Python, kein Server und kein zusätzlicher Hosting-Anbieter notwendig. GitHub Actions installiert die Build-Abhängigkeiten, validiert docs/ und generiert eine temporäre Kopie unter build/knowledge-docs/ mit Navigation. Zensical baut diese Kopie zu site/. GitHub Pages liefert die statischen Dateien aus.

## Einmalige Einrichtung
1. PR prüfen und mergen. Der Build läuft bereits bei Pull Requests, ohne Deployment.
2. Repository Settings → Pages → Build and deployment → Source: GitHub Actions wählen.
3. Prüfen, dass alle Inhalte unter docs/ öffentlich sein dürfen. Auch Repository, Historie, Issues und Build-Artefakte sind bei einem öffentlichen Repository öffentlich zugänglich.
4. Erst nach Freigabe: Settings → Secrets and variables → Actions → Variables → New repository variable: PUBLISH_DOCS mit Wert true. Diese Variable ist bewusst kein Secret.
5. Actions → Build and publish documentation → Run workflow → main. Alternativ löst der nächste Push auf main die Pipeline aus.
6. Build und Deployment prüfen; die tatsächliche URL steht im Deployment-Job. Erwartet: https://markus-walter-ai.github.io/personal-tech-academy/

## Betrieb
- PR: Build und Preview-Artefakt, niemals Deployment.
- main: Build und bei PUBLISH_DOCS=true Deployment.
- Nur site/ wird hochgeladen, niemals der gesamte Checkout.
- Veröffentlichungen nur allgemeiner, geprüfter technischer Inhalte. Keine persönlichen Profile, Lernhistorien, Zugangsdaten oder Arbeitgeberinhalte im öffentlichen Repository (auch nicht außerhalb docs/).
- GitHub Pages ist öffentlich. Das bereits historisch vorhandene Profil muss separat auf seine öffentliche Eignung geprüft werden; Verschieben allein entfernt es nicht aus der Git-Historie.
- Zum Pausieren weiterer Veröffentlichungen Variable löschen oder auf false setzen. Bereits veröffentlichte Seiten bleiben bis zum Unpublish in Pages Settings verfügbar.
- Deployment-Environment github-pages möglichst auf main beschränken.
- Zensical-Version ist direkt gepinnt; transitive Abhängigkeiten und Action-SHAs sind noch nicht vollständig gelockt.
- Knowledge Engine, Unit Tests und semantische Navigation laufen vor dem HTML-Build. Strikte allgemeine Linkprüfung, fachlicher Review und Browser-Tests sind spätere Schritte. Siehe scripts/README.md.

## Fehleranalyse
Actions-Tab öffnen, Lauf auswählen und Build/Deploy-Logs prüfen. Bei Pages-Fehlern Source, Variable, Branch und Environment prüfen. Keine API-Schlüssel erforderlich.

## Referenzen
- https://zensical.org/docs/create-your-site/
- https://zensical.org/docs/publish-your-site/
- https://zensical.org/docs/authoring/diagrams/
- https://pypi.org/project/zensical/0.1.5/
- https://docs.github.com/en/pages/getting-started-with-github-pages/using-custom-workflows-with-github-pages
