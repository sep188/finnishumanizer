# Tutkimuspohja ja aineisto (7.0.0)

Lue vain, kun käyttäjä kysyy perusteita tai rajoja muutetaan. Merkinnät: **vahvistettu** = julkaistu tutkimus tai virallinen ohje, **mitattu** = laskettu tämän projektin aineistosta, **oletus** = arvio, jota ei ole testattu.

## Mikä perustuu mihinkin

| Osa | Peruste | Taso |
|---|---|---|
| Kirjoitetun suomen virke on noin 12–13 sanaa | Ikola: 12,5 sanaa/virke, 6,9 sanaa/lause ([Sananjalka](https://journal.fi/sananjalka/article/view/86478/45263)); oma aineisto: lajien mediaanit 11–14 | vahvistettu ja mitattu |
| Virkkeelle ei ole ehdotonta enimmäispituutta | Kielitoimiston ohjepankki | vahvistettu |
| Sanaston monimuotoisuus mitataan pituudesta riippumattomasti (MATTR, MTLD) | Covington ja McFall 2010, McCarthy ja Jarvis 2010 | vahvistettu, menetelmät kehitetty englannilla |
| Suomessa mittaus tehdään perusmuodoista | Taivutus kasvattaa sanamuotojen määrää; suomen aineistolla [IJLCR 2021](https://benjamins.com/catalog/ijlcr.20004.jar) | vahvistettu |
| Tekstilajit eroavat toisistaan, joten yleisprofiili on väljä | [FinCORE](https://www.cambridge.org/core/journals/nordic-journal-of-linguistics/article/analyzing-the-unrestricted-web-the-finnish-corpus-of-online-registers/BDCA0FE03ABD9087CC5652533880C8C0); oma aineisto | vahvistettu ja mitattu |
| Yleisprofiilin vaihteluvälit | Alla oleva aineisto, jokaisella lajilla sama paino | mitattu |
| Virkerungot ja juonen rajat | Oma aineisto, [mittaus.md](mittaus.md) | mitattu; hyötyä lukijalle ei ole testattu |
| Yksi juoni, tarkat faktat ja virkesuunnitelma | Tekoäly- ja ihmistekstien erot, [mittaus.md](mittaus.md) | oletus: ihmislukijoilla ei ole testattu; mallituomarien sokkotesti ihmisen kaltaisuudesta, `benchmark/RESULTS.md` |
| Oman profiilin paino n / (n + k) | Kirjoittajan sisäinen ja kirjoittajien välinen vaihtelu blogeissa | mitattu; 300 sanan raja ja oletus k = 3 ovat oletuksia |
| Argumenttien, kappaleiden ja koheesion löydökset 52–63 | Sanavihjeet ja yhteiset perusmuodot | oletus: osumatiheys mitattu, hyöty ei |
| Raportin poikkeamavihjeet | Toimituksellinen tulkinta | oletus |
| Kirjoitusasu K1–K10 | Kielitoimiston ohjepankki | vahvistettu |

Englanninkielisten tutkimusten tuloksia tekoälytekstin tunnusmerkeistä ei ole siirretty suomeen sellaisinaan. Mitatut suomen erot ovat [mittaus.md](mittaus.md):ssä.

## Vertailuaineisto

Ehdokkaita oli 17 755, ja siivouksen läpäisi **9 371 tekstiä (4,2 miljoonaa sanaa)**. Kaikki on tallennettu tai julkaistu ennen 1.1.2023.

| Laji | Tekstejä | Opetusosassa | Lähteitä | Virke, mediaani [90 % teksteistä] |
|---|---|---|---|---|
| yliopistoessee (kandidaatintyöt) | 216 | 173 | 3 | 14,1 [10,9–19,1] |
| lukioessee (1 028 AMK-esseetä, 68 lukiolaisten tekstiä) | 1096 | 856 | 5 | 12,4 [9,4–16,1] |
| akateeminen | 930 | 753 | 13 | 13,7 [10,3–18,4] |
| raportti | 913 | 726 | 475 | 11,6 [8,7–15,6] |
| mielipide | 1264 | 1143 | 89 | 11,5 [7,4–16,2] |
| blogi | 689 | 551 | 523 | 12,1 [8,3–18,2] |
| henkilökohtainen | 1360 | 1127 | 1139 | 11,2 [7,4–16,8] |
| asiateksti | 1948 | 1547 | 1295 | 11,8 [8,7–16,2] |
| virallinen | 525 | 447 | 58 | 12,2 [8,4–18,5] |
| viesti (keskustelupalstat) | 430 | 205 | 24 | 11,4 [7,8–18,7] |

- **Lähteet.** Verkkotekstit ovat Hugging Face FW:n [FineWeb-2:sta](https://huggingface.co/datasets/HuggingFaceFW/fineweb-2) (fin_Latn, ODC-By 1.0). Päivä on Common Crawlin tallennuspäivä, joten teksti oli olemassa ennen vuotta 2023. Opinnäytteet ovat LUTin, Tampereen yliopiston (Trepo) ja Aalto-yliopiston avoimista julkaisuarkistoista. Treposta otettiin vain työt, joille on annettu louhintalupa. Aallon suljetut työt ohitettiin.
- **Pois jätetyt lähteet.** UTUPub ja Theseus kieltävät tekoälykäytön robots.txt:ssä, JYX esti haun ja Heldan avoimet työt ovat vuosilta 2025–2026. Näistä ei haettu tekstejä. Journal.fi:n artikkelit tulevat vain FineWebin kautta.
- **Siivous.** Pois jätettiin alle 120 sanan tekstit, vieraskieliset ja rikkinäiset, valikot ja toistuvat pohjat, mainokset, todennäköiset konekäännökset sekä kopiot ja lähes samanlaiset (MinHash). Konekäännösten ja mainosten tunnistin on opetettu [FinCORE-aineistolla](https://github.com/TurkuNLP/FinCORE_full); sen osuvuus testiosassa oli konekäännöksille 96 %.
- **Yleisprofiili.** Jokaisesta lajista on arvottu 173 opetusosan tekstiä, yhteensä 1 730, jotta yleisin laji ei määrää rajoja.
- **Testiosa.** Noin viidennes on erotettu verkkotunnuksen tai tekstin tiivisteen perusteella, eikä sitä käytetä profiileihin.
- **Tekstit eivät ole repossa.** Tallessa ovat jakaumat (`profiilit.json`), alkuperätilasto (`aineisto/lahteet.json`) ja skriptit (`aineisto/`).

### Rajoitukset

- **Tekijää ei ole vahvistettu.** Päiväys osoittaa vain, että teksti oli olemassa ennen vuotta 2023. Käännöksiä, tiedotteita ja aiempien kielimallien tekstejä voi olla joukossa.
- **Lukioesseitä on vain kourallinen.** Laji ”lukioessee” on pääosin ammattikorkeakouluopiskelijoiden esseitä (Proakatemia). Ylioppilasesseiden arviointikäytäntöä se ei kuvaa.
- **Yliopistoesseet ovat kandidaatintöiden johdantoja ja käsittelylukuja**, eivät kurssiesseitä. Niitä on 216, kun tavoite oli 500.
- Viestit ovat keskustelupalstoilta, eivät yksityisviestejä.
- Verkkopoiminta voi kadottaa kappalejakoja, joten kappalemittarit ovat epävarmempia kuin virkemittarit.

## Voikko-analyysin tarkkuus

UD Finnish-TDT:n testiosa (tarkkuus/saanti): substantiivi 0,95/0,89, verbi 0,90/0,95, adjektiivi 0,82/0,79, pronomini 0,96/0,85, passiivi 0,97/0,97, partisiippi 0,81/0,89, 1. persoona 0,90/0,87, genetiivi 0,98/0,87, partitiivi 0,95/0,86, translatiivi 0,89/0,65. Perusmuoto oli oikein 85 %:ssa sanoista ja virkeraja löytyi 0,995/0,88. Virheet koskevat samalla tavalla profiileja ja tutkittavaa tekstiä.

## Kuinka usein raportti huomauttaa turhaan

1 081 testiosan ihmistekstiä, kutakin verrattu yleisprofiiliin (`aineisto/kalibroi.py`):

| Sanoja | Tekstejä | Poikkeamia, mediaani | Yli 6 poikkeamaa |
|---|---|---|---|
| 100–200 | 267 | 2 | 2 % |
| 200–400 | 387 | 1 | 1 % |
| 400–800 | 248 | 1 | 0 % |
| yli 800 | 179 | 1 | 0 % |

Rakenne- ja argumenttilöydöksiä tulee ihmisen tekstistä yhteensä muutama tuhatta sanaa kohti. Useimmin osuvat ”ei yhteyttä aiempaan” (0,7) ja perustelematon yleistys (0,4).

### Tekoälytekstit samoilla mittareilla

154 tekoälytekstiä (Claude, GPT, Gemini) ja samat ihmistekstit. AUC on todennäköisyys, että tekoälytekstin arvo on suurempi; 0,5 tarkoittaa, ettei eroa ole. **Lajit ja pituudet eivät vastaa toisiaan, joten luvut ovat vain suuntaa antavia.**

| Mittari | AUC | Tekoäly | Ihminen |
|---|---|---|---|
| Sanaston monimuotoisuus (MATTR50, perusmuodot) | 0,89 | 0,90 | 0,84 |
| Peräkkäisten virkkeiden yhteiset käsitteet | 0,20 | 3,8 % | 8,2 % |
| Nimiä ja lukuja / 100 sanaa | 0,22 | 0,9 | 5,0 |
| Virkepituuden vaihtelukerroin | 0,26 | 0,39 | 0,46 |
| Pitkiä virkkeitä (vähintään 21 sanaa) | 0,24 | 0 % | 7,7 % |

Mallien suomi vaihtaa sanoja tiheämmin, toistaa käsitteitä harvemmin, on tasaisempaa ja sisältää vähemmän nimiä ja lukuja. Vanhoja sanastokaavoja (A ja B) oli ihmisten teksteissä enemmän kuin tekoälyteksteissä, joten ne ovat kielenhuoltoa eivätkä tekoälyn tunnistamista.
