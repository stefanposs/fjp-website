# GitHub Pages (main /docs)

Die freigegebene statische Informationswebsite wird ausschließlich aus `main/docs` veröffentlicht. Der Quellcode liegt getrennt im Repository-Root. Die Erstveröffentlichung wurde am 29.12.2026 ausdrücklich freigegeben. Kein Checkout, kein auf GitHub Pages gehostetes Buchungssystem, keine eingebettete Buchungsseite und kein Tracking. Eine Online-Terminvereinbarung ist ausschließlich als bewusst geöffneter externer HTTPS-Link zu Microsoft Bookings vorgesehen, sobald der tatsächliche öffentliche Link, die Konfiguration und der Datenschutz freigegeben sind; die Website selbst erfasst dabei keine Buchungsdaten. Die konkrete Zulässigkeit der kommerziellen Nutzung durch GitHub ist nicht separat bestätigt. Bei einem Hostingwechsel muss die Datenschutzerklärung angepasst werden.

## Freigabe und Build
1. Fachinhaber bestätigt Leistungen, Kontaktdaten, Impressum, Datenschutz, Bildrechte und Hosting. Die Eignung für diese Website nach den [GitHub Pages-Nutzungsgrenzen](https://docs.github.com/en/pages/getting-started-with-github-pages/github-pages-limits) ist zu klären. Kein Checkout oder SaaS.
2. Freigegebene Rechtstexte unter `content/legal/impressum.html` und `content/legal/datenschutz.html` bewusst in einem geprüften PR versionieren. Nur freigegebene Rechtstexte werden bewusst versioniert; keine internen oder privaten Entwürfe.
3. Alle fünf Freigabefelder in `content/site.json` und Bildrechte in `content/image-rights.json` erst nach menschlicher Freigabe setzen.
4. Lokal testen:
   ```sh
   python scripts/test_site.py
   node scripts/test_check.cjs
   python scripts/test_contact_contrast.py
   python scripts/test_vcard.py
   python scripts/test_bookings.py
   python scripts/build.py --production --output docs
   ```
   Ohne alle Freigaben verweigert der Generator den Production-Build. `docs/` muss anschließend nur die geprüften acht HTML-Seiten, lokale Assets, robots.txt, sitemap.xml und .nojekyll enthalten. Alte, nicht mehr generierte Dateien einzeln prüfen und entfernen. Inhalts- und Browserreview des tatsächlichen Builds durchführen.
5. Den fertigen `docs/`-Build zusammen mit den freigegebenen Quelldateien in einem PR prüfen und erst nach Freigabe nach `main` mergen.
6. Für Online-Termine zusätzlich: tatsächliche öffentliche Microsoft-Bookings-URL prüfen (keine Test- oder Platzhalter-URL), Rückruf und Teams beim realen Buchungsdienst testen, gültiges HTTPS für die Website und tatsächlich erreichbare Datenschutzinformationen prüfen. Die Bookings-spezifische Freigabe `bookings.legal_approved` und `bookings.public_link_verified` in `content/site.json` erst nach bestätigter fachlicher, organisatorischer und rechtlicher Prüfung sowie echter Linkprüfung setzen. Bis dahin bleibt `bookings.url` leer; ein Produktionsbuild mit Link aber fehlender Freigabe wird abgewiesen. Kein automatischer Merge.
7. Im Repository Settings → Pages → Build and deployment → Source: Deploy from a branch → Branch `main` → Folder `/docs` → Save. **Erst beim genehmigten Go-live** aktivieren. Danach Custom Domain und DNS nur nach gesonderter Prüfung konfigurieren, HTTPS erzwingen.
8. Live prüfen: Mobilansicht, Kontakt, Rechtstexte, canonical, robots und Sitemap. Search Console einrichten.

## Laufender Betrieb
Bei aktiviertem branch-basiertem Pages wird ein Merge, der `docs/` verändert, öffentlich veröffentlicht. Deshalb dürfen Agenten nur PRs erstellen; niemals automatisch `docs/` auf main aktualisieren oder mergen. Aktivierte Branch Protection und erforderliche Reviewer/Checks sind Voraussetzung für den Betrieb. Bei einem Rückfall Pages deaktivieren oder einen vorher freigegebenen Build wiederherstellen.

Quelle: [GitHub Pages publishing source](https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site).
