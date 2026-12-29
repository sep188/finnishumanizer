# Yleisprofiilin ja runkojen rakentaminen

Skilli ei tarvitse tätä kansiota. Tällä lasketaan `references/profiilit.json`, `references/rungot.json` ja `aineisto/lahteet.json` uudelleen. Tekstit jäävät työkansioon, eikä niitä saa lisätä repoon.

```bash
python3 -m venv --system-site-packages venv && venv/bin/pip install -r requirements.txt   # Voikko tulee järjestelmästä
mkdir -p TYÖ/url TYÖ/teksti TYÖ/opin && cd TYÖ
python url.py 000_00000 ...          # FineWeb-2:n osien osoitteet ja päiväykset
python nouda.py 000_00000 ...        # valitut tekstit lajeittain
python opinnayte.py lut <OAI-osoite> <kokoelma> 20 150   # avoimet kandidaatintyöt, viive sekunteina ja määrä
python aalto.py
python fincore.py                    # FinCORE-luokitin; aineisto kansioon raaka/fincore
```

Sitten repon juuressa:

```bash
python aineisto/siivoa.py TYÖ
python aineisto/koosta.py mittaa TYÖ       # tulostaa virkerajat, jotka ovat koosta.py:n vakiossa RAJAT
python aineisto/koosta.py profiilit TYÖ
python aineisto/koosta.py rungot TYÖ
python aineisto/koosta.py juoni TYÖ
python aineisto/kalibroi.py TYÖ TEKOÄLYTEKSTIEN_KANSIO
```

Tarkista ennen hakua kunkin arkiston robots.txt, viive ja tekstinlouhinnan lupa. Jätä pois lähteet, jotka kieltävät tekoälykäytön.
