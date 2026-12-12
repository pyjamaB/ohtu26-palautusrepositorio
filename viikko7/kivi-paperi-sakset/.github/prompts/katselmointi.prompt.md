---
description: 'Katselmoi kivi-paperi-sakset koodi projektin periaatteiden mukaan'
agent: 'agent'
---
Katselmoi projektin kivi-paperi-sakset koodi ja raportoi löydökset listana:

- toisteisuus ja turhat riippuvuudet
- testien kattavuus ja laatu
- tietoturva, esim. onko sovellus käynnistetty debug=True-asetuksella, onko koodissa kovakoodattuja salaisuuksia ja validoidaanko käyttäjän syöte
- katselmointi kohdistuu koko projektiin, eikä sitä saa rajata git diffiin eli viimeisimpiin muutoksiin
- muodosta ensin luettelo projektin kaikista lähdekoodi- ja testitiedostoista ja käy jokainen läpi
- tee katselmoinnin itse, älä delegoi sitä aliagentille
- älä muuta tiedostoja katselmoinnin aikana
- jokainen näkökulma käsitellään omassa osiossaan, ja jos jostain näkökulmasta ei löydy huomautettavaa, se kerrotaan perusteluineen
- jokaisesta löydöksestä kerrotaan tiedosto ja rivit sekä korjausehdotus
- raportin lopussa luetellaan kaikki läpikäydyt tiedostot