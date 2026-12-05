# Kyselykieli

Tällä projektilla voi hakea NHL-pelaajia joukkueen ja tilastojen perusteella. Kysely annetaan komentorivillä lainausmerkkien sisällä:

```bash
uv run python src/index.py 'team = NYR and goals >= 10 and goals < 20'
```

Ohjelma lataa pelaajat `PlayerReader`-luokan kautta ja tulostaa kyselyyn sopivat pelaajat. Ilman kyselyargumenttia käytetään ohjelman valmista oletuskyselyä:

```text
team = PHI and assists >= 10 and goals < 10 or team = EDM and points >= 50
```

Se hakee PHI-pelaajat, joilla on vähintään 10 syöttöä ja alle 10 maalia, sekä EDM-pelaajat, joilla on vähintään 50 pistettä. Käytössä oleva tilastodata haetaan verkosta, joten tulokset riippuvat lähdedatasta.

## Syntaksi

Kysely koostuu yhdestä tai useammasta ehdosta. Ehdot yhdistetään sanoilla `and` ja `or`.

| Ehto | Merkitys | Esimerkki |
| --- | --- | --- |
| `team = JOUKKUE` | Pelaajan joukkue on annettu arvo | `team = NYR` |
| `goals >= LUKU` | Maaleja on vähintään annettu määrä | `goals >= 10` |
| `goals < LUKU` | Maaleja on vähemmän kuin annettu määrä | `goals < 20` |
| `assists >= LUKU` tai `assists < LUKU` | Syöttöjen määrä täyttää vertailun | `assists >= 25` |
| `points >= LUKU` tai `points < LUKU` | Pisteiden määrä täyttää vertailun | `points >= 50` |

`points` on pelaajan maalien ja syöttöjen summa. Vertailu `>=` sisältää raja-arvon, kun taas `<` ei sisällä sitä.

Esimerkkejä:

```text
team = NYR
```

Hakee New York Rangersin pelaajat.

```text
goals >= 10 and goals < 20
```

Hakee pelaajat, joilla on 10–19 maalia.

```text
team = PHI or team = EDM and points >= 50
```

Hakee kaikki PHI-pelaajat sekä EDM-pelaajat, joilla on vähintään 50 pistettä. `and`-operaattori suoritetaan ennen `or`-operaattoria, joten kysely tulkitaan näin:

```text
team = PHI or (team = EDM and points >= 50)
```

Sulkeita ei kuitenkaan voi kirjoittaa kyselyyn. Tulkintaa havainnollistaa kaavio:

```mermaid
flowchart TD
    query["team = PHI or team = EDM and points >= 50"] --> disjunction["OR"]
    disjunction --> phi["team = PHI"]
    disjunction --> edm_branch["AND"]
    edm_branch --> edm["team = EDM"]
    edm_branch --> points["points >= 50"]
```

### Kirjoitusasu ja rajat

- Kenttien nimet (`team`, `goals`, `assists`, `points`) ja operaattorit `and` ja `or` eivät erottele isoja ja pieniä kirjaimia.
- Joukkuearvoa verrataan täsmälleen sellaisenaan. Esimerkiksi `team = nyr` ei vastaa arvoa `NYR`.
- Joukkuearvo ja kenttien nimet ovat tunnisteita: ne alkavat kirjaimella ja voivat sisältää kirjaimia, numeroita sekä alaviivoja.
- Tilastoarvot ovat nollaa tai sitä suurempia kokonaislukuja. Välilyöntejä voi käyttää ehtojen sisällä; niitä ei vaadita operaattorin ympärille.
- Tyhjä kysely tai virheellinen syntaksi aiheuttaa `ValueError`-virheen. Komentoriviohjelma näyttää virheen argumenttivirheenä.
- Tuettuja eivät ole esimerkiksi sulkeet, `not`, `xor`, `>`, `<=`, numeerinen `=`, negatiiviset tai desimaaliluvut eivätkä muut kentät kuin yllä mainitut.

## Toteutuksen rakenne

Komentorivikäyttö on toteutettu `index.py`:ssä. Se valitsee joko oletusmatcherien koosteen tai pyytää `query_parser.parse`-funktiota jäsentämään käyttäjän kyselyn. Parseri tokenisoi tekstin, tarkistaa ehdot ja rakentaa `QueryBuilder`-olioilla matcher-puun. `matchers.py`:n `And`, `Or`, `PlaysIn`, `HasAtLeast` ja `HasFewerThan` toteuttavat varsinaiset vertailut.

`PlayerReader` hakee lähdedatan ja muodostaa `Player`-oliot. `Statistics` säilyttää ladatut pelaajat ja `matches` suodattaa ne matcher-puun `test`-metodin avulla. `Player.points` laskee maalit ja syötöt yhteen.

```mermaid
flowchart LR
    cli["index.py: komentorivikysely"] --> parser["query_parser.parse"]
    parser --> tokenizer["Tokenisointi ja syntaksin tarkistus"]
    tokenizer --> builder["QueryBuilder"]
    builder --> tree["Matcher-puu"]
    reader["PlayerReader"] --> stats["Statistics: ladatut pelaajat"]
    tree --> filter["Statistics.matches"]
    stats --> filter
    filter --> result["Sopivat Player-oliot"]
    result --> output["Tulostus"]
```
