"""C. Sanavalinnat ja morfologia: monipuolisuus, sanaluokat, sijat, muodot, synonyymikierto ja käännösilmaukset."""
import re
from collections import Counter
from statistics import mean

IKKUNA = 50
ABSTRAKTI = re.compile(r"(?:minen|uus|yys|isuus|isyys|vuus|vyys|ntä|nta|nti|os|ös|us|ys)$")
# Ryhmissä vain lähes samaa tarkoittavia sanoja, joita malli kierrättää samasta kohteesta.
SYNONYYMIT = [set(r.split()) for r in """yritys yhtiö firma toimija liikeyritys
lapsi nuori jälkikasvu perheenjälkeläinen
tutkimus selvitys analyysi tarkastelu
kaupunki kunta paikkakunta
asiakas kuluttaja ostaja käyttäjä
työntekijä henkilöstö työtekijä alainen henkilökunta
ongelma haaste vaikeus pulma
tärkeä merkittävä keskeinen olennainen oleellinen
teos kirja julkaisu romaani
kirjoittaja kirjailija tekijä
auto ajoneuvo menopeli kulkuneuvo
tavoite päämäärä tähtäin pyrkimys
oppilas opiskelija koululainen
keino menetelmä metodi työkalu""".splitlines()]
KAANNOS = [(re.compile(rx, re.I), korjaus) for rx, korjaus in [
    (r"\b(?:tekee|tehdä|tehnyt|tekisi) (?:täysin |paljon |enemmän )?järkeä\b", "on järkevää"),
    (r"\bpäivän (?:päätteeksi|lopuksi|lopussa),", "lopulta"),
    (r"\bmitä tulee \w+", "poista: aloita itse asiasta"),
    (r"\b(?:pelaa|pelata|näyttelee|näytellä|esittää) (?:\w+ )?(?:roolia|osaa)\b", "vaikuttaa"),
    (r"\b(?:pitää|pidä|pitäen) mielessä\b", "muistaa"),
    (r"\bavainasemassa\b", "ratkaisee"),
    (r"\bse on (?:juuri |nimenomaan )?\w+(?: \w+)?, (?:joka|jotka|mikä)\b", "Juuri X tekee"),
    (r"^(?:Tämän lisäksi|Lisäksi|Kuitenkin|Lopulta|Nykyään|Usein|Joskus|Valitettavasti|Onneksi), (?!kun|jos|että|kuten)", "ei pilkkua aloittavan määritteen jälkeen"),
    (r"\byksi (?:kaikkein )?\w*(?:immista|immistä|himmista|himmistä)\b", "tarkista: tuiki tavallinen vai perusteltu ylisana"),
    (r"\bottaa? (?:askel|askeleen|askelia) (?:kohti|eteenpäin)\b", "edetä"),
    (r"\b(?:adressoi|adressoida)\w*", "käsitellä, puuttua"),
    (r"\bolla kykenevä\w*|\bon kykenevä\w*", "pystyä"),
    (r"\bloppupeleissä\b", "lopulta"),
]]


def mattr(lemmat, ikkuna=IKKUNA):
    """Liukuvan ikkunan TTR (Covington & McFall 2010)."""
    if len(lemmat) < ikkuna:
        return None
    laskuri = Counter(lemmat[:ikkuna])
    summa = eri = len(laskuri)
    for pois, uusi in zip(lemmat, lemmat[ikkuna:]):
        laskuri[pois] -= 1
        eri -= not laskuri[pois]
        eri += not laskuri[uusi]
        laskuri[uusi] += 1
        summa += eri
    return summa / (ikkuna * (len(lemmat) - ikkuna + 1))


def mtld(lemmat, raja=0.72):
    """McCarthy & Jarvis 2010, molempiin suuntiin."""
    def suunta(sanat):
        jaksoja, nahdyt, n = 0.0, set(), 0
        for s in sanat:
            n += 1
            nahdyt.add(s)
            if len(nahdyt) / n <= raja:
                jaksoja, nahdyt, n = jaksoja + 1, set(), 0
        if n:
            jaksoja += (1 - len(nahdyt) / n) / (1 - raja)
        return len(sanat) / jaksoja if jaksoja else None
    arvot = [suunta(lemmat), suunta(lemmat[::-1])]
    return mean(arvot) if len(lemmat) >= 100 and all(arvot) else None


def mittaa(osat):
    vv = [v for k in osat for v in k]
    sanat = [m for v in vv for m in v.muodot]
    teksti = " ".join(v.teksti for v in vv)
    ulos = {"käännösilmauksia/100 sanaa": 100 * len(kaannokset(osat)) / sum(len(v.sanat) for v in vv)}
    if not sanat:
        return ulos
    n = len(sanat)
    lemmat = [m.lemma for m in sanat]

    def sata(ehto):
        return 100 * sum(map(ehto, sanat)) / n

    for luokka in ("substantiivi", "verbi", "adjektiivi", "partisiippi", "pronomini", "konjunktio", "adverbi", "nimi"):
        ulos[f"{luokka} %"] = sata(lambda m: m.luokka == luokka)
    sijalliset = [m for m in sanat if m.sija and m.luokka in ("substantiivi", "nimi", "adjektiivi", "partisiippi")]
    if len(sijalliset) >= 30:
        for sija in ("nominatiivi", "genetiivi", "partitiivi", "essiivi", "translatiivi", "inessiivi", "elatiivi", "illatiivi", "adessiivi", "allatiivi"):
            ulos[f"{sija}, % sijoista"] = 100 * sum(m.sija == sija for m in sijalliset) / len(sijalliset)
    persoonat = [m.persoona for m in sanat if m.finiittinen]
    if len(persoonat) >= 10:
        for tunnus, nimi in (("4", "passiivi"), ("1", "1. persoona"), ("2", "2. persoona")):
            ulos[f"{nimi}, % persoonamuodoista"] = 100 * persoonat.count(tunnus) / len(persoonat)
    ulos |= {
        "lauseenvastikkeita/100 sanaa": sata(lauseenvastike),
        "minen-muotoja/100 sanaa": sata(lambda m: m.tapa == "MINEN-infinitive" or m.luokka == "substantiivi" and m.lemma.endswith("minen")),
        "abstrakteja substantiiveja/100 sanaa": sata(abstrakti),
        "-kin/-kaan/100 sanaa": sata(lambda m: m.liite in ("kin", "kaan")),
        "-han/-pa/100 sanaa": 100 * len(re.findall(r"\b(?:on|oli|ei|en|se|tämä|näin|kyllä|niin|eihän|olen|voi|onko)(?:han|hän|pa|pä)(?:s|han)?\b", teksti, re.I)) / n,
        "yhdyssanoja/100 sanaa": sata(lambda m: m.osia >= 2 and m.luokka != "verbi"),
        "sanan pituus": mean(len(m.muoto) for m in sanat),
        "tämä/se-viittauksia/100 sanaa": sata(lambda m: m.lemma in ("tämä", "se")),
        "tuntemattomia sanoja %": sata(lambda m: not m.tunnettu and m.luokka != "nimi"),
    }
    for nimi, arvo in (("MATTR50 (perusmuodot)", mattr(lemmat)), ("MTLD (perusmuodot)", mtld(lemmat))):
        if arvo is not None:
            ulos[nimi] = arvo
    return ulos


def lauseenvastike(m):
    """Temporaalirakenne (tehdessä, tehtyään), referatiivi- ja muut -van-muodot omistusliitteellä sekä -malla/-matta."""
    return (m.tapa == "E-infinitive" or m.tapa == "MA-infinitive" and m.sija in ("adessiivi", "abessiivi")
            or m.partisiippi == "past_passive" and m.omistus and m.sija == "partitiivi"
            or m.partisiippi == "present_active" and m.omistus)


def abstrakti(m):
    return m.luokka == "substantiivi" and bool(ABSTRAKTI.search(m.lemma)) and len(m.lemma) > 5


def kaannokset(osat):
    return [(v, m.group(), korjaus) for k in osat for v in k for rx, korjaus in KAANNOS for m in rx.finditer(v.teksti)]


def loydokset(osat):
    ulos = [(v.rivi, v.kappale, "5", f"käännösilmaus → {korjaus}", osuma) for v, osuma, korjaus in kaannokset(osat)]
    for i, k in enumerate(osat):
        # Kierto kuuluu samaan kohtaan: tarkastellaan kahta peräkkäistä kappaletta.
        lemmat = Counter(m.lemma for kk in osat[i:i + 2] for v in kk for m in v.muodot)
        for ryhma in SYNONYYMIT:
            osuneet = [s for s in ryhma if lemmat[s]]
            if len(osuneet) >= 3:
                ulos.append((k[0].rivi, k[0].kappale, "27", "synonyymikierto? Pysy yhdessä sanassa, jos kohde on sama", " / ".join(sorted(osuneet))))
    return ulos
