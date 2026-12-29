# Oma tyyli ja yleisprofiili

## Komennot

Näytteet ovat vapaaehtoisia. Ilman niitä käytössä on yleisprofiili. Käytä vain tekstejä, jotka käyttäjä on nimennyt omikseen. Tavallista muokkausta ei tallenneta näytteeksi.

| Pyyntö | Komento (skillin kansiossa) |
|---|---|
| lisää | `python3 -I scripts/profiili.py lisää oma.md toinen.txt [--piirre suora]` |
| näytä, profiili | `python3 -I scripts/profiili.py näytä` |
| poista 2 | `python3 -I scripts/profiili.py poista 2` |
| unohda | `python3 -I scripts/profiili.py unohda` vain nimenomaisesta pyynnöstä |
| yleinen | `python3 -I scripts/profiili.py yleinen` näyttää yleisprofiilin |

- Näytteitä on enintään 10. Yli 300 sanan teksti riittää täyteen painoon. Merkki `-` lukee vakiosyötteen.
- Kerro käyttäjälle, jos näytteitä on alle kolme tai ne eroavat toisistaan paljon. Arvio on silloin epävarma.
- Piirteet (enintään kolme): arkinen, yleiskielinen, muodollinen, kuiva huumori, pohdiskeleva, suora, esimerkistä päätelmään, väite ensin, kertova, keskusteleva. Valitse ne vain, jos käyttäjä on muutenkin näyttänyt tekstin sinulle. Muuten älä avaa näytteitä, sillä skripti lukee ne paikallisesti.
- Kanta `~/.finnishumanizer/profiili.sqlite3` sisältää vain lukuja, piirteet ja tiivisteen kopioiden tunnistamiseen. Teksti ja polut eivät tallennu.
- Version 5 näytteissä on vanhat mittarit. Ne näkyvät listalla, mutta ne pitää poistaa ja lisätä uudelleen.

## Miten näytteet vaikuttavat

Kunkin mittarin odotus on painotettu keskiarvo: oma paino on n / (n + k), loput yleisprofiilin mediaanista.

- **n** on näytteiden määrä. Alle 300 sanan näyte painaa vähemmän.
- **k** kertoo, kuinka paljon sama kirjoittaja vaihtelee omissa teksteissään verrattuna kirjoittajien välisiin eroihin. Se on laskettu blogeista, joista aineistossa oli vähintään kolme kirjoitusta (`profiilit.json`, `vakaus`). Kun k on pieni, piirre on henkilökohtainen ja jo muutama näyte riittää.
- Odotusväli kapenee näytteiden myötä, mutta jää vähintään kirjoittajan oman vaihtelun levyiseksi.

300 sanan raja ja oletus k = 3 ovat arvioita, eivät mittauksia.

## Tulkinta

- Väli kertoo, missä 90 % vertailuteksteistä on. Joka kymmenes hyvä teksti jää kunkin mittarin välin ulkopuolelle.
- Alle 120 sanan tekstiä ei verrata profiiliin.
- Kaikkia tekstejä verrataan samaan yleisprofiiliin, jossa jokaisella aineiston tekstilajilla on sama paino.
- Käytä omaa tyyliä rytmin, sanatason ja rakenteen suuntana. Älä kopioi näytteiden virkkeitä äläkä siirrä niiden tapahtumia tekstiin.
