"""Tulosta oikean ihmistekstin runko: kappaleet ja jokaisen virkkeen sanat, nimet, luvut ja jatkuvuus.

    python3 -I runko.py 170 [--siemen 3]

Rungot ovat pelkkiä lukuja teksteistä, jotka on tallennettu ennen vuotta 2023 (aineisto/koosta.py rungot).
"""
import argparse
import json
import random
import sys
from pathlib import Path

RUNGOT = Path(__file__).resolve().parents[1] / "references" / "rungot.json"
LAHIMMAT = 25


def pituus(runko):
    return sum(v[0] for k in runko for v in k)


def valitse(sanoja, siemen=None):
    rungot = json.loads(RUNGOT.read_text(encoding="utf-8"))
    return random.Random(siemen).choice(sorted(rungot, key=lambda r: abs(pituus(r) - sanoja))[:LAHIMMAT])


def virke(v):
    sanoja, nimia, lukuja, jatkaa = v
    return ("> " if jatkaa else "") + str(sanoja) + (f" n{nimia}" if nimia else "") + (f" l{lukuja}" if lukuja else "")


def kuvaa(runko):
    rivit = [f"Runko: {pituus(runko)} sanaa, {len(runko)} kappaletta. Virke = sanoja, n = nimiä, l = lukuja, > = jatkaa edellisen virkkeen asiaa"]
    rivit += [f"K{i} ({pituus([k])} sanaa): " + " | ".join(map(virke, k)) for i, k in enumerate(runko, 1)]
    return "\n".join(rivit)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("sanoja", type=int, help="uuden tekstin pituus")
    parser.add_argument("--siemen", type=int, help="sama luku antaa saman rungon")
    args = parser.parse_args()
    print(kuvaa(valitse(args.sanoja, args.siemen)))


if __name__ == "__main__":
    main()
