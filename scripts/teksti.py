"""Jaa markdown-teksti kappaleisiin, virkkeisiin ja sanoihin. Muut moduulit käyttävät tätä."""
import re
from dataclasses import dataclass, field
from functools import cached_property

from morfologia import KONJUNKTIOT, PARTIKKELIT
from tarkista import proosarivit

SANA = re.compile(r"[^\W\d_]+(?:[-’'][^\W\d_]+)*", re.UNICODE)
RAJA = re.compile(r"\s*(?:#{1,6}\s|>|\||[-+*•]\s|\d+[.)]\s|---+$|\[\^\w+\]:)")
KATKO = re.compile(r"[.!?…]+[”\"’')\]]*\s+(?=[”\"’'(\[–-]?\s?[A-ZÅÄÖŠŽ0-9])")
LYHENNE = re.compile(
    r"(?:^|[\s(”\"])(?:esim|mm|ks|vrt|n|s|ns|nk|klo|nro|prof|tri|dos|toim|ts|engl|ruots|lat|ed|ko|em|vt|puh|os|par|kpl|"
    r"milj|mrd|ent|Dr|Mr|Mrs|St|al|[A-ZÅÄÖ]|\d{1,2})\.$")

OHITA = {"konjunktio", "pronomini", "adverbi", "numeraali"}
TYHJAT = set("""olla ei voida pitää saada tulla tehdä antaa ottaa käyttää joutua alkaa asia mukainen yksi toinen moni suuri uusi hyvä
    eri oma koko tapa osa aika vuosi ihminen käydä mennä sanoa näkyä tuoda jäädä haluta tarvita kuulua""".split())


@dataclass
class Virke:
    teksti: str
    rivi: int
    kappale: int
    muodot: list = field(default_factory=list)

    @cached_property
    def sanat(self):
        return SANA.findall(self.teksti)

    @cached_property
    def sisalto(self):
        """Sisältösanojen perusmuodot. Ilman Voikkoa käytetään sanan alkua."""
        if self.muodot:
            return [m.lemma for m in self.muodot if m.luokka not in OHITA and m.lemma not in TYHJAT and len(m.lemma) > 2]
        return [s.lower()[:6] for s in self.sanat if len(s) > 4 and s.lower() not in KONJUNKTIOT | PARTIKKELIT]


def kappaleet(teksti):
    """[(rivinumero, kappaleen teksti)] ilman otsikoita, luetteloita, lainauslohkoja, taulukoita ja koodia."""
    rivit = list(proosarivit(teksti))
    # Ilman tyhjiä rivejä jokainen pisteeseen päättyvä rivi on oma kappaleensa.
    tyhjia = any(not r.strip() for _, r in rivit[1:-1])
    osat = []
    edellinen = -1
    for nro, rivi in rivit:
        if not rivi.strip() or RAJA.match(rivi):
            continue
        if nro != edellinen + 1 or not tyhjia and re.search(r"[.!?…][”\")]?\s*$", osat[-1][1][-1]):
            osat.append((nro, []))
        osat[-1][1].append(rivi.strip())
        edellinen = nro
    return [(n, " ".join(r)) for n, r in osat if SANA.search(" ".join(r))]


def lauseet(kappale):
    """Kappaleen virkkeet. Lyhenteet, nimikirjaimet ja järjestysluvut eivät katkaise virkettä."""
    ulos, alku = [], 0
    for m in KATKO.finditer(kappale):
        if kappale[m.start()] == "." and LYHENNE.search(kappale[alku:m.start() + 1]):
            continue
        ulos.append(kappale[alku:m.end()].strip())
        alku = m.end()
    ulos.append(kappale[alku:].strip())
    return [v for v in ulos if SANA.search(v)]


def jasenna(teksti, jasennin=None):
    """Lista kappaleita, joista kukin on lista Virke-olioita."""
    osat = [[Virke(v, nro, i) for v in lauseet(k)] for i, (nro, k) in enumerate(kappaleet(teksti), 1)]
    if jasennin:
        for k in osat:
            for v in k:
                v.muodot = [jasennin(s, i == 0) for i, s in enumerate(v.sanat)]
    return osat
