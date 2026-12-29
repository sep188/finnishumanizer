"""Tekstin koko paikallinen analyysi yhtenä tiiviinä raporttina kielimallille.

    python3 -I analyysi.py teksti.md [--ilman | --yleinen] [--kaikki]
    python3 -I analyysi.py --vertaa alkuperainen.md muokattu.md
    python3 -I analyysi.py --ohje 27 52 K2
"""
import argparse
import hashlib
import json
import re
import sqlite3
import sys
from pathlib import Path

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent))

import argumentti
import juoni
import koheesio
import rakenne
import rytmi
import sanasto
import tarkista
from profiili import analysoi_teksti, hae, nykyiset, yhdista, yleinen

REFERENSSIT = Path(__file__).resolve().parents[1] / "references"
VALIMUISTI = Path.home() / ".cache" / "finnishumanizer"
MUISTISSA = 40
POIKKEAMIA = 6
LOYDOKSIA = 14
# Vain mittarit, joista seuraa jokin lukijalle hyödyllinen tarkistus. (liian vähän, liian paljon)
VIHJEET = {
    "virke, keskipituus": ("tekstissä on lyhyitä virkkeitä: katkeaako ajatus?", "virkkeet ovat pitkiä: löytyykö pääasia?"),
    "virke, vaihtelukerroin": ("virkkeet ovat samanmittaisia: kuuntele rytmi", None),
    "virke, peräkkäisero": ("peräkkäiset virkkeet ovat samanmittaisia", None),
    "pitkiä virkkeitä %": (None, "paljon pitkiä virkkeitä"),
    "lyhyitä virkkeitä %": (None, "paljon lyhyitä virkkeitä: tehokeino vai tarve?"),
    "eri aloitussanoja %": ("virkkeet alkavat samoilla sanoilla", None),
    "sivulauseita/virke": ("vähän sivulauseita: näkyvätkö perustelut ja ehdot?", "paljon sivulauseita: ketjuuntuvatko ne?"),
    "kaksoispisteitä/100 sanaa": (None, "paljon kaksoispisteitä (45)"),
    "ajatusviivoja/100 sanaa": (None, "paljon ajatusviivoja (K1)"),
    "huutomerkkejä/100 sanaa": (None, "paljon huutomerkkejä"),
    "kysymysmerkkejä/100 sanaa": (None, "paljon kysymyksiä: vastataanko niihin?"),
    "substantiivi %": (None, "substantiivipainotteinen (48)"),
    "adjektiivi %": (None, "paljon adjektiiveja (7, 48)"),
    "partisiippi %": (None, "paljon partisiippeja (6)"),
    "genetiivi, % sijoista": (None, "paljon genetiivejä (6)"),
    "passiivi, % persoonamuodoista": (None, "paljon passiivia: kuka tekee? (1)"),
    "lauseenvastikkeita/100 sanaa": (None, "paljon lauseenvastikkeita (28)"),
    "minen-muotoja/100 sanaa": (None, "paljon minen-muotoja (2, 51)"),
    "abstrakteja substantiiveja/100 sanaa": (None, "paljon abstrakteja substantiiveja (2, 59)"),
    "tämä/se-viittauksia/100 sanaa": ("vähän tämä- ja se-viittauksia (46): kytkeytyvätkö virkkeet?", None),
    "MATTR50 (perusmuodot)": ("samat sanat toistuvat tiheästi", "sanat vaihtuvat tiheästi: synonyymikiertoa? (27)"),
    "kappalepituuden vaihtelu": ("kappaleet ovat samanmittaisia (52)", None),
    "yhden virkkeen kappaleita %": (None, "paljon yhden virkkeen kappaleita"),
    "perustelu, % virkkeistä": ("vähän perusteluja (54)", None),
    "yleistys, % virkkeistä": (None, "paljon yleistyksiä (54)"),
    "varaus, % virkkeistä": (None, "paljon varauksia (22)"),
    "päätelmä, % virkkeistä": (None, "paljon päätelmäsanoja (57)"),
    "oma, % virkkeistä": ("kirjoittaja ei näy tekstissä (63)", None),
    "peräkkäisten virkkeiden yhteiset käsitteet %": (None, "peräkkäiset virkkeet toistavat samoja käsitteitä (61)"),
    "uusia käsitteitä kappaleessa %": ("kappaleet tuovat vähän uutta (61)", "kappaleet liittyvät heikosti toisiinsa (60)"),
    "nimiä ja lukuja/100 sanaa": ("vähän nimiä ja lukuja: onko sisältö yleisluontoista? (59)", None),
    "virkkeitä, joissa vain abstraktia %": (None, "monessa virkkeessä on vain abstraktia (59)"),
}


def poikkeamat(arvot, vali):
    """Mittarit, jotka jäävät 90 prosentin välin ulkopuolelle, suurin ensin."""
    ulos = []
    for nimi, vihje in VIHJEET.items():
        if nimi not in arvot or nimi not in vali:
            continue
        p5, p25, p50, p75, p95 = vali[nimi]
        x = arvot[nimi]
        puoli = 0 if x < p5 else 1 if x > p95 else None
        if puoli is not None and vihje[puoli]:
            leveys = (p50 - p5 if puoli == 0 else p95 - p50) or 1
            ulos.append((abs(x - p50) / leveys, nimi, x, p5, p95, vihje[puoli]))
    return sorted(ulos, reverse=True)


def loydokset(osat):
    kaikki = argumentti.loydokset(osat) + koheesio.loydokset(osat) + rakenne.loydokset(osat) + rytmi.loydokset(osat) + sanasto.loydokset(osat)
    ulos, nahdyt = [], set()
    for x in sorted(kaikki):
        if (x[0], x[2], x[4]) not in nahdyt:
            nahdyt.add((x[0], x[2], x[4]))
            ulos.append(x)
    return ulos


def lyhenna(s, n=70):
    return s if len(s) <= n else s[:n].rsplit(" ", 1)[0] + "…"


def tarkistukset(teksti):
    """tarkista.py:n osumat riveiksi."""
    osumat = tarkista.tarkista(teksti)[0]
    ryhmat = {}
    for nro, vahvuus, k, nimi, osuma, vihje in osumat:
        ryhmat.setdefault(("H" if k in tarkista.KIELENHUOLTO else vahvuus[0], k, nimi, vihje), []).append(f"r{nro} ”{lyhenna(osuma.strip(), 40)}”")
    ulos = []
    for ryhma, otsikko in (("K", "Kirjoitusasu, korjaa"), ("A", "Vahvat kaavat, korjaa"), ("B", "Heikot kaavat, harkitse"),
                            ("H", "Kielenhuolto, korjaa jos virke paranee")):
        rivit = [f"  {k if k[0] == 'K' else '#' + k} {nimi}: {', '.join(o[:4])}{f' (+{len(o) - 4})' if len(o) > 4 else ''} → {vihje}"
                 for (r, k, nimi, vihje), o in ryhmat.items() if r == ryhma]
        if rivit:
            ulos += [otsikko + ":"] + rivit
    signaalit = tarkista.profiili(teksti)
    if signaalit:
        osuneet = [f"#{r[0]} {r[1]} {arvo:.2f}" for r, arvo, _e, yli in signaalit if yli]
        if len(osuneet) >= 4:
            ulos.append(f"Mallimaisia signaaleja {len(osuneet)}/9 (ei todiste tekijästä): " + "; ".join(osuneet))
    return ulos


def raportti(teksti, profiili="oma", voikko=True, kaikki=False):
    osat, arvot = analysoi_teksti(teksti, voikko)
    n = sum(len(v.sanat) for k in osat for v in k)
    ulos = [f"Teksti: {n} sanaa, {sum(map(len, osat))} virkettä, {len(osat)} kappaletta"]
    if not any(v.muodot for k in osat for v in k):
        ulos.append("Voikko tai suomen sanasto puuttuu: sanasto- ja sijamittarit jäivät laskematta.")
    if profiili != "ilman":
        omat = nykyiset(hae()) if profiili == "oma" else {}
        vali, paino = yhdista(omat) if omat else (yleinen()["arvot"], 0)
        lahde = f"yleisprofiili, {yleinen()['tekstejä']} tekstiä"
        if omat:
            lahde = f"{len(omat)} omaa näytettä (paino {100 * paino:.0f} %) + {lahde}"
            piirteet = sorted({p for d in omat.values() for p in d["piirteet"]})
            if piirteet:
                lahde += f" · piirteet: {', '.join(piirteet)}"
        ulos.append(f"Profiili: {lahde}")
        poikkeavat = poikkeamat(arvot, vali)
        if n < 120:
            ulos.append("Lyhyt teksti: mittareita ei verrata profiiliin.")
        elif poikkeavat:
            ulos.append("Poikkeaa 90 prosentista ihmisten tekstejä (vihje, ei virhe):")
            ulos += [f"  {nimi} {x:.3g} [{a:.3g}–{b:.3g}] {vihje}" for _, nimi, x, a, b, vihje in (poikkeavat if kaikki else poikkeavat[:POIKKEAMIA])]
        else:
            ulos.append("Mittarit ovat tavallisella alueella.")
        if kaikki:
            ulos += ["Kaikki mittarit (arvo, profiilin mediaani):"] + [f"  {k} {v:.3g} ({vali[k][2]:.3g})" if k in vali else f"  {k} {v:.3g}" for k, v in arvot.items()]
    loydot = loydokset(osat)
    if loydot:
        ulos.append("Tarkista kohdat:")
        nayta = loydot if kaikki else loydot[:LOYDOKSIA]
        ulos += [f"  r{r} {f'K{k} ' if k else ''}#{t} {s}" + (f" ”{lyhenna(q)}”" if q else "") for r, k, t, s, q in nayta]
        if len(loydot) > len(nayta):
            ulos.append(f"  … ja {len(loydot) - len(nayta)} muuta (--kaikki)")
    ulos += juoni.raportti(osat)
    ulos += tarkistukset(teksti)
    ulos += ["Kartta (tehtävät sanavihjeistä, · = ei vihjettä):"] + ["  " + r for r in argumentti.kartta(osat, 30 if kaikki else 12)]
    return "\n".join(ulos)


def muutokset(alku, loppu):
    """Virketason erot: säilyneet, muuttuneet ja mekaanisesti epäilyttävät muutokset."""
    import difflib
    a = [v.teksti for k in analysoi_teksti(alku, False)[0] for v in k]
    b = [v.teksti for k in analysoi_teksti(loppu, False)[0] for v in k]
    ulos, epaillyt, muuttuneita, poistettuja = [], [], 0, 0
    for tyyppi, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if tyyppi == "equal":
            continue
        vanha, uusi = " ".join(a[i1:i2]), " ".join(b[j1:j2])
        muuttuneita += i2 - i1
        poistettuja += tyyppi == "delete" and i2 - i1
        n, m = len(vanha.split()), len(uusi.split())
        syyt = []
        if tyyppi == "replace" and m > 1.25 * n + 2:
            syyt.append(f"piteni {n} → {m} sanaa")
        if tyyppi == "insert":
            syyt.append("lisätty virke")
        uudet = {(x[2], x[3]) for x in tarkista.tarkista(uusi)[0] if x[1][0] in "KA"} - {(x[2], x[3]) for x in tarkista.tarkista(vanha)[0]}
        syyt += [f"uusi osuma {k} {nimi}" for k, nimi in sorted(uudet)]
        for nimi, rx in tarkista.LASKURIT:
            if tyyppi == "replace" and len(rx.findall(vanha)) != len(rx.findall(uusi)):
                syyt.append(f"{nimi} {len(rx.findall(vanha))} → {len(rx.findall(uusi))}")
        if syyt:
            epaillyt.append(f"  {'; '.join(syyt)}: ”{lyhenna(vanha, 90)}” → ”{lyhenna(uusi, 90)}”")
    ulos.append(f"Virkkeitä {len(a)} → {len(b)}, ennallaan {len(a) - muuttuneita}, muutettu {muuttuneita - poistettuja}, poistettu {poistettuja}. "
                f"Sanoja {len(alku.split())} → {len(loppu.split())}.")
    if epaillyt:
        ulos += ["Harkitse palauttamista, jos uusi ei ole selvästi parempi:"] + epaillyt[:12]
    return ulos


def vertailu(alku, loppu):
    if alku == loppu:
        return "Teksti on täysin ennallaan."
    ulos = [tarkista.vertailuraportti(alku, loppu), *muutokset(alku, loppu)]
    kierratetyt = juoni.kierratetyt(analysoi_teksti(alku)[0], analysoi_teksti(loppu)[0])
    if kierratetyt:
        ulos.append("Yleispuhetta alkuperäisestä (poista tai korvaa tarkalla asialla, jos kirjoitit tekstin uudelleen):")
        ulos += [f"  r{v.rivi} ”{lyhenna(v.teksti, 90)}”" for v in kierratetyt]
    jaljella = [x for x in tarkista.tarkista(loppu)[0] if x[1][0] in "KA"]
    if jaljella:
        ulos.append("Jäljellä olevat K- ja A-osumat: " + ", ".join(f"r{x[0]} {x[2]} ”{lyhenna(x[4].strip(), 30)}”" for x in jaljella[:8]))
    return "\n".join(ulos)


def ohjeet(tunnukset):
    """Vain pyydetyt kohdat sääntötiedostoista."""
    osat = {}
    for tiedosto in ("patterns.md", "kielenhuolto.md", "rakenne.md", "kirjoitusasu.md"):
        teksti = (REFERENSSIT / tiedosto).read_text(encoding="utf-8")
        for m in re.finditer(r"^#{2,3} (K?\d+)\.? .*?(?=^#{1,3} |^---$|\Z)", teksti, re.M | re.S):
            osat[m[1]] = m[0].strip()
    tuntemattomat = [t for t in tunnukset if t.lstrip("#").upper() not in osat]
    if tuntemattomat:
        raise ValueError(f"Tuntematon ohje: {', '.join(tuntemattomat)}")
    return "\n\n".join(osat[t.lstrip("#").upper()] for t in dict.fromkeys(tunnukset))


def valimuistista(avain, laske):
    """Raportti sisältää lainauksia tekstistä, joten välimuisti on vain käyttäjän luettavissa ja pieni."""
    polku = VALIMUISTI / f"{avain}.txt"
    try:
        return polku.read_text(encoding="utf-8")
    except OSError:
        tulos = laske()
    try:
        VALIMUISTI.mkdir(mode=0o700, parents=True, exist_ok=True)
        polku.touch(mode=0o600)
        polku.write_text(tulos, encoding="utf-8")
        for vanha in sorted(VALIMUISTI.glob("*.txt"), key=lambda p: p.stat().st_mtime)[:-MUISTISSA]:
            vanha.unlink(missing_ok=True)
    except OSError:
        pass
    return tulos


def koodin_tiiviste():
    h = hashlib.sha256()
    for p in sorted([*Path(__file__).resolve().parent.glob("*.py"), *REFERENSSIT.glob("*.json")]):
        h.update(p.read_bytes())
    return h.hexdigest()


def lisaa_valinnat(parser):
    valinta = parser.add_mutually_exclusive_group()
    valinta.add_argument("--ilman", action="store_true", help="älä vertaa mihinkään profiiliin")
    valinta.add_argument("--yleinen", action="store_true", help="ohita oma profiili")
    parser.add_argument("--ei-voikkoa", action="store_true")
    parser.add_argument("--kaikki", action="store_true", help="kaikki mittarit ja löydökset")


def tulosta(args):
    teksti = tarkista.lue(args.teksti)
    profiili = "ilman" if args.ilman else "yleinen" if args.yleinen else "oma"
    omat = hae() if profiili == "oma" else {}
    from morfologia import jasennin
    avain = hashlib.sha256(json.dumps([koodin_tiiviste(), teksti, profiili, omat, args.ei_voikkoa, args.kaikki, jasennin(not args.ei_voikkoa) is None],
                                      ensure_ascii=False).encode()).hexdigest()
    print(valimuistista(avain, lambda: raportti(teksti, profiili, not args.ei_voikkoa, args.kaikki)))


def main():
    tarkista.utf8()
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("teksti", nargs="?")
    parser.add_argument("--vertaa", nargs=2, metavar=("ALKU", "LOPPU"))
    parser.add_argument("--ohje", nargs="+", metavar="NRO")
    lisaa_valinnat(parser)
    args = parser.parse_args()
    try:
        if args.vertaa:
            print(vertailu(*map(tarkista.lue, args.vertaa)))
        elif args.ohje:
            print(ohjeet(args.ohje))
        elif args.teksti:
            tulosta(args)
        else:
            parser.error("anna teksti, --vertaa tai --ohje")
    except (OSError, UnicodeDecodeError, sqlite3.Error, ValueError) as virhe:
        parser.error(str(virhe))


if __name__ == "__main__":
    main()
