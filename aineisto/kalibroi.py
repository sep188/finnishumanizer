"""Mittaa testiosalla, kuinka usein analyysi huomauttaa ihmisen kirjoittamasta tekstistä, ja vertaa sitä tekoälyteksteihin.

    python aineisto/kalibroi.py TYÖKANSIO TEKOÄLYTEKSTIEN_KANSIO
"""
import json
import random
import sys
from collections import Counter, defaultdict
from multiprocessing import Pool
from pathlib import Path
from statistics import mean, median

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "aineisto"))
import tarkista  # noqa: E402
from analyysi import analysoi_teksti, loydokset, poikkeamat  # noqa: E402
from koosta import LAJI, lue, testiosa  # noqa: E402
from profiili import yleinen  # noqa: E402

PER_LAJI = 120


def yksi(x):
    ryhma, laji, teksti = x
    osat, arvot = analysoi_teksti(teksti)
    vali = yleinen()["arvot"]
    return {"ryhmä": ryhma, "laji": laji, "sanat": sum(len(v.sanat) for k in osat for v in k), "arvot": arvot,
            "poikkeamat": [p[1] for p in poikkeamat(arvot, vali)], "löydökset": Counter(f"#{x[2]} {x[3]}" for x in loydokset(osat)),
            "kaavat": Counter(f"{o[1]} #{o[2]} {o[3]}" for o in tarkista.tarkista(teksti)[0])}


def auc(a, b):
    """Todennäköisyys, että satunnainen a on suurempi kuin satunnainen b."""
    kaikki = sorted([(x, 1) for x in a] + [(x, 0) for x in b])
    summa, i = 0.0, 0
    while i < len(kaikki):
        j = i
        while j < len(kaikki) and kaikki[j][0] == kaikki[i][0]:
            j += 1
        summa += sum(k for _, k in kaikki[i:j]) * (i + j + 1) / 2
        i = j
    return (summa - len(a) * (len(a) + 1) / 2) / (len(a) * len(b))


def main(kansio, tekoaly):
    rnd = random.Random(6)
    lajit = defaultdict(list)
    for d in lue(f"{kansio}/puhdas.jsonl"):
        if testiosa(d):
            lajit[LAJI[d["laji"]]].append(d["t"])
    tyot = [("ihminen", laji, t) for laji, tt in sorted(lajit.items()) for t in rnd.sample(tt, min(PER_LAJI, len(tt)))]
    tyot += [("tekoäly", "yleinen", p.read_text(encoding="utf-8")) for p in sorted(Path(tekoaly).iterdir()) if p.is_file()]
    with Pool(6) as pool:
        tulos = pool.map(yksi, tyot, 10)
    ihmiset = [r for r in tulos if r["ryhmä"] == "ihminen"]
    koneet = [r for r in tulos if r["ryhmä"] == "tekoäly" and r["sanat"] >= 100]
    print("Poikkeamia tekstiä kohti (ihminen, yleisprofiili):")
    for a, b in ((100, 200), (200, 400), (400, 800), (800, 99999)):
        rr = [r for r in ihmiset if a <= r["sanat"] < b]
        if rr:
            print(f"  {a}–{b} sanaa: n {len(rr)}, mediaani {median(len(r['poikkeamat']) for r in rr)}, keskiarvo {mean(len(r['poikkeamat']) for r in rr):.1f}, yli 6: {mean(len(r['poikkeamat']) > 6 for r in rr):.0%}")
    print("Yleisimmät poikkeamat:", Counter(p for r in ihmiset for p in r["poikkeamat"]).most_common(6))
    print(f"\nLöydöksiä 1 000 sanaa kohti, ihminen {len(ihmiset)} ja tekoäly {len(koneet)} tekstiä (AUC 0,5 = ei eroa):")
    si, sk = sum(r["sanat"] for r in ihmiset), sum(r["sanat"] for r in koneet)
    for avain in ("löydökset", "kaavat"):
        ci, ck = sum((r[avain] for r in ihmiset), Counter()), sum((r[avain] for r in koneet), Counter())
        for nimi in sorted(ci | ck, key=lambda n: -ci[n]):
            print(f"  {1000 * ci[nimi] / si:5.2f} {1000 * ck[nimi] / sk:5.2f}  {nimi[:75]}")
    mitat = []
    for nimi in {k for r in ihmiset for k in r["arvot"]}:
        a, b = [r["arvot"][nimi] for r in koneet if nimi in r["arvot"]], [r["arvot"][nimi] for r in ihmiset if nimi in r["arvot"]]
        if len(a) > 30 and len(b) > 30:
            mitat.append((auc(a, b), nimi, median(a), median(b)))
    print("\nSuurimmat erot, tekoäly vs. ihminen (AUC, mediaanit). Lajit eivät vastaa toisiaan, joten tämä on vain suuntaa antava:")
    for x, nimi, a, b in sorted(mitat, key=lambda m: -abs(m[0] - .5))[:16]:
        print(f"  {x:.2f} {nimi}: {a:.3g} vs. {b:.3g}")
    Path(kansio, "kalibrointi.json").write_text(json.dumps(tulos, ensure_ascii=False), encoding="utf-8")


if __name__ == "__main__":
    main(*sys.argv[1:3])
