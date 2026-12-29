# Kaavat

Pohjana Hakun [finnish-humanizer](https://github.com/Hakku/finnish-humanizer) v1.3.0 (MIT). Muutokset: Kotus-rakenteet 12–18 lisätty, partikkelisääntö korjattu, astevaihtelukaava poistettu (ei esimerkkiä eikä lähdettä), esimerkit siivottu ajatusviivoista ja keksityistä lähteistä, uudet kaavat 34–42 englanninkielisestä humanizerista. Versio 2.0.0: kaavat mitattu omalla aineistolla ([mittaus.md](mittaus.md)), kaavat 3, 8, 27, 30 ja 33 kirjoitettu uusiksi ja 43–51 lisätty.

## Merkinnät

- **A = vahva.** Korjaa aina, kun kaava esiintyy.
- **B = heikko.** Yksittäinen osuma ei ole merkki tekoälystä. Korjaa, kun korjattu virke on selvästi parempi valitulla tasolla (SKILL.md, Kielen taso). Virallisessa tekstissä korjaa vain, kun samassa kappaleessa on vähintään kolme B-osumaa.
- **[M]** = mitattu suomesta: esiintyy malleilla selvästi useammin (tai harvemmin) kuin ihmisillä. Nämä ovat tärkeimmät: 27, 30, 33 ja 43–48.
- **[L]** = kaavalle on lähde (Kotus, ohjepankki, Kielikello, toimittajien havainnot). **[H]** = hypoteesi (Hakun tai mallin oma arvio, ei mitattu).

**Kielenhuoltokaavat ovat erikseen.** Kaavat 11–15, 18, 21, 26, 32 ja 39–42 ovat tiedostossa [kielenhuolto.md](kielenhuolto.md), koska ne eivät osuneet kertaakaan nykymallien 132 tekstiin. Kaava 23 on lähellä samaa: se osui kahteen prosenttiin GPT:n teksteistä, muihin ei kertaakaan.

Kotuksen linja: moni alla oleva rakenne on yleiskielessä sallittu, vain ”kankea ja paperinmakuinen”. Merkitse ne siis ”raskas, harkitse”, ei ”virhe”. Ks. SKILL.md, kohta Väärät positiiviset.

---

## Suomikohtaiset

### 1. Passiivin ylikäyttö · B [L]

Tekijätön passiivi silloin, kun tekijä on tiedossa ja olennainen. Kotus neuvoo nimeämään tekijän ohjeissa.

Ennen: Kesälomaa voidaan hakea lomakkeella.
Jälkeen: Voit hakea kesälomaa lomakkeella.

Ennen: Sovellus on suunniteltu tarjoamaan käyttäjille mahdollisuus hallita omia tietojaan tehokkaasti.
Jälkeen: Sovelluksella hallitset omat tietosi.

Älä korjaa, kun tekijällä ei ole väliä, se on tuntematon tai aihe on arka ([Kotus](https://kotus.fi/pida-ohjeet-selkeina-valta-passiivia/)).

### 2. Nominaalirakenteet ja suorittaa · B [L]

Verbi muuttuu substantiiviksi, ja tilalle tulee tukiverbi (suorittaa, tehdä, toteuttaa, tapahtua). Kielikello pitää ”suorittaa”-rakennetta kapulakielen tyyppiesimerkkinä ([3/2007](https://kielikello.fi/joskus-on-paikallaan-suorittaa/)).

Ennen: Järjestelmä suorittaa tietojen validoinnin ennen tallennuksen toteuttamista.
Jälkeen: Järjestelmä validoi tiedot ennen tallennusta.

Ennen: Tiimi tekee arvioinnin projektin etenemisestä.
Jälkeen: Tiimi arvioi, miten projekti etenee.

Älä korjaa: suorittaa tutkinto, kurssi, asepalvelus, tuomio. Ne ovat vakiintuneita.

### 3. Turha persoonapronomini · B [H]

Persoonapääte tai omistusliite kertoo jo tekijän: ”me uskomme, että meidän ratkaisumme” → ”uskomme, että ratkaisumme”. Koskee vain pronomineja minä, sinä, me ja te.

**Älä poista tämä- ja se-viittauksia.** Mittauksessa mallit käyttivät tämä-sanaa alle puolet ihmisten määrästä. Ks. 46.

Ennen: Me uskomme, että meidän ratkaisumme sopii teille.
Jälkeen: Uskomme, että ratkaisumme sopii teille.

### 4. Partikkelien puute keskustelevassa tekstissä · B [L]

Tekoäly kirjoittaa yhtenäistä kirjakieltä ilman partikkeleita (-han/-hän, -pa/-pä, -kin, kyllä, vaan, nyt). Blogissa, viestissä tai somessa ne kuuluvat luontevaan suomeen.

**Sääntö:** älä lisää partikkeleita mekaanisesti. Lisää korkeintaan yksi, kun teksti on keskustelevaa ja kirjoittajan oma ääni sallii sen. Ohjeissa, asiakasviestinnässä ja virallisessa tekstissä älä lisää lainkaan: ohjepankin mukaan ”klikkaathan linkkiä” kuulostaa monen mielestä holhoavalta ([Kohtelias kehotus](https://kielitoimistonohjepankki.fi/ohje/kohtelias-kehotus-tai-pyynto-liitepartikkelit-han-pa-ja-s-sammutathan-valot-nukkukaapas-nyt/)). Toistuva -kin häiritsee ([Liitteet -kin ja -kaan](https://kielitoimistonohjepankki.fi/ohje/liitteet-kin-ja-kaan-kaan-yollakin-ei-ollutkaan/)).

Ennen (blogi): Tämä on totta. Kyse on kuitenkin siitä, että tilanne on monimutkainen.
Jälkeen (blogi): Totta se on. Tilanne on silti monimutkainen.

Ennen (ohje): Muistathan tallentaa ennen sulkemista.
Jälkeen (ohje): Tallenna ennen kuin suljet ohjelman.

### 5. Käännösrakenteet · A [L]

Englannin sanajärjestys ja rakenteet suomeksi. Oikotien mukaan tekoäly ”kirjoittaa englannista käännettyä suomea” (Verkkouutiset 2.1.2024). Tunnistuu mm. etusijoitetusta ”se on X, joka”, pilkusta adverbiaalin jälkeen ja kalkeista.

Ennen: Tämän lisäksi, on tärkeää huomioida se tosiasia, että markkinat ovat muuttuneet.
Jälkeen: Markkinatkin ovat muuttuneet.

Ennen: Se on juuri tämä seikka, joka tekee asiasta mielenkiintoisen.
Jälkeen: Juuri tämä tekee asiasta kiinnostavan.

Kalkkeja [H]: tehdä järkeä (→ olla järkevää), loppupeleissä (→ lopulta), pitää mielessä (→ muistaa), olla avainasemassa (→ ratkaista), tiekartta [L, Kotus] (→ suunnitelma, aikataulu).

### 6. Genetiiviketjut ja määriteketjut · A [L]

Peräkkäiset genetiivit ja pitkät määriteketjut ([ohjepankki](https://kielitoimistonohjepankki.fi/vk/ohjeita-saadoskieleen/maariteketjut/)). Kolme genetiiviä peräkkäin on jo raskas.

Ennen: Tuotteen laadun parantamisen mahdollisuuksien arvioinnin tulokset osoittavat kehityspotentiaalia.
Jälkeen: Arvioimme, miten tuotteen laatua voisi parantaa. Parannettavaa löytyi.

### 7. Adjektiivikasaumat · B [H]

Ennen: Moderni, innovatiivinen, käyttäjäystävällinen ja monipuolinen alusta tarjoaa kattavia ratkaisuja.
Jälkeen: Monipuolinen alusta, jota on helppo käyttää.

### 8. Raskas virke · B [L]

Korjaa virke, jonka rakenne on sekava, ei virkettä, joka on vain pitkä. **Pilkkominen tekee tekstistä mallimaisemman:** yli 25 sanan virkkeitä on ihmisillä noin 7 % ja malleilla 1–2 %. Ohjepankin 15 sanan nyrkkisääntö koskee säädöskieltä ([Pitkät virkkeet](https://kielitoimistonohjepankki.fi/vk/ohjeita-saadoskieleen/pitkat-virkkeet/)).

Sekava: Uusi järjestelmä, joka otettiin käyttöön viime kuussa, on parantanut asiakastyytyväisyyttä merkittävästi, sillä se tarjoaa nopeamman vasteajan ja intuitiivisemman käyttöliittymän, minkä ansiosta käyttäjät löytävät tarvitsemansa tiedot helpommin.
Selvä, yhä pitkä: Asiakkaat ovat olleet selvästi tyytyväisempiä sen jälkeen, kun uusi järjestelmä otettiin viime kuussa käyttöön, koska se vastaa nopeammin ja tiedot löytyvät siitä helpommin.

### 9. Joka/jotka-kasautuma · A [H]

Ennen: Tiimi, joka vastaa projektista, joka on saanut rahoituksen, jota haettiin viime vuonna, esitteli tulokset.
Jälkeen: Viime vuonna rahoitusta saanut projektitiimi esitteli tulokset.

### 10. Virkakielisyys väärässä tekstilajissa · B [L]

”Kyseinen”, ”edellä mainittu”, ”mikäli”, ”ko.” blogissa, markkinoinnissa tai viestissä. Ohjepankin mukaan ”kyseinen” voi selventää, mutta usein toisto on selvin ([Pronominimaisia ilmauksia](https://kielitoimistonohjepankki.fi/ohje/pronominit-pronominimaisia-ilmauksia-tietty-kyseinen-ao-em/)). Mikäli-sanasta ei löytynyt Kotuksen kantaa [H].

Ennen: Mikäli käyttäjä haluaa hyödyntää kyseistä toiminnallisuutta, tulee hänen ensisijaisesti suorittaa kirjautuminen.
Jälkeen: Kirjaudu ensin sisään, niin pääset käyttämään toimintoa.

Virallisessa tekstissä jätä.

### 16. Osalta, kohdalla, suhteessa, kannalta · B [L]

Lisäävät abstraktiutta ja pidentävät tekstiä ([Kielikello 3/1992](https://kielikello.fi/virkakielen-osalta/), ohjepankki).

Ennen: Hankkeen osalta aikataulu on viivästynyt.
Jälkeen: Hanke on myöhässä aikataulusta.

Ennen: Asiakkaan kohdalla tämä tarkoittaa lisäkuluja.
Jälkeen: Asiakkaalle tämä tarkoittaa lisäkuluja.

### 17. Kautta · B [L]

Usein korvattavissa sijamuodolla ([Kielikello 4/2002](https://kielikello.fi/jos-kautta-sanaa-ei-olisi/)).

Ennen: Tietoa jaetaan sähköpostin kautta.
Jälkeen: Tietoa jaetaan sähköpostilla.

---

## Yleiset kaavat suomeksi

### 19. Merkittävyyden liioittelu · B [H]

Merkittävä, keskeinen, ratkaiseva, olennainen, elintärkeä, kriittinen.

Ennen: Tekoäly tulee olemaan merkittävässä ja keskeisessä roolissa tulevaisuuden ratkaisevien haasteiden ratkaisemisessa.
Jälkeen: Tekoälystä tulee tärkeä työkalu moniin ongelmiin.

### 20. Mainoskieli · A/B [L]

Oikotie: ”suureellista ja pursuilevaa” (2.1.2024). A: uraauurtava, vertaansa vailla, vallankumouksellinen. B [H]: ainutlaatuinen, innovatiivinen, saumaton, kokonaisvaltainen, kattava, monipuolinen.

Ennen: Uraauurtava ja ainutlaatuinen alustamme tarjoaa vertaansa vailla olevan käyttökokemuksen.
Jälkeen: Alustaa on helppo käyttää.

### 22. Liiallinen varautuminen · B [H]

Ennen: Saattaisi olla mahdollista, että tämä lähestymistapa voisi potentiaalisesti tuottaa jonkinlaisia parannuksia.
Jälkeen: Tapa todennäköisesti parantaa tuloksia.

### 23. Täytefraasit · A [L]

”On syytä huomata”, ”On tärkeää ymmärtää” (SeAMK), ”Tässä yhteydessä on tärkeää”, ”Kuten aiemmin mainittiin”, ”On hyvä muistaa”.

Ennen: On syytä huomata, että tässä yhteydessä on tärkeää ymmärtää alustan arkkitehtuuri ennen käyttöönottoa.
Jälkeen: Tutustu alustan arkkitehtuuriin ennen käyttöönottoa.

### 24. Geneerinen lopetus · A [L]

”Tulevaisuus näyttää valoisalta” (Yrittäjät.fi), ”jatkaa kehittymistään”, ”avaa uusia mahdollisuuksia”, ”Tämä on tärkeä askel eteenpäin”.

Ennen: Tulevaisuus näyttää valoisalta, ja ala jatkaa kehittymistään avaten uusia mahdollisuuksia kaikille toimijoille.
Jälkeen: [Poista. Jos tekstissä on konkreettinen seuraava askel, lopeta siihen.]

### 25. Epämääräiset viittaukset · B [L]

”Asiantuntijoiden mukaan”, ”tutkimukset osoittavat”, ”alan johtavat toimijat”. (Suomen Wikipedia: epämääräiset attribuutiot.)

Ennen: Tutkimukset osoittavat, että tämä on alan paras käytäntö.
Jälkeen: [Nimeä lähde, jos se on tekstissä tai käyttäjällä. Muuten: ”Monet pitävät tätä alan parhaana käytäntönä.” tai poista väite.] **Älä keksi lähdettä.**

### 27. Kolmen sarja ja synonyymikierto · A tiheänä, muuten B [M]

”A, B ja C” on nykymallien yleisin tapa täyttää virke. Claude ja Gemini käyttävät sitä noin kaksi kertaa niin usein kuin ihmiset, ja sarjan kolmas jäsen on usein pelkkä rytmin täyte.

Kysy jokaisesta sarjasta: puuttuuko lukijalta jotain, jos yhden jäsenen poistaa? Jos ei, poista. Jos kaikki kolme ovat oikeita asioita (ainekset, paikat, nimet), sarja jää. Tällöin voit purkaa sen: ”A ja B, joskus myös C”.

Ennen: Suomen menestys on rakennettu osaamisen, sivistyksen ja tasa-arvoisen koulutuksen varaan.
Jälkeen: Suomen menestys perustuu osaamiseen ja tasa-arvoiseen koulutukseen.

Synonyymikierto: toista sama sana mieluummin kuin keksit sille kolme nimeä.

### 28. -malla/-mällä-ketjut ja hyödyntää · B [H]

Ennen: Hyödyntämällä uusia teknologioita ja tarkastelemalla olemassa olevia prosesseja voidaan saavuttaa merkittäviä parannuksia.
Jälkeen: Uudet tekniikat ja prosessien läpikäynti parantavat tuloksia.

”Hyödyntää” ja ”mahdollistaa” [H]: korvaa usein sanoilla käyttää, voi, auttaa.

### 29. Kopulan välttely · B [H]

”Toimii”, ”tarjoaa”, ”edustaa”, ”muodostaa” olla-verbin tilalla.

Ennen: Alusta toimii keskeisenä työkaluna datan hallinnassa ja tarjoaa monipuolisia mahdollisuuksia.
Jälkeen: Alusta on hyvä työkalu datan hallintaan.

### 30. ”Ei X, vaan Y” ja sen sukulaiset · A tiheänä, muuten B [M] [L]

Tekstissä torjutaan ajatus, jota kukaan ei esittänyt, jotta seuraava kuulostaisi oivallukselta. Muodot, joita nykymallit käyttävät:

- ei X, vaan Y: ”Koulutus ei ole menoerä, vaan investointi” (Geminillä 40 %:ssa teksteistä, ihmisillä 10–17 %)
- kaksi virkettä: ”Kiva ei ole sijoitus. Se on…”
- jälkihuomautus: ”Se ei poista köyhyyttä, eikä sen tarvitsekaan.”
- ”ei pelkästään X, vaan myös Y”

Sano vain Y. Jätä rakenne, jos lukija oikeasti luulee X:ää tai kun X on tekstissä mainittu.

Ennen: Leikkaukset eivät ole pelkkiä numeroita budjetissa, vaan ne näkyvät suoraan koulujen arjessa.
Jälkeen: Leikkaukset näkyvät suoraan koulujen arjessa.

Ennen: Alusta ei pelkästään tehosta työskentelyä, vaan myös parantaa tiimien välistä yhteistyötä.
Jälkeen: Alusta tehostaa työtä ja parantaa yhteistyötä.

### 31. X:stä Y:hyn · B [H]

Ennen: Alusta kattaa kaiken strategisesta suunnittelusta operatiiviseen toteutukseen.
Jälkeen: Alusta tukee sekä suunnittelua että toteutusta.

### 33. Tasainen rytmi · diagnoosi [M] [L]

Vahvin yksittäinen ero. Virkepituuden vaihtelukerroin on ihmisillä noin 0,50, Claudella 0,43, GPT:llä 0,38 ja Geminillä 0,34. Virkkeet ovat 8–18 sanan mittaisia kappaleesta toiseen, ja myös kappaleet ovat keskenään samankokoisia.

Tämä on ennen kaikkea **diagnoosi**. Väkisin pidennetty virke on huonompi kuin tasainen rytmi. Uudelleenkirjoituksessa rytmi tulee oikean ihmistekstin rungosta (`runko.py`): pitkään virkkeeseen kootaan toisiinsa liittyvät faktat ja yksinkertainen asia jää lyhyeksi. Valmiissa tekstissä yhdistä vain virkkeet, jotka kuuluvat yhteen.

Ennen: Kysely lähetetään lähtöpäivänä. Kokemus on silloin vielä tuoreessa muistissa.
Jälkeen: Kysely lähetetään lähtöpäivänä, kun kokemus on vielä tuoreessa muistissa.

### 34. Seuraavan asian ilmoittaminen · A [L]

”Pureudumme aiheeseen”, ”nostamme esiin näkökulmia” (Palosaari, Aamulehti), ”Sukelletaan aiheeseen”, ”Käydään seuraavaksi läpi”, ”Tässä on mitä sinun tulee tietää”.

Ennen: Sukelletaan siihen, miten välimuisti toimii. Tässä on mitä sinun tulee tietää.
Jälkeen: Välimuisti toimii kolmella tasolla: [tasot].

### 35. Otsikon toisto ensimmäisessä virkkeessä · B [H]

Ennen: ## Suorituskyky \n Nopeus on tärkeää. \n Hitaalta sivulta käyttäjä lähtee.
Jälkeen: ## Suorituskyky \n Hitaalta sivulta käyttäjä lähtee.

### 36. Väkinäiset iskulauseet ja dramaattiset fragmentit · B [H]

Ennen: Sitten tuli muutos. Ei paluuta. Ei kompromisseja. Vanhat säännöt olivat poissa.
Jälkeen: Muutoksen jälkeen vanhat käytännöt eivät enää toimineet.

### 37. Mietelausekaavat · B [H]

”X on Y:n kieli”, ”X ei ole työkalu vaan peili”.

Ennen: Luottamus on yhteistyön valuutta.
Jälkeen: Ilman luottamusta tiimi ei jaa tietoa.

### 38. Syvemmän totuuden teeskentely · B [H]

”Todellinen kysymys on”, ”pohjimmiltaan”, ”asian ytimessä”.

Ennen: Todellinen kysymys on, pystyykö tiimi sopeutumaan. Pohjimmiltaan kyse on valmiudesta.
Jälkeen: Kysymys on, pystyykö tiimi sopeutumaan.

---

## Mitatut kaavat (2.0.0)

Pohjana oma mittaus nykymalleilla ja Juzekin 2026 aineisto, ks. [mittaus.md](mittaus.md).

### 43. Pitkät virkkeet puuttuvat · diagnoosi [M]

Ihmisen tekstissä on melkein aina ainakin yksi virke, joka jatkuu pitempään kuin kirjoittaja ehkä aikoi. 60–85 %:ssa mallien teksteistä ei ole yhtään yli 25 sanan virkettä, ihmisillä vain noin 30 %:ssa. Seuraus on kielto, ei käsky: älä pilko pitkää virkettä, joka toimii. Älä myöskään rakenna pitkiä virkkeitä koska-, joten- ja joka-lauseista tilaston takia.

### 44. Kun- ja jos-alku · B [M]

”Kun rahoitusta karsitaan, ryhmäkoot kasvavat. Jos työntekijöiltä viedään…” Mallit asettavat ehdon ensin ja lopputuloksen perään, tasapainoisesti. Geminillä noin 9 % virkkeistä alkaa sanalla kun, jos tai vaikka, ihmisillä noin 3 %. Käännä osa: päälause ensin tai pelkkä toteamus.

Ennen: Kun vieras huomaa, että palautteella on vaikutusta, hän vastaa todennäköisemmin myös seuraavalla kerralla.
Jälkeen: Vieras vastaa toistekin, jos huomaa että palaute vaikutti johonkin.

### 45. Kaksoispisteselitys · B [M]

”Muista yksi asia: …”, ”Idea on yksinkertainen: …” Claudella ja Geminillä noin 60 %:ssa teksteistä, ihmisillä 13–25 %. Ennen luetteloa ja sitaattia kaksoispiste on paikallaan, muuten käytä pistettä, että-lausetta tai koska-sanaa.

Ennen: Sen idea on yksinkertainen: kuka tahansa voi osallistua lainaan.
Jälkeen: Kuka tahansa voi osallistua lainaan.

### 46. Arkiset sanat puuttuvat · diagnoosi [M]

Mallin tekstistä puuttuvat sanat, joilla ihminen sitoo ajatuksiaan. Mittauksissa selvästi aliedustettuja: tämä, koska, sanoa, mennä, tulla, laittaa, iso, takia, siis, toki, nyt, sitten, ihan, tosi, kyllä, ehkä, varmasti, eli.

Tämä ei ole lupa ripotella täytesanoja. Käytä listaa **valitessasi sanaa**, kun joudut muutenkin kirjoittamaan kohdan uudelleen. Vaihda vain, jos arkisempi sana sopii tekstilajiin:

| Mallin valinta | Arkisempi |
|---|---|
| todeta, korostaa, kertoa painokkaasti | sanoa |
| suuri, huomattava, merkittävä | iso |
| ansiosta, johdosta | takia |
| edellisen asian uusi nimi (”tämä kehityskulku”) | tämä, se |
| suunnata, siirtyä | mennä |

”Tämä”, ”koska”, ”iso” ja ”takia” käyvät asiatekstiinkin. ”Tosi”, ”ihan” ja ”siis” kuuluvat vain vapaaseen tekstiin, ja nekin vain kirjoittajan omaan ääneen.

### 47. Merkkisanat · B, tiheänä A [M]

Nykymallien suosikkeja, joita on ihmisiin verrattuna 2–8-kertaisesti:

- **Oma mittaus 2026 (Claude, GPT, Gemini):** pelkkä, arki (”arjen keskellä”), rauhassa, jokainen, riittää, yllättävän, huolellinen, vaivaton, luonteva, lämmin, tuttu, silti, erityisen, kannattaa.
- **Juzek 2026 (GPT-4.1-mini, uutiset):** korostaa, varmistaa, vahvistaa, tehostaa, panostaa, heijastaa, herättää, erityisesti, lisäksi, merkittävästi, joustava, innovatiivinen, monipuolinen, avainasema, yhteisöllisyys, sitoutuminen.

Yksittäinen sana on aina kelpo suomea. Kun niitä on kappaleessa kolme, vaihda. Poista ensin adjektiivi, jota ilman virke sanoo saman. Lista vanhenee mallien mukana.

### 48. Substantiivi- ja adjektiivivoittoisuus · B [M]

Gemini kirjoittaa noin 30 % enemmän adjektiiveja kuin ihmiset, ja GPT ja Gemini pinoavat genetiivejä. Tee substantiivista verbi ja poista adjektiivi, jota vailla virke ei menetä tietoa.

Ennen: Laadukasta koulutusta ei voida tuottaa ilman hyvinvoivaa henkilöstöä ja riittäviä resursseja.
Jälkeen: Koulutus kärsii, jos henkilöstö voi huonosti ja resurssit eivät riitä.

### 49. Siisti loppukaneetti · A [H, toistuu aineistossa]

Viimeinen kappale tiivistää opetuksen, neuvoo lukijaa tai palaa alun kuvaan: ”Joskus rohkein askel on päästää irti”, ”Aloita siis pienesti”, ”Tärkeintä ei olekaan X, vaan Y”, ”Mikä on sinun suosikkisi? Kerro kommenteissa!” Lopeta viimeiseen asiaan, joka tekstissä oikeasti sanotaan. Poista kaneetti, jos siinä ei ole väitettä. Jos siinä on, siirrä väite sinne, missä asiasta puhutaan. Mainoksen toimintakehote saa jäädä.

### 50. Keksitty näyttämö · ilmoita, älä korjaa itse [H, toistuu aineistossa]

GPT erityisesti kirjoittaa tarkkoja mutta tyhjästä keksittyjä kohtauksia: ”Lauantaina olet polvillasi pesemässä hiekkalaatikoita kahdeksan kissanpennun ympäröimänä.” Yksityiskohta näyttää ihmiseltä, joten sitä ei huomaa tekoälyksi. Jos teksti on kirjoittajan omissa nimissä ja kohtaus voi olla keksitty, säilytä se ja kysy käyttäjältä, onko se totta.

### 51. Tiivis kirjakielen rakenne, jonka puhuja purkaisi · B [L]

Mallit kirjoittavat virheetöntä mutta pakattua suomea: tekeminen on substantiivina, määritteet kasautuvat pääsanan eteen ja subjektina on asia eikä ihminen.

| Pakattu | Purettu |
|---|---|
| Odotin sateen loppumista. | Odotin, että sade loppuu. |
| Seinälle ripustetut vanhat kartat tekevät huoneesta kotoisan. | Huone on kotoisa: seinällä on vanhoja karttoja. |
| Parvekkeelta avautuu näkymä torille. | Parvekkeelta näkee torille. |
| Keskustelu vaati äänen korottamista. | Piti korottaa ääntä. |
| Suurin säästö syntyy ruokaostosten suunnittelusta. | Eniten säästät, kun suunnittelet ruokaostokset. |
| Ilmoitamme mahdollisista muutoksista aikatauluun. | Kerromme, jos aikataulu muuttuu. |
| Hinnat vaihtelevat 10 ja 15 euron välillä. | Ne maksavat 10–15 euroa. |
| Valitsin itse kalakeiton. | Otin kalakeiton. |

Keinot: että-, kun- tai jos-lause substantiivin tilalle, olla- tai omistusrakenne (”huoneessa on”) hienon verbin tilalle, nollapersoona (”näkee”, ”pitää”) tai ihminen subjektiksi. Uudelleenkirjoituksessa kirjoita näin alusta asti.

**Kun korjaat ihmisen omaa tekstiä, pura säästeliäästi.** Purku kannattaa, kun uusi virke on yhtä lyhyt tai lyhyempi. Jos siihen tulee uusi että-, joka- tai kun-lause ja se pitenee, jätä alkuperäinen.

---

## Täysimittainen esimerkki

Alkuperäinen teksti on `examples/before.md`: Nokian koko historia 117 sanassa, kymmenen virkettä ja melkein jokaisessa eri asia.

**Juoni:** Idestamin puuhiomo tarvitsi kosken, ja kosken voima toi paikalle kumitehtaan, joka lopulta osti hiomon.

**Faktat ja ketju** (lähteet: suomenkielisen Wikipedian artikkelit [Fredrik Idestam](https://fi.wikipedia.org/wiki/Fredrik_Idestam), [Leo Mechelin](https://fi.wikipedia.org/wiki/Leo_Mechelin), [Eduard Polón](https://fi.wikipedia.org/wiki/Eduard_Pol%C3%B3n) ja [Nokia](https://fi.wikipedia.org/wiki/Nokia_(yritys))):

- puuhiomo 1865 → rahoitus Mechelinin anopilta → sama anoppi, Nokian kartano → koski
- osakeyhtiö 1871 → paperikone 1880
- Gummitehdas naapuriin 1904 → voima hiomon voimalaitoksesta → Nokia-nimi kalosseihin
- hiomo vararikon partaalla → Gummitehdas ostaa 1918 → Kaapelitehdas 1922 → fuusio 1966–1967

**Tulos:**

> Fredrik Idestam perusti vuonna 1865 puuhiomon Tampereelle Tammerkosken rannalle, ja rahoituksen järjesti hänen opiskeluaikainen huonetoverinsa Leo Mechelin.
>
> Rahat tulivat Mechelinin rikkaalta anopilta. Kaksi vuotta myöhemmin Idestam päätti laajentaa, ja Mechelin osti anoppinsa nimissä konkurssipesästä Nokian kartanon. Kartanon mailla oli Nokiankoski, josta uusi puuhiomo sai voimansa.
>
> Vuonna 1871 yrityksestä tehtiin osakeyhtiö, jonka nimi oli Nokia Aktiebolag, ja yhdeksän vuotta myöhemmin se sai ensimmäisen paperikoneensa. Naapuriin muutti vuonna 1904 Helsingistä Eduard Polónin johtama Suomen Gummitehdas, joka teki kalosseja ja myöhemmin myös kumisaappaita ja sai käyttövoimansa Nokia Aktiebolagin voimalaitoksesta. Kalossit se myi Nokia-nimellä, jotta ne erottuisivat venäläisistä.
>
> 1910-luvulla Nokia Aktiebolag oli vararikon partaalla. Gummitehdas osti sen vuonna 1918 turvatakseen energiansaantinsa ja neljä vuotta myöhemmin vielä Suomen Kaapelitehtaan, joka valmisti puhelin- ja lennätinkaapeleita.
>
> Yhtiöt yhdistettiin vuodenvaihteessa 1966–1967 Oy Nokia Ab:ksi.

**Poisjätöt:** maailman suurin matkapuhelinvalmistaja 1998, Nokia 3310 ja 126 miljoonaa kappaletta, puhelinten myynti Microsoftille 5,44 miljardilla, Alcatel-Lucent ja nykyinen toiminta Espoossa. Ne kuuluvat eri vaiheeseen kuin juoni. Jos lukija tarvitsee ne, valitse juoneksi puhelinvuodet.

Pääväite, yhtiön uudistuminen, näkyy tapahtumista: puuhioke, paperi, kalossit ja kaapelit. Sitä ei sanota erikseen.
