# Mittaus (29.12.2026)

Mihin `tarkista.py`:n signaalit, [M]-kaavat, `runko.py` ja `juoni.py` perustuvat. Aineisto ei ole mukana repossa, koska ihmisten tekstit ovat muiden kirjoittamia.

## Aineisto

- **Ihminen:** 489 + 46 suomenkielistä verkkotekstiä (150–700 sanaa) FineWeb-2:sta, haettu verkosta ennen kesäkuuta 2022 eli ennen ChatGPT:tä. Testiin 295 eri tekstiä.
- **Tekoäly:** samat 46 aihetta kuin ihmistekstipareissa: Claude (Opus 5.6 ja Sonnet 5.6) 46, GPT-6.3 46, Gemini 4 Hydrogen 40. Testiin 24 tekstiä uusista aiheista (Claude ja GPT).
- **Ulkoinen:** Juzek 2026, 99 819 uutisen jatkoa, GPT-4.1-mini vs. ihminen ([arXiv 2605.25358](https://arxiv.org/abs/2605.25358), [data](https://github.com/tjuzek/ai-34-languages)).

## Erot

| Piirre | Ihminen | Claude | GPT | Gemini |
|---|---|---|---|---|
| Virkepituuden vaihtelukerroin | 0,53 | 0,43 | 0,38 | 0,34 |
| Yli 25 sanan virkkeitä, % | 7,1 | 1,2 | 1,3 | 1,8 |
| A, B ja C -sarjoja /1000 sanaa | 7,2 | 14,8 | 6,4 | 13,9 |
| ”ei …, vaan” teksteistä, % | 10–17 | 9 | 2 | 40 |
| Kaksoispisteselitys teksteistä, % | 13–25 | 65 | 0 | 58 |
| tämä-sana /1000 sanaa | 6,1 | 2,5 | 2,3 | 2,7 |
| -kin/-kaan /1000 sanaa | 8,9 | 6,5 | 7,1 | 4,8 |
| Adjektiiveja /1000 sanaa | 140 | 148 | 149 | 187 |

Passiivi ja -minen eivät erottele. Kielivirheitä malleilla ei juuri ole.

## Signaalien osuvuus testiteksteissä

| Signaaleja vähintään | Ihminen (295) | Claude (12) | GPT (12) |
|---|---|---|---|
| 4 | 12 % | 75 % | 67 % |
| 5 | 2 % | 75 % | 42 % |

## Sisällön tiheys (29.12.2026)

24 tekoälytekstiä (`benchmark/before`) ja 600 ihmisen tekstiä ajalta ennen vuotta 2023, 120–450 sanaa. Luvut ovat mediaaneja. Aiheet eivät ole samat, joten osa erosta voi johtua niistä.

| Piirre | Tekoäly | Ihminen, sekalajit | Ihminen, asiateksti |
|---|---|---|---|
| Nimiä ja lukuja / 100 sanaa | 0,5 | 4,9 | 8,6 |
| Virkkeitä ilman nimeä tai lukua, % | 96 | 70 | 53 |
| Virkkeitä, joissa niitä on vähintään 3, % | 0 | 6 | 12 |
| Pisin virke, sanaa | 17,5 | 23 | 23 |
| Sanaston vaihtelu (MTLD) | 215 | 146 | 129 |
| Peräkkäisten virkkeiden yhteiset käsitteet, % | 4 | 7 | 10 |

`runko.py` arpoo rungon 425 ihmistekstistä (`rungot.json`, aineiston opetusosa). Mukana ovat tekstit, joissa on vähintään kaksi kappaletta, 4–16 nimeä tai lukua ja enintään 4 lukua 100 sanaa kohti ja joiden virkkeistä vähintään 43 % liittyy edelliseen. Lisäksi pisin virke on 22–45 sanaa, virkepituuden vaihtelukerroin vähintään 0,45 ja kappaleessa keskimäärin vähintään kaksi virkettä. Rungoissa on vain lukuja.

### Juoni

6 970 ihmistekstiä (opetusosa, 120–1200 sanaa, `koosta.py juoni`). Prosenttipisteet 5 / 25 / 50 / 75 / 95:

| Mittari | 120–200 sanaa | 201–400 sanaa | 401–1200 sanaa |
|---|---|---|---|
| Lukuja / 100 sanaa | 0 / 0 / 1,1 / 2,5 / 6,1 | 0 / 0,3 / 1,0 / 2,4 / 6,1 | 0 / 0,3 / 0,9 / 2,0 / 5,3 |
| Pääasia mainitaan, % virkkeistä | 27 / 43 / 56 / 70 / 90 | 26 / 39 / 50 / 63 / 81 | 24 / 36 / 46 / 57 / 73 |
| Liittyy edelliseen, % virkkeistä | 12 / 27 / 42 / 58 / 83 | 17 / 32 / 43 / 56 / 75 | 22 / 36 / 46 / 56 / 73 |

Pääasia on jokin kolmesta yleisimmästä käsitteestä, joka esiintyy vähintään kahdessa virkkeessä. Virke liittyy edelliseen, jos niillä on yhteinen sisältösana tai virke alkaa siirtymä- tai viittaussanalla. Mittari ei ymmärrä merkitystä eikä näe synonyymejä. `juoni.py` huomauttaa, kun arvo on alle 40 tai 30 % tai lukuja on yli 6, ja myös, kun pääasia on yli 90 prosentissa virkkeistä. Noin neljännes ihmisteksteistäkin saa huomautuksen, joten se on vihje.

Prosessin tulokset: `benchmark/RESULTS.md`. Sokkotestissä (10 paria, 4 mallituomaria, 29.12.2026) uudelleenkirjoitus arvioitiin todennäköisemmin ihmisen kirjoittamaksi 71/80 arviossa. Ihmislukijoilla prosessia ei ole testattu.

## Rajoitukset

Pyynnöt olivat lyhyitä. Verkkotekstin poiminta hävittää kappalejaot, joten kappalepituuksia ei verrattu. Merkkisanalista valittiin samasta aineistosta, josta rajat laskettiin, mutta osuvuus on mitattu eri teksteillä. Testimäärät ovat pieniä.
