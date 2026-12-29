"""Käyttäjän oma tyyliprofiili (0–10 näytettä) ja sen yhdistäminen yleisprofiiliin.

Kantaan tallennetaan vain tilastot, ei näytteiden tekstiä.
"""
import argparse
import hashlib
import json
import math
import re
import sqlite3
import statistics
import sys
import unicodedata
from collections import Counter
from contextlib import closing
from functools import lru_cache
from pathlib import Path

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent))

from mittarit import mittaa
from morfologia import jasennin
from tarkista import lue, utf8
from teksti import jasenna

KANTA = Path.home() / ".finnishumanizer" / "profiili.sqlite3"
PROFIILIT = Path(__file__).resolve().parents[1] / "references" / "profiilit.json"
TYYLIT = ("arkinen", "yleiskielinen", "muodollinen", "kuiva huumori", "pohdiskeleva",
          "suora", "esimerkistä päätelmään", "väite ensin", "kertova", "keskusteleva")
MAX = 10
TAYSI_NAYTE = 300
OLETUS_K = 3.0


@lru_cache(maxsize=1)
def profiilit():
    return json.loads(PROFIILIT.read_text(encoding="utf-8"))


def yleinen():
    return profiilit()["lajit"]["yleinen"]


def analysoi_teksti(teksti, voikko=True):
    teksti = unicodedata.normalize("NFC", teksti)
    osat = jasenna(teksti, jasennin(voikko))
    return osat, mittaa(osat, tuple(profiilit()["virkerajat"]))


def yhteys():
    KANTA.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    if not KANTA.exists():
        KANTA.touch(mode=0o600, exist_ok=True)
    return sqlite3.connect(KANTA)


def lisaa(polut, piirteet=(), voikko=True):
    if len(polut) > MAX or polut.count("-") > 1:
        raise ValueError("Enintään 10 näytettä. Vakiosyötettä voi käyttää kerran.")
    erä = {}
    for polku in polut:
        teksti = lue(polku)
        osat, arvot = analysoi_teksti(teksti, voikko)
        normi = " ".join(re.findall(r"\w+", " ".join(v.teksti for k in osat for v in k).casefold()))
        tunnus = hashlib.sha256(normi.encode()).hexdigest()
        if tunnus in erä:
            raise ValueError("Sama näyte kahdesti. Mitään ei lisätty.")
        erä[tunnus] = json.dumps({"versio": 6, "sanat": sum(len(v.sanat) for k in osat for v in k),
                                  "arvot": arvot, "piirteet": sorted(set(piirteet))}, ensure_ascii=False)
    with closing(yhteys()) as db, db:
        db.execute("BEGIN IMMEDIATE")
        db.execute("CREATE TABLE IF NOT EXISTS nayte (id INTEGER PRIMARY KEY AUTOINCREMENT, tunnus TEXT UNIQUE, data TEXT)")
        vanhat = {r[0] for r in db.execute("SELECT tunnus FROM nayte")}
        if vanhat.intersection(erä):
            raise ValueError("Näyte on jo profiilissa. Mitään ei lisätty.")
        if len(vanhat) + len(erä) > MAX:
            raise ValueError(f"Profiilissa on jo {len(vanhat)}/10 näytettä. Mitään ei lisätty.")
        db.executemany("INSERT INTO nayte(tunnus,data) VALUES (?,?)", erä.items())
    return len(erä), len(vanhat) + len(erä)


def hae():
    if not KANTA.is_file() or not KANTA.stat().st_size:
        return {}
    with closing(sqlite3.connect(KANTA.as_uri() + "?mode=ro", uri=True)) as db:
        if not db.execute("SELECT 1 FROM sqlite_master WHERE name='nayte'").fetchone():
            return {}
        return {i: json.loads(data) for i, data in db.execute("SELECT id,data FROM nayte ORDER BY id")}


def poista(tunnus):
    if not KANTA.exists():
        if tunnus is not None:
            raise ValueError("Näytettä ei löydy.")
        return
    with closing(yhteys()) as db, db:
        db.execute("PRAGMA secure_delete=ON")
        if tunnus is None:
            db.execute("DROP TABLE IF EXISTS nayte")
        elif not db.execute("DELETE FROM nayte WHERE id=?", (tunnus,)).rowcount:
            raise ValueError("Näytettä ei löydy.")


def nykyiset(naytteet):
    """Versiossa 5 lisätyt näytteet käyttävät eri mittareita. Ne pitää lisätä uudelleen."""
    return {i: d for i, d in naytteet.items() if d.get("versio") == 6}


def yhdista(naytteet):
    """Yleisprofiilin vaihteluväli ja omat näytteet yhdeksi väliksi.

    Oma keskiarvo saa painon n / (n + k). n on näytteiden määrä painotettuna pituudella, ja
    k on mitattu suhde: kirjoittajan sisäinen vaihtelu / kirjoittajien välinen vaihtelu.
    Palauttaa ({mittari: [p5, p25, p50, p75, p95]}, keskimääräinen paino).
    """
    ulos, painot = {}, []
    vakaus = profiilit()["vakaus"]["k"]
    for nimi, q in yleinen()["arvot"].items():
        omat = [(d["arvot"][nimi], min(1, d["sanat"] / TAYSI_NAYTE)) for d in naytteet.values() if nimi in d["arvot"]]
        n = sum(p for _, p in omat)
        if not n:
            ulos[nimi] = q
            continue
        oma = sum(a * p for a, p in omat) / n
        k = vakaus.get(nimi, OLETUS_K)
        w = n / (n + k)
        # Uuden tekstin hajonta: kirjoittajan sisäinen osuus k/(k+1) ja jäljellä oleva epävarmuus kirjoittajasta.
        kerroin = math.sqrt((k + 1 - w) / (k + 1))
        keski = w * oma + (1 - w) * q[2]
        ulos[nimi] = [max(0.0, keski + (x - q[2]) * kerroin) if q[0] >= 0 else keski + (x - q[2]) * kerroin for x in q]
        painot.append(w)
    return ulos, statistics.mean(painot) if painot else 0.0


def epajohdonmukaiset(naytteet):
    """Mittarit, joissa omat näytteet hajoavat laajemmalle kuin 90 % ihmisten teksteistä."""
    ulos = []
    for nimi, q in yleinen()["arvot"].items():
        omat = [d["arvot"][nimi] for d in naytteet.values() if nimi in d["arvot"]]
        if len(omat) >= 2 and max(omat) - min(omat) > q[4] - q[0] > 0:
            ulos.append(nimi)
    return ulos


NAYTA = ("virke, keskipituus", "virke, vaihtelukerroin", "sivulauseita/virke", "sanoja/kappale, mediaani", "passiivi, % persoonamuodoista",
         "1. persoona, % persoonamuodoista", "MATTR50 (perusmuodot)", "perustelu, % virkkeistä", "peräkkäisten virkkeiden yhteiset käsitteet %")


def kuvaa(naytteet):
    if not naytteet:
        return "Ei tyyliprofiilia. Käytössä on yleisprofiili."
    kelpaavat = nykyiset(naytteet)
    rivit = [f"Oma tyyli, {len(naytteet)}/10 näytettä"]
    rivit += [f"#{i} · {d['sanat']} sanaa · {', '.join(d['piirteet'])}".rstrip(" ·") for i, d in naytteet.items()]
    if len(kelpaavat) < len(naytteet):
        rivit.append("Versiossa 5 lisätyt näytteet eivät ole käytössä. Poista ne ja lisää tekstit uudelleen.")
    if not kelpaavat:
        return "\n".join(rivit)
    vali, paino = yhdista(kelpaavat)
    rivit.append(f"Oman tyylin paino keskimäärin {100 * paino:.0f} %, loput yleisprofiilista")
    if len(kelpaavat) < 3 or sum(d["sanat"] for d in kelpaavat.values()) < 900:
        rivit.append("Vähän aineistoa: arvio on epävarma.")
    haja = epajohdonmukaiset(kelpaavat)
    if haja:
        rivit.append(f"Näytteet eroavat toisistaan paljon {len(haja)} mittarissa, esim. {', '.join(haja[:3])}.")
    for nimi in NAYTA:
        omat = [d["arvot"][nimi] for d in kelpaavat.values() if nimi in d["arvot"]]
        if omat and nimi in vali:
            rivit.append(f"{nimi}: oma {statistics.mean(omat):.2f}, odotus {vali[nimi][0]:.2f}–{vali[nimi][4]:.2f}")
    piirteet = Counter(p for d in kelpaavat.values() for p in d["piirteet"])
    if piirteet:
        rivit.append("Piirteet " + ", ".join(f"{p} {k}/{len(kelpaavat)}" for p, k in piirteet.most_common()))
    return "\n".join(rivit)


def yleiskuva():
    d = yleinen()
    v, c = d["arvot"]["virke, keskipituus"], d["arvot"]["virke, vaihtelukerroin"]
    return (f"Yleisprofiili · tekstit ennen {profiilit()['raja']} · tyypillinen teksti [90 % teksteistä]\n"
            f"{d['tekstejä']} tekstiä, virke {v[2]:.1f} [{v[0]:.1f}–{v[4]:.1f}] sanaa, vaihtelu {c[2]:.2f} [{c[0]:.2f}–{c[4]:.2f}]")


def main():
    utf8()
    parser = argparse.ArgumentParser(description=__doc__)
    komennot = parser.add_subparsers(dest="toimi", required=True)
    lisaa_cmd = komennot.add_parser("lisää", aliases=["lisaa"], help="lisää 1–10 omaa tekstiä")
    lisaa_cmd.add_argument("polut", nargs="+")
    lisaa_cmd.add_argument("--piirre", choices=TYYLIT, action="append", default=[])
    lisaa_cmd.add_argument("--ei-voikkoa", action="store_true")
    komennot.add_parser("yleinen", help="näytä yleisprofiili")
    komennot.add_parser("näytä", aliases=["nayta", "listaa"], help="näytä omat näytteet")
    komennot.add_parser("poista", help="poista yksi näyte").add_argument("numero", type=int)
    komennot.add_parser("unohda", aliases=["nollaa"], help="tyhjennä oma profiili")
    tutki_cmd = komennot.add_parser("analysoi", help="sama kuin analyysi.py")
    tutki_cmd.add_argument("teksti")
    from analyysi import lisaa_valinnat, tulosta
    lisaa_valinnat(tutki_cmd)
    args = parser.parse_args()
    try:
        if args.toimi in ("lisää", "lisaa"):
            uusia, kaikkiaan = lisaa(args.polut, args.piirre, not args.ei_voikkoa)
            print(f"Lisätty {uusia}. Profiilissa {kaikkiaan}/10 näytettä.")
        elif args.toimi in ("näytä", "nayta", "listaa"):
            print(kuvaa(hae()))
        elif args.toimi == "yleinen":
            print(yleiskuva())
        elif args.toimi == "poista":
            poista(args.numero)
            print("Näyte poistettu.")
        elif args.toimi in ("unohda", "nollaa"):
            poista(None)
            print("Profiili tyhjennetty.")
        else:
            tulosta(args)
    except (OSError, sqlite3.Error, ValueError, KeyError) as virhe:
        parser.error(str(virhe))


if __name__ == "__main__":
    main()
