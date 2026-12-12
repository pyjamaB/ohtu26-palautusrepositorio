---
name: ui-testaus
description: 'Testaa sovelluksen web-käyttöliittymän selaimella. Käytä kun käyttöliittymää on muutettu tai kun pyydetään testaamaan käyttöliittymä.'
---
1. Käynnistä sovellus komennolla uv run python src/web_app.py.
2. Testaus tehdään selaimella Playwright MCP:n avulla.
3. Testaa kaikki pelimoodit. Testaa pelin päättyminen kahden voiton johtoon ja virheellinen syöte.
4. Raportoi tulokset antamalla lista testatuista tilanteista ja niiden lopputuloksista.