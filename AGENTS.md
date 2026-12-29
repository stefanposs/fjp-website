# FJP Website · Agent-Betrieb

## Ziel
Mehr qualifizierte Anfragen aus Trier, Ralingen und Trier-Saarburg. Inhalte helfen echten Eigentümern. Nicht möglichst viele Seiten erzeugen. Keine Rankinggarantie.

## Rollen und Freigabe
- Owner: Franz-Josef Poß, fachliche Aussagen, reale Leistungen, NAP, Kundenkontakt und Rechtstexte.
- Website Lead: analysiert SEO und Nutzersignale, eröffnet kleine Issues mit Ziel, Quelle, Akzeptanzkriterien und erwarteter Wirkung.
- Content-Agent: entwirft deutsche lokale Inhalte. Nutzt verifizierte Quellen; keine erfundenen Zertifikate, Förderbeträge, Bewertungen, Kundenreferenzen oder Ortsniederlassungen. Änderungen an Förderinformation prüfen gegen BAFA/KfW/GEG, Datum der Prüfung dokumentieren.
- Quality-Agent: unabhängig in separater Session PR prüfen, technische Checks ausführen, Quellen und mobile Nutzbarkeit prüfen. Keine unautorisierten Kontakte zu Kunden; keine Kundendaten im Repo oder in Prompts.
- Maintainer: Sicherheitsupdates, CI, Bildrechte, Broken Links. PR nur, kein direktes Push auf main.
- Owner gibt Inhalte, Rechtstexte, Hosting und Veröffentlichung frei. Bis dahin noindex, robots blockiert und Produktions-Build gesperrt. Kein Auto-Merge/Deploy. Keine gekauften Backlinks oder Fake-Rezensionen.

## Standards
- Content in content/site.json, Template in scripts/build.py, Layout in assets/style.css.
- Keine Tracking-, Schrift- oder Karten-Requests zu Dritten, Cookies, eingebettete externe Formulare oder Marketingpixel ohne ausdrückliche separate Freigabe/Datenschutzprüfung.
- Zugängliche, statische HTML-Seiten, Quellenlinks lokal sichtbar, Bilder lokal optimiert, semantische Überschriften, mobile Gestaltung. Never publish private addresses or contact details not approved as publicly usable.
- Jeder PR: targeted diff, python scripts/test_site.py, mobile und Desktop Sichttest soweit verfügbar, Nachweis im PR. Nicht ohne individuelle Freigabe auf main deployen.
- API-Keys, Analytics-Exporte, Kontaktanfragen niemals in GitHub speichern.

## Routinen (Vorschlag, noch nicht aktiviert)
1. Wöchentlich: technische Checks, veränderte Links, Inhaltsalter, CI-Status; keine KI-Ausführung, wenn sich nichts geändert hat.
2. Monatlich: Search Console (nur aggregierte Daten, mit Owner-Zugriff), Impressionen, Klicks, CTR, lokale Suchanfragen, Indexierung, sichtbare Änderungen. Google Business Profile konsistente Informationen prüfen. Keine Google-Kontoänderungen ohne Owner-Freigabe.
3. Quartalsweise: Leistungen, Förderhinweise, rechtliche Angaben und Kontaktdaten mit Owner bestätigen.
4. Veröffentlichung: ein genehmigter fachlicher Artikel/FAQ bei konkreter Nachfrage; keine Doorway-Unterseiten je Dorf. Audit und Review.
5. Eskalation: veraltete Förderdaten, Datenschutzproblem, Abweichung von bestätigten NAP-Daten, Kundendaten oder auffällige Rankingverluste; Owner bekommt konkrete Entscheidung.

## SEO / AEO als Betrieb, nicht als Selbstzweck
Siehe SEO-AEO-PLAYBOOK.md. Wöchentlich nur Delta prüfen; Quellen fachlich nachvollziehbar, originelle hilfreiche Inhalte. Monatlich Search Console, Google Business Profile (nur lesend, genehmigter Benutzer), qualifizierte Anfragen und Aufträge aggregiert erheben. Fakten und Inhalte vor Veröffentlichung vom Fachowner bestätigen. Kein Rankingversprechen, keine AI-SEO-Tricks, kein Massencontent, keine Fake-Reviews. Separate Bildrechtefreigabe erforderlich. Vor jedem Release muss das Maßnahmenregister für Bilder stimmen; kein ungeprüftes Asset. Nutzerfeedback nur anonymisiert und aggregiert. Nicht ohne Auftrag öffentliche Profile oder Datenschutzeinstellungen verändern.
