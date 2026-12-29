"""A. Virkerytmi: pituudet, peräkkäiserot, lauserakenne, aloitukset ja välimerkit."""
import re
from statistics import mean, median, pstdev

ALISTUS = re.compile(r"\b(?:että|ettei\w*|jotta|jottei\w*|koska|kun|jos|jollei\w*|ellei\w*|vaikka|kunnes|mikäli|joka|jonka|jota|jossa|josta|johon|jolla|"
                     r"jolta|jolle|jona|joksi|jotka|joiden|joita|joissa|joista|joihin|joilla|joilta|joille|joina)\b", re.I)
RINNASTUS = re.compile(r"(?:,\s+(?:ja|mutta|vaan|sillä|joten|eli|tai)|;)\s", re.I)
MERKIT = {"pilkkuja": ",", "puolipisteitä": ";", "kaksoispisteitä": r":(?=\s)", "ajatusviivoja": r"(?<=\s)[–—](?=\s)",
          "sulkeita": r"\(", "kysymysmerkkejä": r"\?", "huutomerkkejä": "!"}


def osuus(arvot, ehto):
    return 100 * sum(map(ehto, arvot)) / len(arvot)


def pituudet(osat):
    return [len(v.sanat) for k in osat for v in k]


def mittaa(osat, rajat=(5, 21)):
    vv = [v for k in osat for v in k]
    pit = pituudet(osat)
    n = sum(pit)
    ka = mean(pit)
    lyhyt, pitka = rajat
    teksti = " ".join(v.teksti for v in vv)
    ulos = {
        "virke, keskipituus": ka,
        "virke, mediaani": median(pit),
        "sivulauseita/virke": len(ALISTUS.findall(teksti)) / len(vv),
        "rinnastuksia/virke": len(RINNASTUS.findall(teksti)) / len(vv),
        **{f"{nimi}/100 sanaa": 100 * len(re.findall(rx, teksti)) / n for nimi, rx in MERKIT.items()},
    }
    if len(pit) >= 6:
        ulos |= {
            "virke, hajonta": pstdev(pit),
            "virke, vaihtelukerroin": pstdev(pit) / ka,
            "virke, peräkkäisero": mean(abs(a - b) for a, b in zip(pit, pit[1:])) / ka,
            "lyhyitä virkkeitä %": osuus(pit, lambda x: x <= lyhyt),
            "pitkiä virkkeitä %": osuus(pit, lambda x: x >= pitka),
            "eri aloitussanoja %": 100 * len({v.sanat[0].lower() for v in vv}) / len(vv),
        }
        ulos["virke, p10"], ulos["virke, p90"] = prosenttipiste(pit, .1), prosenttipiste(pit, .9)
    kpl = [mean(len(v.sanat) for v in k) for k in osat if len(k) >= 2]
    if len(kpl) >= 4:
        ulos["rytmin vaihtelu kappaleittain"] = pstdev(kpl) / mean(kpl)
    if vv[0].muodot:
        lauseita = sum(m.finiittinen for v in vv for m in v.muodot)
        ulos["sanoja/lause"] = n / max(1, lauseita)
    return ulos


def prosenttipiste(arvot, p):
    a = sorted(arvot)
    i = p * (len(a) - 1)
    ala = int(i)
    return a[ala] + (a[min(ala + 1, len(a) - 1)] - a[ala]) * (i - ala)


def loydokset(osat):
    """Kolme samaa aloitusta peräkkäin: (rivi, kappale, tunnus, selitys, lainaus)."""
    vv = [v for k in osat for v in k]
    ulos = []
    i = 0
    while i < len(vv):
        j = i
        while j < len(vv) and vv[j].sanat[0].lower() == vv[i].sanat[0].lower():
            j += 1
        if j - i >= 3:
            ulos.append((vv[i].rivi, vv[i].kappale, "52", f"{j - i} peräkkäistä virkettä alkaa samalla sanalla", vv[i].sanat[0]))
        i = j
    return ulos
