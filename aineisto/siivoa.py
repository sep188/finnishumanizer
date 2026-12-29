"""Siivoa ja luokittele raaka-aineisto: roskarivit, mainokset, konekäännökset, rikkinäiset tekstit ja kaksoiskappaleet.

    python aineisto/siivoa.py TYÖKANSIO

Lukee TYÖKANSIO/teksti/*.jsonl (FineWeb-2) ja TYÖKANSIO/opin/*.jsonl (opinnäytteet), kirjoittaa TYÖKANSIO/puhdas.jsonl
ja TYÖKANSIO/hylkaykset.json. Vaatii scikit-learnin ja luokittimen TYÖKANSIO/fincore.pkl (aineisto/fincore.py).
"""
import glob
import hashlib
import json
import pickle
import re
import sys
from collections import Counter, defaultdict
from multiprocessing import Pool
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "aineisto")]
from morfologia import jasennin  # noqa: E402
from teksti import SANA, kappaleet, lauseet  # noqa: E402

RAJAPAIVA = "2023-01-01"
MAX_SANOJA = 1500
MIN_SANOJA = 120
MIN_VIRKKEITA = 6
ROSKA = re.compile(r"eväste|cookie|uutiskirje|jaa (?:facebook|twitter|artikkeli|tämä)|lue myös|lue lisää|kommentoi|kommentit|copyright|©|"
                   r"kaikki oikeudet|kirjaudu|rekisteröidy|tilaa |avainsanat|tunnisteet|lähettänyt|julkaistu|päivitetty|sisältöjulkaisija|"
                   r"takaisin|näytä kaikki|\bklikkaa\b|javascript|^\|", re.I)
LOPPU = re.compile(r"[.!?…:][”\"’)\]]*\s*$")
MAINOS = re.compile(r"kasino|vedonly|pikalaina|escort|porno|seksitreff|alennuskood|ostoskori|lisää koriin|ilmaiskierro|viagra", re.I)
OTSIKKO = r"(?mi)^\s*(?:\d+\.?\d*\.?\s+)?(?:{})\s*$"
ALKU = re.compile(OTSIKKO.format("johdanto"))
LOPETUS = re.compile(OTSIKKO.format(r"yhteenveto|johtopäätökset|pohdinta|loppupäätelmät|päätäntö|lopuksi|(?:yhteenveto|johtopäätökset|pohdinta) ja [a-zåäö]+"))
LAHTEET = re.compile(OTSIKKO.format("lähteet|lähdeluettelo|kirjallisuus|viitteet"))
LUKU2 = re.compile(r"(?m)^\s*2\.?\d*\.?\s+[A-ZÅÄÖ][^.\n]{3,}$")


def opinnaytteen_proosa(t):
    """Johdanto ja loppuluku PDF:n -layout-tekstistä. Sisällysluettelo, sivunumerot ja lähteet jäävät pois."""
    def siisti(osa):
        osa = re.sub(r"\n[^\S\n]*(?:\d{1,3}|[ivx]+)[^\S\n]*\n?\f|\f[^\S\n]*(?:\d{1,3})?", "\n", osa)
        ulos = []
        for k in re.split(r"\n\s*\n", osa):
            k = re.sub(r"(?<=[a-zåäö])-\n\s*(?=[a-zåäö])", "", k)
            k = re.sub(r"\s+", " ", k).strip()
            if re.fullmatch(r"\d*", k):
                continue
            if ulos and not LOPPU.search(ulos[-1]) and k[:1].islower():
                ulos[-1] += " " + k
            else:
                ulos.append(k)
        kelpaa, n = [], 0
        for k in ulos:
            if LOPPU.search(k) and len(k.split()) >= 8 and n < MAX_SANOJA // 2:
                kelpaa.append(k)
                n += len(k.split())
        return kelpaa
    alut = [m.end() for m in ALKU.finditer(t)]
    lahteet = [m.start() for m in LAHTEET.finditer(t)]
    if not alut or not lahteet:
        return ""
    alku, loppu = alut[-1], max(lahteet)
    luku2 = LUKU2.search(t, alku)
    osat = siisti(t[alku:luku2.start() if luku2 else alku + 6000])
    lopetukset = [m.end() for m in LOPETUS.finditer(t) if alku < m.end() < loppu]
    if lopetukset:
        osat += siisti(t[lopetukset[-1]:loppu])
    return "\n\n".join(osat)


def verkkosivun_proosa(t, vakiorivit):
    rivit = []
    n = 0
    for r in t.split("\n"):
        r = r.strip()
        if not LOPPU.search(r) or len(r.split()) < 4 or r in vakiorivit or len(r) < 200 and ROSKA.search(r):
            continue
        rivit.append(r)
        n += len(r.split())
        if n >= MAX_SANOJA:
            break
    return "\n\n".join(rivit)


J = None


def laatu(d):
    """Palauta hylkäyksen syy tai None."""
    global J
    J = J or jasennin()
    t = d["t"]
    osat = kappaleet(t)
    sanat = [s for _, k in osat for s in SANA.findall(k)]
    virkkeita = sum(len(lauseet(k)) for _, k in osat)
    if len(sanat) < MIN_SANOJA:
        return "alle 120 sanaa"
    if virkkeita < MIN_VIRKKEITA:
        return "alle 6 virkettä"
    if len(sanat) / virkkeita > 45:
        return "virkejako rikki"
    if MAINOS.search(d["url"] + " " + t):
        return "mainos (sanat)"
    if re.search(r"Ã|\ufffd|ï¿½", t) or sum(c.isdigit() for c in t) > 0.08 * len(t) or sum(s.isupper() and len(s) > 3 for s in sanat) > 0.1 * len(sanat):
        return "rikkinäinen teksti"
    tuntemattomia = sum(not J(s).tunnettu and s[0].islower() for s in sanat) / len(sanat)
    if tuntemattomia > (0.12 if d["laji"] in ("viesti", "blogit") else 0.06):
        return "vieraita tai rikkinäisiä sanoja"
    return None


def kaksoiskappaleet(docs):
    """Hylkää teksti, jonka 8 sanan jaksoista yli 30 % on jo nähty."""
    nahdyt, ulos = set(), []
    for d in docs:
        s = [x.lower() for x in SANA.findall(d["t"])]
        jaksot = {hash(tuple(s[i:i + 8])) for i in range(0, len(s) - 7)}
        d["kopio"] = bool(jaksot) and len(jaksot & nahdyt) / len(jaksot) > 0.3
        if not d["kopio"]:
            nahdyt |= jaksot
        ulos.append(d)
    return ulos


VAARA_OSOITE = {"virallinen": lambda d: re.search(r"(?:seura|maa|asia)kunta\.fi", d),
                "lukio": lambda d: not re.search(r"^inspos\.fi$|lukio.*lehti|verkkolehtilinkki", d)}
LAJIT = {"lukio": "lukio", "opiskelija": "opiskelija", "akateeminen": "akateeminen", "raportti": "raportti", "mielipide": "mielipide",
         "virallinen": "virallinen", "blogi": "blogit", "foorumi": "viesti", "asia": "asiateksti"}


def lue(kansio):
    for f in sorted(glob.glob(f"{kansio}/opin/*.jsonl")):
        for r in open(f, encoding="utf-8"):
            x = json.loads(r)
            if x["saatavilla"] < RAJAPAIVA:
                yield dict(laji="kandi", url=x["id"], d=Path(f).stem, pvm=x["saatavilla"], lahde=Path(f).stem, ala=x.get("ala", ""), t=opinnaytteen_proosa(x["teksti"]))
    sivut = [json.loads(r) for f in sorted(glob.glob(f"{kansio}/teksti/*.jsonl")) for r in open(f, encoding="utf-8")]
    rivit = defaultdict(set)
    for i, x in enumerate(sivut):
        for r in set(x["t"].split("\n")):
            rivit[(x["d"], r.strip())].add(i)
    vakio = defaultdict(set)
    for (d, r), ii in rivit.items():
        if len(ii) >= 3:
            vakio[d].add(r)
    for x in sivut:
        if x["laji"] in VAARA_OSOITE and VAARA_OSOITE[x["laji"]](x["d"]):
            continue
        if x["pvm"] < RAJAPAIVA:
            yield dict(laji=LAJIT[x["laji"]], url=x["url"], d=x["d"], pvm=x["pvm"], lahde="fineweb-2", ala="", t=verkkosivun_proosa(x["t"], vakio[x["d"]]))


def main(kansio):
    docs = list(lue(kansio))
    syyt = defaultdict(Counter)
    with Pool(6) as pool:
        for d, syy in zip(docs, pool.imap(laatu, docs, 50)):
            d["syy"] = syy
    kelpo = kaksoiskappaleet([d for d in docs if not d["syy"]])
    for d in kelpo:
        if d["kopio"]:
            d["syy"] = "kaksoiskappale"
    kelpo = [d for d in kelpo if not d["syy"]]
    from fincore import norm
    v, m, luokat = pickle.load(open(f"{kansio}/fincore.pkl", "rb"))
    P = m.predict_proba(v.transform([norm(d["t"]) for d in kelpo]))
    ix = {k: i for i, k in enumerate(luokat)}
    for d, p in zip(kelpo, P):
        q = {k: float(p[i]) for k, i in ix.items()}
        d["rek"] = {k: round(x, 2) for k, x in sorted(q.items(), key=lambda a: -a[1])[:3]}
        if q["MT"] > 0.5:
            d["syy"] = "konekäännös (FinCORE-luokitin)"
        elif q["DS"] > 0.5 or q["IP"] > 0.6 and d["laji"] in ("blogit", "asiateksti", "raportti"):
            d["syy"] = "mainos tai myyntiteksti (FinCORE-luokitin)"
        elif d["laji"] == "blogit":
            oma, muu = q["PB"] + q["TB"], max(q["OB"], q["OP"], q["CB"], q["IB"], q["RV"], q["HI"], q["IN"])
            d["laji"] = "henkilökohtainen" if oma > 0.5 and oma > muu else "blogi" if muu > 0.3 else ""
            d["syy"] = None if d["laji"] else "blogin tyyppi epäselvä"
        elif d["laji"] == "asiateksti" and max(q["OP"], q["PB"], q["ID"], q["IP"]) > 0.4:
            d["syy"] = "ei asiateksti (FinCORE-luokitin)"
    alkup = Counter(d["laji"] if d["laji"] not in ("blogi", "henkilökohtainen", "") else "blogit" for d in docs)
    for d in docs:
        if d["syy"]:
            syyt["blogit" if d["laji"] in ("blogi", "henkilökohtainen", "") else d["laji"]][d["syy"]] += 1
    with open(f"{kansio}/puhdas.jsonl", "w", encoding="utf-8") as f:
        for d in kelpo:
            if not d["syy"]:
                tunnus = hashlib.sha256(d["t"].encode()).hexdigest()[:16]
                f.write(json.dumps({"id": tunnus, **{k: d[k] for k in ("laji", "url", "d", "pvm", "lahde", "ala", "rek", "t")}}, ensure_ascii=False) + "\n")
    json.dump({"ehdokkaita": alkup, "hylätty": syyt}, open(f"{kansio}/hylkaykset.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("ehdokkaita", dict(alkup))
    print("kelpaa", Counter(d["laji"] for d in kelpo if not d["syy"]))
    for k, c in syyt.items():
        print(k, dict(c.most_common()))


if __name__ == "__main__":
    main(sys.argv[1])
