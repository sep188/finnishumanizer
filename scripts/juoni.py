"""Juoni: pysyykö teksti samoissa asioissa, liittyvätkö virkkeet toisiinsa ja onko lukuja liikaa.

Rajat ovat ihmistekstien 25. ja 95. prosenttipisteitä (aineisto/koosta.py juoni, references/mittaus.md).
"""
import re
from collections import Counter

from koheesio import SIIRTYMA

LUKU = re.compile(r"\d+(?:[  .,:–-]\d+)*")
MITAT = set("""tammikuu helmikuu maaliskuu huhtikuu toukokuu kesäkuu heinäkuu elokuu syyskuu lokakuu marraskuu joulukuu
    prosentti euro kilometri metri miljoona tuhat kello päivä viikko kuukausi vuosikymmen""".split())
PAAASIOITA = 3
SAMA = 0.5
ENINTAAN = 6


def nimet(virke):
    return [m.lemma for m in virke.muodot if m.luokka == "nimi"]


def asiat(virke):
    return set(virke.sisalto) - MITAT


def lukuja(virke):
    return len(LUKU.findall(virke.teksti))


def yleinen(virke):
    return not nimet(virke) and not lukuja(virke) and not any(m.luokka == "numeraali" and m.lemma != "yksi" for m in virke.muodot)


def paaasiat(virkkeet):
    """Käsitteet, jotka ovat useimmassa virkkeessä. Yhdesti mainittu ei ole pääasia."""
    maara = Counter(s for v in virkkeet for s in asiat(v))
    return [s for s, n in maara.most_common(PAAASIOITA) if n > 1]


def liittyy(edellinen, virke):
    return bool(asiat(edellinen) & asiat(virke)) or bool(SIIRTYMA.match(virke.teksti))


def mittaa(osat):
    vv = [v for k in osat for v in k]
    paa = set(paaasiat(vv))
    return {"lukuja/100 sanaa": 100 * sum(map(lukuja, vv)) / sum(len(v.sanat) for v in vv),
            "pääasia mainitaan, % virkkeistä": 100 * sum(bool(paa & asiat(v)) for v in vv) / len(vv),
            "liittyy edelliseen, % virkkeistä": 100 * sum(liittyy(a, b) for a, b in zip(vv, vv[1:])) / max(1, len(vv) - 1)}


RAJAT = {"lukuja/100 sanaa": (0, 6, "lukulista: jätä luvut, joita juoni ei tarvitse"),
         "pääasia mainitaan, % virkkeistä": (40, 90, "aihe vaihtuu: kerro yhdestä asiasta", "sama sana on lähes joka virkkeessä: poista tyhjä toisto"),
         "liittyy edelliseen, % virkkeistä": (30, 100, "virkkeet ovat irrallisia: jatka edellisen asiaa")}


def irralliset(osat):
    """Virkkeet, jotka eivät liity edelliseen, seuraavaan eivätkä pääasioihin."""
    vv = [v for k in osat for v in k]
    paa = set(paaasiat(vv))
    return [v for i, v in enumerate(vv) if not paa & asiat(v) and not (i and liittyy(vv[i - 1], v))
            and not (i + 1 < len(vv) and liittyy(v, vv[i + 1]))]


def kierratetyt(alku, loppu):
    """Uuden tekstin yleisluontoiset virkkeet, joiden sanoista vähintään puolet on samassa alkuperäisen virkkeessä."""
    vanhat = [asiat(v) for k in alku for v in k]
    return [v for k in loppu for v in k if yleinen(v) and len(asiat(v)) >= 2
            and any(len(asiat(v) & x) >= SAMA * len(asiat(v)) for x in vanhat)]


def raportti(osat):
    vv = [v for k in osat for v in k]
    if len(vv) < 6 or not vv[0].muodot:
        return []
    ulos = [f"  pääasiat: {', '.join(paaasiat(vv)) or 'ei yhtään toistuvaa'}"]
    for nimi, arvo in mittaa(osat).items():
        ala, yla, *vihjeet = RAJAT[nimi]
        ulos.append(f"  {nimi} {arvo:.3g} [{ala}–{yla}]" + ("" if ala <= arvo <= yla else f" {vihjeet[-1 if arvo > yla else 0]}"))
    irti = irralliset(osat)
    ulos += [f"  r{v.rivi} irrallinen: ”{v.teksti[:60]}”" for v in irti[:ENINTAAN]]
    return ["Juoni (vihje, ei virhe):"] + ulos
