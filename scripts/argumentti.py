"""B. Argumentaatio: virkkeiden tehtävät sanavihjeistä, argumentaatiokartta ja tarkistettavat kohdat.

Vihjeet eivät ymmärrä sisältöä. Ne kertovat, mistä kohdasta kielimallin tai ihmisen kannattaa lukea tarkasti.
"""
import re
from collections import Counter

from tarkista import VIITE

I = re.IGNORECASE
ROOLIT = [(nimi, re.compile(rx, I)) for nimi, rx in [
    ("yhteenveto", r"^(?:lopuksi|yhteenvetona|kaiken kaikkiaan|kokonaisuutena|kaiken tämän perusteella|loppujen lopuksi)\b|\bvoidaan (?:siis )?todeta\b"),
    ("päätelmä", r"\b(?:siis|siten|näin ollen|tästä syystä|tämän (?:vuoksi|takia|perusteella)|siksi|voidaan päätellä|johtopäätö\w+|tästä seuraa)\b(?! että)"),
    ("esimerkki", r"\b(?:esimerkiksi|vaikkapa|esimerkki\w*|esimerkkinä|muun muassa)\b"),
    ("vastaväite", r"\b(?:toisaalta|on totta, että|myönnettävä|kriitik\w+|vastustaj\w+|joku voi|voidaan väittää|vastaväit\w+|vasta-argument\w+|"
                   r"päinvastoin|sen sijaan)\b"),
    ("perustelu", r"\b(?:koska|siksi että|sen vuoksi, että|syynä|peruste\w*|johtuu|johtuvat)\b|, sillä\b|^sillä (?!välin|aikaa|tavalla|hetkellä)"),
    ("seuraus", r"\b(?:joten|seurau\w+|johta(?:a|vat|nut|neet)|aiheut\w+|minkä (?:vuoksi|takia)|ansiosta)\b"),
]]
VARAUS = re.compile(r"\b(?:ehkä|saatta\w+|voi olla|voisi\w*|mahdollisesti|todennäköi\w+|luultavasti|ilmeisesti|tiettävästi|osittain|"
                    r"kenties|jossain määrin|näyttäisi|vaikuttaisi|ei ole varmaa)\b", I)
YLEISTYS = re.compile(r"\b(?:kaikki tietävät|kaikki (?:ihmiset|nuoret|lapset|naiset|miehet|vanhemmat|opiskelijat|suomalaiset)|jokainen (?:meistä|ihminen|tietää)|kukaan ei|ei kukaan|ei koskaan|aina on|on aina|"
                      r"kaikkialla|väistämättä|kiistat(?:on|ta)|itsestään selvää|on selvää|epäilemättä|poikkeuksetta|mikään ei)\b", I)
ARVIO = re.compile(r"\b(?:paras|parhai\w+|tärkein|tärkeintä|tehokkain|suurin|merkittävin|välttämätön\w*|on tärkeää|on (?:syytä|pakko)|pitäisi|"
                   r"täytyy|tulisi|kannattaa|ei pidä|on väärin|on oikein|ansaitsee)\b", I)
LAHDE = re.compile(r"\b(?:[A-ZÅÄÖ][\w-]+(?:n|in|en) mukaan|tutkimu\w+ mukaan|(?:kirjoittaa|toteaa|väittää|esittää|raportoi|havaitsi\w*)\b)")
EPAMAARAINEN = re.compile(r"\b(?:tutkimukset (?:osoittavat|kertovat|ovat osoittaneet)|tutkimusten mukaan|asiantuntijoiden mukaan|"
                          r"tutkitusti|monet asiantuntijat)\b", I)
OMA = re.compile(r"\b(?:minusta|mielestäni|mielestämme|minä|minun|minua|minulle|minulla|uskon|väitän|olen|itselleni|omasta mielestäni|"
                 r"koen|luulen|epäilen|toivon|ihmettelen|haluan)\b", I)


def roolit(virke):
    """Virkkeen tehtävät vihjeiden perusteella, ensisijainen ensin."""
    t = virke.teksti
    ulos = [nimi for nimi, rx in ROOLIT if rx.search(t)]
    if YLEISTYS.search(t):
        ulos.append("yleistys")
    if VARAUS.search(t):
        ulos.append("varaus")
    if VIITE.search(t) or LAHDE.search(t):
        ulos.append("lähde")
    if OMA.search(t):
        ulos.append("oma")
    if ARVIO.search(t):
        ulos.append("väite")
    if re.search(r"\d", t):
        ulos.append("luku")
    return ulos


def mittaa(osat):
    kaikki = [roolit(v) for k in osat for v in k]
    n = len(kaikki)
    return {f"{r}, % virkkeistä": 100 * sum(r in x for x in kaikki) / n
            for r in ("perustelu", "esimerkki", "vastaväite", "varaus", "päätelmä", "yleistys", "lähde", "oma", "väite", "luku")}


TUKI = {"perustelu", "esimerkki", "lähde", "luku"}


def loydokset(osat):
    ulos = []
    sisalto = set()
    for k in osat:
        r = [roolit(v) for v in k]
        for i, v in enumerate(k):
            lahella = set().union(*r[max(0, i - 1):i + 2])
            if "yleistys" in r[i] and not TUKI & lahella:
                ulos.append((v.rivi, v.kappale, "54", "yleistys ilman lähellä olevaa perustetta", v.teksti))
            if EPAMAARAINEN.search(v.teksti) and not VIITE.search(" ".join(x.teksti for x in k)):
                ulos.append((v.rivi, v.kappale, "58", "lähde jää auki", v.teksti))
            uudet = set(v.sisalto) - sisalto
            if "päätelmä" in r[i] and sisalto and len(set(v.sisalto)) >= 4 and len(uudet) == len(set(v.sisalto)):
                ulos.append((v.rivi, v.kappale, "57", "päätelmän käsitteitä ei ole mainittu aiemmin", v.teksti))
            sisalto.update(v.sisalto)
    return ulos


def kartta(osat, enintaan=30):
    """Yksi rivi kappaletta kohti: virkemäärä, tehtävät järjestyksessä ja avainkäsitteet."""
    rivit = []
    for i, k in enumerate(osat[:enintaan], 1):
        tehtavat = [next((x for x in roolit(v) if x != "luku"), "·") for v in k]
        tiivis = [t for j, t in enumerate(tehtavat) if j == 0 or t != tehtavat[j - 1]]
        avain = [s for s, _ in Counter(s for v in k for s in v.sisalto).most_common(3)]
        rivit.append(f"K{i} r{k[0].rivi} {len(k)}v: {'→'.join(tiivis)} [{', '.join(avain)}]")
    if len(osat) > enintaan:
        rivit.append(f"… ja {len(osat) - enintaan} kappaletta")
    return rivit
