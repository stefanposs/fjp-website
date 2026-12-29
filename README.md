# FJP Website

Quellcode der Website für Gebäudeenergieberatung Franz-Josef Poß. Statischer, responsiver Aufbau mit lokalem Bildmaterial und einem kleinen clientseitigen Sanierungscheck. **Entwicklungsstand, keine Live-Website.**

## Lokal bauen und prüfen
Python 3.10+ und Node.js:
```sh
python scripts/build.py
python scripts/test_site.py
node scripts/test_check.cjs
python scripts/test_contact_contrast.py
```
Die Vorschau öffnet man lokal in `preview.html` oder `dist/index.html`. Der Entwurfsbuild enthält noindex und gesperrtes robots.txt. Optionaler Browsercheck: Playwright und Chromium installieren und `node scripts/test_contact.cjs` ausführen.

## Struktur
- `content/site.json`: Seiteninhalte und Freigabestatus.
- `assets/`: Design, Skripte, freigegebene bzw. als Entwurf gekennzeichnete visuelle Assets.
- `scripts/`: Generator und Tests.
- `AGENTS.md`: Redaktions- und Qualitätsregeln.

## Veröffentlichung
GitHub Pages wird nach Freigabe aus `main` und `/docs` bereitgestellt. Der Ordner ist bis dahin leer; Einstellungen und Domain sind noch nicht aktiviert. Details: [PAGES.md](PAGES.md). Die finale Freigabe der Inhalte, Rechtstexte, Bildrechte, Kontaktdaten, Hosting und rechtlichen Anforderungen ist Voraussetzung für den Production-Build. Ein öffentlicher Quellcode ist keine Live-Freigabe. Keine automatisch erzeugten Kundenbewertungen, keine Tracking-Pixel oder externen Formularserver. Bildlizenzen und Quellen stehen im Bildnachweis; das Porträt und Logo sind nicht zur freien Verwendung durch Dritte freigegeben.
