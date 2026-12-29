# Kirjoitusasu: Kielitoimiston ohjepankin säännöt

Nämä ovat skillin ainoat säännöt, joille on suora ensisijainen lähde. Ne eivät todista tekoälyä, mutta tekoälyteksti rikkoo niitä englannin mallin takia. Korjaa aina, paitsi koodissa, lainauksissa ja nimissä.

`scripts/tarkista.py` löytää näistä useimmat (koodi K1–K10).

## K1 Ajatusviiva

- Ajatusviiva on `–` (U+2013), ei pitkä `—` eikä yhdysmerkki `-`.
- Virkkeen välimerkkinä sen molemmin puolin on välilyönti: `Hinta – jos sen voi niin sanoa – nousi.`
- Väli- ja ajanilmauksissa ilman välejä: `ma–pe`, `klo 9–17`, `2025–2026`.
- Käytä säästeliäästi, koska viiva menettää tehonsa. Kun tekoälyteksti käyttää viivaa joka kappaleessa, korvaa useimmat pisteellä, pilkulla tai kaksoispisteellä.

Ennen: `Työkalu on nopea — ja se säästää aikaa.`
Jälkeen: `Työkalu on nopea, ja se säästää aikaa.`

Lähde: [Ajatusviiva](https://kielitoimistonohjepankki.fi/ohje/ajatusviiva/), [Ajatusviiva virkkeen välimerkkinä](https://kielitoimistonohjepankki.fi/ohje/ajatusviiva-virkkeen-valimerkkina/)

## K2 Lainausmerkit

- Suomessa lainausmerkit ovat samanmuotoiset molemmissa päissä: `”näin”`, sisäkkäiset `’näin’`.
- Englantilaiset `“näin”` ja saksalaiset `„näin“` ovat virheitä.
- Suorat `"näin"` ovat kirjoituskoneen perintöä. Ne kelpaavat koodissa, Markdownin teknisissä osissa ja pikaviesteissä, mutta viimeistellyssä tekstissä käytetään `”`.

Lähde: [Lainausmerkit](https://kielitoimistonohjepankki.fi/ohje/lainausmerkit/)

## K3 Desimaalipilkku

`2,5 %`, `0,09 €/min`, ei `2.5 %`.

Lähde: [Desimaaliluvut](https://kielitoimistonohjepankki.fi/ohje/luvut-ja-numerot-desimaaliluvut/)

## K4 Tuhaterotin

Välilyönti, mieluiten sitova: `23 500`, `1 200 000`. Ei pilkkua eikä pistettä: `23,500` luetaan suomeksi desimaaliluvuksi.

## K5 Rahasummat

- Euromerkki luvun perään välilyönnin kanssa: `29,90 €`, ei `€29.90`.
- Juoksevassa tekstissä usein sana: `29,90 euroa`.

Lähde: [Rahasummat](https://kielitoimistonohjepankki.fi/ohje/rahasummat/)

## K6 Päiväys

- `3.4.2025`, ei `03.04.2025`, ei `2025-04-03` juoksevassa tekstissä, ei `April 3`.
- Kuukauden nimellä: `3. huhtikuuta 2025`.

Lähde: [Päiväys](https://kielitoimistonohjepankki.fi/ohje/53)

## K7 Otsikot

- Vain ensimmäinen sana ja erisnimet isolla: `Varhainen elämä ja koulutus`, ei `Varhainen Elämä Ja Koulutus`.
- Ei pistettä otsikon perään.

Lähde: [Otsikot](https://kielitoimistonohjepankki.fi/ohje/otsikot/). Suomen Wikipedia mainitsee englantimalliset isot alkukirjaimet tekoälyn merkkinä.

## K8 Pienet alkukirjaimet

- Kuukaudet, viikonpäivät ja vuodenajat virkkeen keskellä pienellä: `maanantaina`, `tammikuussa`.
- Kielten nimet pienellä: `suomi`, `englanti`, `ruotsin kieli`. Maan nimi isolla: `Suomi`, `Ruotsi`.
- Kaksoispisteen jälkeen pieni alkukirjain, ellei perässä ole kokonainen virke tai lainaus.

## K9 Muotoilu

Ei ohjepankin sääntö vaan tekoälyn tapa (Yrittäjät.fi 5.12.2025, suomen Wikipedia):

- Lihavointi jokaisessa kappaleessa.
- Luettelot, joissa joka rivi alkaa lihavoidulla `**Nimi:**`-otsikolla.
- Emojit asiatekstissä.
- Kaava johdanto, kolme väliotsikkoa, yhteenveto, vaikka teksti on lyhyt.

Korjaa vain, jos muotoilu ei palvele lukijaa. Ohjeteksti saa olla luettelo.

## K10 Näkymättömät merkit

Ei ohjepankin sääntö vaan tekninen siivous. Nollalevyiset merkit (U+200B, U+2060, U+FEFF) ja tavutusvihjeet (U+00AD) tulevat usein kopioinnin mukana ja rikkovat haun ja oikoluvun. Ne eivät todista tekoälyä. Sitova välilyönti (U+00A0) on oikein luvuissa ja jää tekstiin.

Tiedostosta: `perl -CSD -i -pe 's/[\x{200B}\x{2060}\x{FEFF}\x{00AD}]//g' teksti.md`
