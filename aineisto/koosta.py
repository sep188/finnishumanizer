"""Laske siivotusta aineistosta yleisprofiili ja mittarien vakaus.

    python aineisto/koosta.py mittaa TYÖKANSIO     # puhdas.jsonl -> mitat.jsonl
    python aineisto/koosta.py profiilit TYÖKANSIO  # mitat.jsonl -> references/profiilit.json ja aineisto/lahteet.json
    python aineisto/koosta.py rungot TYÖKANSIO     # puhdas.jsonl -> references/rungot.json
    python aineisto/koosta.py juoni TYÖKANSIO      # puhdas.jsonl -> juonimittareiden rajat näytölle

Testiosaa (noin viidennes, erotettu verkkotunnuksen tai tekstin tiivisteen perusteella) ei käytetä profiileihin.
"""
import hashlib
import json
import random
import re
import sys
from collections import Counter, defaultdict
from multiprocessing import Pool
from pathlib import Path
from statistics import mean, pvariance

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import juoni  # noqa: E402
from mittarit import mittaa  # noqa: E402
from morfologia import jasennin  # noqa: E402
from rytmi import pituudet, prosenttipiste  # noqa: E402
from teksti import jasenna  # noqa: E402

# Aineistoryhmä -> laji, jotta jokainen laji painaa yleisprofiilissa yhtä paljon.
LAJI = {"kandi": "yliopistoessee", "opiskelija": "lukioessee", "lukio": "lukioessee", "akateeminen": "akateeminen", "raportti": "raportti",
        "mielipide": "mielipide", "blogi": "blogi", "henkilökohtainen": "henkilökohtainen", "asiateksti": "asiateksti",
        "virallinen": "virallinen", "viesti": "viesti"}
PISTEET = (.05, .25, .5, .75, .95)
J = None


def testiosa(d):
    avain = d["id"] if d["laji"] in ("kandi", "opiskelija", "lukio", "akateeminen") else d["d"]
    return int(hashlib.sha256(avain.encode()).hexdigest(), 16) % 5 == 0


def lue(polku):
    with open(polku, encoding="utf-8") as f:
        return [json.loads(r) for r in f]


def yksi(d):
    global J
    J = J or jasennin()
    osat = jasenna(d["t"], J)
    pit = pituudet(osat)
    return {k: d[k] for k in ("id", "laji", "d", "pvm", "lahde")} | {"testi": testiosa(d), "sanat": sum(pit), "pit": pit, "arvot": mittaa(osat, RAJAT)}


RAJAT = (5, 21)  # opetusosan virkepituuksien 10. ja 90. prosenttipiste


def laske(kansio):
    docs = lue(f"{kansio}/puhdas.jsonl")
    with Pool(6) as pool, open(f"{kansio}/mitat.jsonl", "w", encoding="utf-8") as f:
        for r in pool.imap(yksi, docs, 40):
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    pit = sorted(p for r in lue(f"{kansio}/mitat.jsonl") if not r["testi"] for p in r["pit"])
    print("tekstejä", len(docs), "virkkeitä", len(pit), "virkepituuden p10 ja p90:", prosenttipiste(pit, .1), prosenttipiste(pit, .9))


def pyorista(x):
    return float(f"{x:.3g}")


def jakaumat(rivit):
    arvot = defaultdict(list)
    for r in rivit:
        for k, v in r["arvot"].items():
            arvot[k].append(v)
    return {k: [pyorista(prosenttipiste(v, p)) for p in PISTEET] for k, v in arvot.items() if len(v) >= 40}


def vakaus(rivit):
    """k = kirjoittajan sisäinen varianssi / kirjoittajien välinen varianssi. Oman profiilin paino on n / (n + k).

    Arvio on tehty saman blogin eri kirjoituksista (vähintään 3 kirjoitusta), yksisuuntaisella varianssianalyysillä.
    """
    ryhmat = defaultdict(list)
    for r in rivit:
        if r["laji"] in ("blogi", "henkilökohtainen"):
            ryhmat[r["d"]].append(r["arvot"])
    ryhmat = [g for g in ryhmat.values() if len(g) >= 3]
    ulos = {}
    for k in {k for g in ryhmat for a in g for k in a}:
        gg = [[a[k] for a in g if k in a] for g in ryhmat]
        gg = [g for g in gg if len(g) >= 3]
        if len(gg) < 15:
            continue
        sisainen = mean(pvariance(g) * len(g) / (len(g) - 1) for g in gg)
        n = len(gg) / sum(1 / len(g) for g in gg)
        keskiarvot = [mean(g) for g in gg]
        valinen = max(pvariance(keskiarvot) * len(gg) / (len(gg) - 1) - sisainen / n, 0)
        ulos[k] = pyorista(min(50, sisainen / valinen)) if valinen else 50
    return ulos, len(ryhmat), sum(map(len, ryhmat))


def profiilit(kansio):
    rivit = lue(f"{kansio}/mitat.jsonl")
    opetus = [r for r in rivit if not r["testi"]]
    lajit = defaultdict(list)
    for r in opetus:
        lajit[LAJI[r["laji"]]].append(r)
    pienin = min(len(v) for v in lajit.values())
    rnd = random.Random(6)
    # Yleisprofiilissa jokaisella lajilla on sama paino.
    lajit["yleinen"] = [r for v in list(lajit.values()) for r in rnd.sample(v, pienin)]
    vak, kirjoittajia, kirjoituksia = vakaus(opetus)
    ulos = {"versio": "7.0.0", "raja": "2023-01-01", "pisteet": PISTEET, "virkerajat": RAJAT,
            "vakaus": {"selitys": "kirjoittajan sisäinen / kirjoittajien välinen varianssi", "blogeja": kirjoittajia, "kirjoituksia": kirjoituksia,
                       "k": dict(sorted(vak.items()))},
            "lajit": {}}
    lahteet = {}
    for laji, rr in sorted(lajit.items()):
        if laji == "yleinen":
            ulos["lajit"][laji] = {"tekstejä": len(rr), "sanoja": sum(r["sanat"] for r in rr), "sanoja/teksti": [prosenttipiste([r["sanat"] for r in rr], p) for p in (.05, .5, .95)],
                                   "arvot": jakaumat(rr)}
        kaikki = rr if laji == "yleinen" else [r for r in rivit if LAJI[r["laji"]] == laji]
        lahteet[laji] = {"opetus": len(rr), "testi": sum(r["testi"] for r in kaikki), "verkkotunnuksia": len({r["d"] for r in kaikki}),
                         "alku": min(r["pvm"] for r in kaikki), "loppu": max(r["pvm"] for r in kaikki), "lähteet": Counter(r["lahde"] for r in kaikki),
                         "ryhmät": Counter(r["laji"] for r in kaikki), "suurimmat verkkotunnukset": dict(Counter(r["d"] for r in kaikki).most_common(6))}
    (ROOT / "references/profiilit.json").write_text(json.dumps(ulos, ensure_ascii=False, separators=(",", ":")).replace('"arvot":{', '\n"arvot":{') + "\n", encoding="utf-8")
    raaka = (Path(kansio) / "puhdas.jsonl").read_bytes()
    tieto = {"tekstejä": len(rivit), "sanoja": sum(r["sanat"] for r in rivit), "puhdas_sha256": hashlib.sha256(raaka).hexdigest(),
             "hylkäykset": json.loads((Path(kansio) / "hylkaykset.json").read_text(encoding="utf-8")), "lajit": lahteet}
    (ROOT / "aineisto/lahteet.json").write_text(json.dumps(tieto, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    for laji, x in lahteet.items():
        print(f"{laji:18} opetus {x['opetus']:5} testi {x['testi']:4} verkkotunnuksia {x['verkkotunnuksia']}")
    print("vakaus: blogeja", kirjoittajia, "kirjoituksia", kirjoituksia)


def rungot(kansio, maara=600):
    """Vain luvut: jokaisesta virkkeestä sanat, nimet, luvut ja se, jatkaako virke edellisen asiaa."""
    ulos, j = [], jasennin()
    docs = [d for d in lue(f"{kansio}/puhdas.jsonl") if not testiosa(d) and 80 <= len(d["t"].split()) <= 1200]
    random.Random(1).shuffle(docs)
    for d in docs:
        osat = jasenna(d["t"], j)
        vv = [v for k in osat for v in k]
        jatkaa = {id(b): int(juoni.liittyy(a, b)) for a, b in zip(vv, vv[1:])}
        runko = [[[len(v.sanat), len(juoni.nimet(v)), juoni.lukuja(v), jatkaa.get(id(v), 0)] for v in k] for k in osat]
        arvot, tarkkoja = juoni.mittaa(osat), 100 * sum(len(juoni.nimet(v)) + juoni.lukuja(v) for v in vv) / sum(len(v.sanat) for v in vv)
        pit = [len(v.sanat) for v in vv]
        # Luettelot ja rikkinäiset poiminnat pois. Mukaan tarkat tekstit, jotka pysyvät asiassaan ja joiden rytmi vaihtelee (rajat: mittaus.md).
        if (2 <= len(runko) and 22 <= max(pit) <= 45 and max(map(len, runko)) <= 12 and len(vv) >= 2 * len(runko)
                and pvariance(pit) ** 0.5 >= 0.45 * mean(pit) and 4 <= tarkkoja <= 16
                and arvot["lukuja/100 sanaa"] <= 4 and arvot["liittyy edelliseen, % virkkeistä"] >= 43):
            ulos.append(runko)
        if len(ulos) == maara:
            break
    (ROOT / "references/rungot.json").write_text(json.dumps(ulos, separators=(",", ":")) + "\n", encoding="utf-8")
    print(len(ulos), "runkoa")


def juoni_yksi(t):
    global J
    J = J or jasennin()
    return juoni.mittaa(jasenna(t, J))


def juonirajat(kansio):
    """Tulosta juonimittareiden prosenttipisteet pituusluokittain. Rajat kirjataan käsin tiedostoon scripts/juoni.py."""
    luokat = defaultdict(list)
    docs = [d["t"] for d in lue(f"{kansio}/puhdas.jsonl") if not testiosa(d) and 120 <= len(d["t"].split()) <= 1200]
    with Pool(4) as pool:
        for t, arvot in zip(docs, pool.imap(juoni_yksi, docs, 40)):
            n = len(t.split())
            luokat["120–200" if n <= 200 else "201–400" if n <= 400 else "401–1200"].append(arvot)
    for luokka, rivit in sorted(luokat.items()):
        print(luokka, len(rivit), "tekstiä")
        for k in rivit[0]:
            x = sorted(r[k] for r in rivit)
            print(f"  {k:36}", *(f"{x[int(p * (len(x) - 1))]:6.1f}" for p in (.05, .1, .25, .5, .75, .95)))


if __name__ == "__main__":
    {"mittaa": laske, "profiilit": profiilit, "rungot": rungot, "juoni": juonirajat}[sys.argv[1]](sys.argv[2])
