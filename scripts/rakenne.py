"""D. Kappalerakenne: pituudet, aloitukset, lopetukset ja toistuvat rakennemallit."""
from collections import defaultdict
from statistics import mean, median, pstdev

from argumentti import roolit


def mittaa(osat):
    pit = [sum(len(v.sanat) for v in k) for k in osat]
    ulos = {"sanoja/kappale, mediaani": median(pit), "virkkeitä/kappale": mean(len(k) for k in osat)}
    if len(osat) >= 4:
        ulos["kappalepituuden vaihtelu"] = pstdev(pit) / mean(pit)
        ulos["yhden virkkeen kappaleita %"] = 100 * sum(len(k) == 1 for k in osat) / len(osat)
        ulos["eri kappalealkuja %"] = 100 * len({k[0].sanat[0].lower() for k in osat}) / len(osat)
    return ulos


def ensisijainen(virke):
    return next((r for r in roolit(virke) if r in ("yhteenveto", "päätelmä", "esimerkki", "vastaväite", "perustelu", "seuraus", "väite")), "·")


def loydokset(osat):
    ulos = []
    alut, sarjat, loput, kaava = defaultdict(list), defaultdict(list), [], []
    for k in osat:
        nro, rivi = k[0].kappale, k[0].rivi
        sarja = tuple(ensisijainen(v) for v in k)
        if len(k[0].sanat) >= 3:
            alut[tuple(s.lower() for s in k[0].sanat[:3])].append((nro, rivi))
        if len(k) >= 2 and any(r != "·" for r in sarja):
            sarjat[sarja].append((nro, rivi))
        if len(k) >= 2 and sarja[-1] in ("yhteenveto", "päätelmä"):
            loput.append((nro, rivi))
            if "esimerkki" in sarja[1:-1]:
                kaava.append((nro, rivi))

    def lisaa(kohdat, tunnus, selitys):
        ulos.append((kohdat[0][1], kohdat[0][0], tunnus, f"{selitys}: K{', K'.join(str(n) for n, _ in kohdat)}", ""))

    for ryhma, nimi in ((alut, "sama alku"), (sarjat, "sama tehtäväjärjestys")):
        for kohdat in ryhma.values():
            if len(kohdat) >= 3:
                lisaa(kohdat, "52", nimi)
    if len(kaava) >= 2:
        lisaa(kaava, "52", "väite → selitys → esimerkki → yhteenveto toistuu")
    # Raja: oletus, ei mitattu.
    if len(loput) >= 3 and len(loput) / len(osat) > 0.4:
        lisaa(loput, "53", "kappale päättyy yhteenvetoon tai päätelmään")
    return ulos
