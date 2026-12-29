"""E. Ajatuskulku: käsitteiden jatkuvuus, uusi tieto, paluut, konkretia ja katkokset."""
import math
import re
from collections import Counter
from statistics import mean

from sanasto import abstrakti

SIIRTYMA = re.compile(r"^[”\"(]?(?:myös|lisäksi|mutta|kuitenkin|toisaalta|toinen|toiseksi|kolmanneksi|ensin|sitten|lopuksi|siksi|siis|silti|samalla|"
                      r"sen sijaan|esimerkiksi|näin|tä[mnsthl]\w+|nä[mi]\w+|se|ne|sen|siinä|siitä|niin|joten|vaikka|kun|jos|ja|vielä|entä)\b", re.I)
VIITTAUS = re.compile(r"^(?:Tämä|Tämän|Tätä|Tässä|Tästä|Tähän|Tällä|Se)\s+(?!on\b|vuo[ns]|viiko|kirja|tutkimu|essee|teksti|työ)", re.U)
SELITYS = re.compile(r"\b(?:toisin sanoen|toisin sanottuna|eli|tämä tarkoittaa|tarkoittaa sitä|kuten (?:aiemmin|edellä|jo))\b", re.I)
SAMANKALTAISUUS = 0.6


def paallekkain(a, b):
    a, b = set(a), set(b)
    return len(a & b) / min(len(a), len(b)) if a and b else 0.0


def samuus(a, b, idf):
    """IDF-painotettu kosini kahden virkkeen sisältösanoille."""
    x, y = set(a), set(b)
    if len(x) < 4 or len(y) < 4:
        return 0.0
    return sum(idf[s] ** 2 for s in x & y) / math.sqrt(sum(idf[s] ** 2 for s in x) * sum(idf[s] ** 2 for s in y))


def uutuus(osat):
    """Kappaleittain: kuinka suuri osa sisältösanoista on tekstissä uusia."""
    nahdyt, ulos = set(), []
    for k in osat:
        s = {x for v in k for x in v.sisalto}
        ulos.append(len(s - nahdyt) / len(s) if s else 1.0)
        nahdyt |= s
    return ulos


def mittaa(osat):
    vv = [v for k in osat for v in k]
    ulos = {"selittäviä liitteitä/100 virkettä": 100 * sum(bool(SELITYS.search(v.teksti)) for v in vv) / len(vv)}
    if not vv[0].muodot:
        return ulos
    if len(vv) >= 6:
        ulos["peräkkäisten virkkeiden yhteiset käsitteet %"] = 100 * mean(paallekkain(a.sisalto, b.sisalto) for a, b in zip(vv, vv[1:]))
    if len(osat) >= 4:
        u = uutuus(osat)[1:]
        ulos["uusia käsitteitä kappaleessa %"] = 100 * mean(u)
        kpl = [{s for v in k for s in v.sisalto} for k in osat]
        ulos["kappaleiden yhteiset käsitteet %"] = 100 * mean(paallekkain(a, b) for a, b in zip(kpl, kpl[1:]))
        maara = Counter(s for k in kpl for s in k)
        ulos["palaavia käsitteitä %"] = 100 * sum(n >= 3 for n in maara.values()) / max(1, len(maara))
    sanat = [m for v in vv for m in v.muodot]
    konkreettiset = sum(m.luokka == "nimi" for m in sanat) + sum(len(re.findall(r"\d+", v.teksti)) for v in vv)
    ulos["nimiä ja lukuja/100 sanaa"] = 100 * konkreettiset / len(sanat)
    if len(vv) >= 6:
        ulos["virkkeitä, joissa vain abstraktia %"] = 100 * mean(
            sum(map(abstrakti, v.muodot)) >= 2 and not any(m.luokka == "nimi" for m in v.muodot) and not re.search(r"\d", v.teksti) for v in vv)
    return ulos


def loydokset(osat):
    ulos = []
    vv = [v for k in osat for v in k]
    esiintyy = Counter(s for v in vv for s in set(v.sisalto))
    idf = {s: math.log((len(vv) + 1) / n) for s, n in esiintyy.items()}
    for j, b in enumerate(vv):
        paras = max(((samuus(a.sisalto, b.sisalto, idf) if a.teksti != b.teksti else 1.0, i) for i, a in enumerate(vv[:j]) if len(a.sanat) >= 5), default=(0, 0))
        if paras[0] >= SAMANKALTAISUUS and len(b.sanat) >= 5:
            a = vv[paras[1]]
            ulos.append((b.rivi, b.kappale, "61", f"sama ajatus kuin K{a.kappale}: ”{a.teksti[:60]}”", b.teksti))
    osuudet = uutuus(osat)
    for i, k in enumerate(osat):
        if i and len(k) >= 2 and osuudet[i] < 0.2:
            ulos.append((k[0].rivi, k[0].kappale, "56" if i == len(osat) - 1 else "61", "kappale ei tuo juuri uusia käsitteitä", k[0].teksti))
        if i and len(k) >= 2 and VIITTAUS.match(k[0].teksti):
            ulos.append((k[0].rivi, k[0].kappale, "60", "mihin kappaleen alun viittaussana viittaa?", k[0].teksti))
        if k[-1].teksti.rstrip().endswith(("…", "...", ",")):
            ulos.append((k[-1].rivi, k[-1].kappale, "60", "ajatus jää kesken", k[-1].teksti))
    for i in range(1, len(osat)):
        nykyinen = {s for v in osat[i] for s in v.sisalto}
        aiemmat = {s for k in osat[:i] for v in k for s in v.sisalto}
        if len(osat[i]) >= 2 and len(nykyinen) >= 8 and not nykyinen & aiemmat and not SIIRTYMA.match(osat[i][0].teksti):
            ulos.append((osat[i][0].rivi, osat[i][0].kappale, "60", "ei yhteyttä aiempaan: tarkista siirtymä", osat[i][0].teksti))
    return ulos
