# GitHub Pages: kontrollierter Livegang

Status: Quellcode und Prüf-Workflow vorhanden. Kein Livegang, keine automatische Veröffentlichung bei Push oder Merge.

## Voraussetzung
- Der Fachinhaber bestätigt die Leistungen, Kontaktdaten, Bildrechte und Rechtstexte.
- Der konkrete Hostingbetrieb ist datenschutzrechtlich und nach den [GitHub Pages-Nutzungsgrenzen](https://docs.github.com/en/pages/getting-started-with-github-pages/github-pages-limits) geeignet. Die Website ist eine Informationsseite mit Kontaktmöglichkeiten, kein Checkout oder SaaS; Eignung nicht als bereits bestätigt behandeln.
- Freigegebene Rechtstexte unter `content/legal/impressum.html` und `content/legal/datenschutz.html` in einem überprüften PR bewusst versionieren. Derzeit sind sie absichtlich nicht enthalten. Nur freigegebene Inhalte und Daten versionieren.
- Alle fünf Freigabefelder in `content/site.json` und alle Bildrechte in `content/image-rights.json` nach tatsächlicher Prüfung bestätigen. Keine Freigabe durch Agenten ohne Owner.
- Action-Versionen vor produktiver Nutzung auf geprüfte, vertrauenswürdige Commits pinnen.

## Einmalige Einrichtung nach Freigabe
1. Repository Settings → Pages → Build and deployment → Source: GitHub Actions. Keine Branch-basierte Veröffentlichung.
2. Settings → Environments → `github-pages`: auf `main` begrenzen; manuellen Reviewer/Schutz aktivieren, soweit verfügbar.
3. Settings → Secrets and variables → Actions → Variables: Repository-Variable `PAGES_RELEASE_APPROVED` ausschließlich nach Freigabe auf `true` setzen.
4. Custom Domain und DNS nach Freigabe konfigurieren, HTTPS erzwingen; die Website nutzt `https://franz-josefposs.de` als Canonical. Bestehende Domain-/Mail-DNS-Einträge nicht unkontrolliert ändern.
5. Actions → Website nach Freigabe veröffentlichen → Run workflow, Branch `main`, Checkbox `release` aktivieren. Der Build prüft Tests und die Freigabedateien, erst dann wird ausschließlich `dist/` hochgeladen und deployt.
6. HTTPS, Mobilansicht, Kontaktdaten, robots.txt, Sitemap und öffentliche Rechtstexte direkt am veröffentlichten Ziel prüfen, Search Console einrichten.

## Stopp / Rückfall
Variable `PAGES_RELEASE_APPROVED` entfernen oder auf `false` setzen. Kein weiterer Deploy möglich. Ein bereits veröffentlichter Stand wird dadurch nicht automatisch offline genommen; hierfür Pages in den Repository-Einstellungen deaktivieren bzw. einen vorher freigegebenen Stand wieder deployen.

Offizielle Referenz: [Custom Workflows mit GitHub Pages](https://docs.github.com/en/pages/getting-started-with-github-pages/using-custom-workflows-with-github-pages).
