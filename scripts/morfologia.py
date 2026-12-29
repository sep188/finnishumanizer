"""Voikon sanatason analyysi. Tarkkuus on mitattu UD Finnish-TDT:n test-osalla: references/tutkimus.md."""
from dataclasses import dataclass
from functools import lru_cache

SIJAT = {"nimento": "nominatiivi", "omanto": "genetiivi", "osanto": "partitiivi", "olento": "essiivi", "tulento": "translatiivi",
         "sisaolento": "inessiivi", "sisaeronto": "elatiivi", "sisatulento": "illatiivi", "ulkoolento": "adessiivi",
         "ulkoeronto": "ablatiivi", "ulkotulento": "allatiivi", "kohdanto": "akkusatiivi", "vajanto": "abessiivi",
         "keinonto": "instruktiivi", "seuranto": "komitatiivi"}
LUOKAT = {"teonsana": "verbi", "kieltosana": "verbi", "nimisana": "substantiivi", "laatusana": "adjektiivi",
          "nimisana_laatusana": "adjektiivi", "nimi": "nimi", "etunimi": "nimi", "sukunimi": "nimi", "paikannimi": "nimi",
          "asemosana": "pronomini", "sidesana": "konjunktio", "lukusana": "numeraali", "seikkasana": "adverbi", "suhdesana": "adverbi"}
# Taipumattomia sanoja, joille Voikko antaa ensin väärän luokan.
KONJUNKTIOT = set("""ja sekä eli tai vai mutta vaan sillä että jotta koska kun jos vaikka kunnes ellei jollei mikäli kuin joten
    ennenkuin ettei jottei eikä""".split())
PARTIKKELIT = set("""esimerkiksi vuoksi noin juuri usein myöhemmin liian kautta silloin siksi ilman vastaan täysin takaisin lisää edellä
    huolimatta kohtaan kovin kyllä sitten nyt jo vielä myös vain ehkä melko aika hyvin tosin nykyisin yleensä lähes enää heti pian aina
    mukaan jälkeen aikana kanssa takia päälle alla alle yli läpi pois paljon vähän enemmän vähemmän eniten ennen kuitenkin toki siis
    niin näin noin miten kuten missä mihin mistä milloin miksi tietysti varmasti voimassa viime koko eri kuinka välillä varsinkin kerran sijaan suhteen kotona sisään uudelleen yhdessä erityisesti
    parhaillaan edelleen jälleen lopulta lopuksi aluksi ensin samalla toisaalta muuten muassa lisäksi puolesta varten""".split())
PRONOMINIT = {muoto: lemma for lemma, muodot in {
    "minä": "minä mä mun mulle", "sinä": "sinä", "hän": "hän häntä hänet", "me": "me", "te": "te", "he": "he", "tämä": "tämä nämä",
    "se": "se ne siitä sitä", "joku": "joku", "jokin": "jokin jonkin jotain", "itse": "itse",
    "kaikki": "kaikki kaiken kaikkea kaikille kaikkien kaikkia kaikissa kaikista", "muutama": "muutama muutaman muutamia",
    "sama": "sama samaa saman samat"}.items() for muoto in muodot.split()}
# Perusmuoto ja yksikön 3. persoona ovat samannäköisiä. Näissä persoonamuoto on tavallisempi.
PERSOONAMUODOT = set("pitää tarkoittaa saattaa näyttää kannattaa vaikuttaa täytyy riittää auttaa".split())


@dataclass(frozen=True)
class Sana:
    muoto: str
    lemma: str
    luokka: str = ""
    sija: str = ""
    persoona: str = ""
    tapa: str = ""
    partisiippi: str = ""
    omistus: bool = False
    liite: str = ""
    osia: int = 1
    tunnettu: bool = True

    @property
    def finiittinen(self):
        return bool(self.persoona)


def _pisteet(a, isolla):
    """Pienin voittaa. Voikon oma järjestys ratkaisee tasatilanteen."""
    nimi = LUOKAT.get(a.get("CLASS", "")) == "nimi"
    return (nimi != isolla,
            a.get("MOOD") == "A-infinitive",
            a.get("PERSON") == "4" and a.get("TENSE") == "present_simple" and a.get("NEGATIVE") == "true",
            a.get("PARTICIPLE") == "agent",
            a.get("MOOD") == "imperative")


def tulkitse(sana, vaihtoehdot, alussa=False):
    pieni = sana.lower()
    if pieni in KONJUNKTIOT:
        return Sana(sana, pieni, "konjunktio")
    if pieni in PARTIKKELIT:
        return Sana(sana, pieni, "adverbi")
    if not vaihtoehdot:
        return Sana(sana, pieni, "nimi" if sana[0].isupper() and not alussa else "", tunnettu=False)
    inf = [a for a in vaihtoehdot if a.get("MOOD") == "A-infinitive"] if pieni not in PERSOONAMUODOT else []
    a = (inf or sorted(vaihtoehdot, key=lambda x: _pisteet(x, sana[0].isupper() and not alussa)))[0]
    luokka = LUOKAT.get(a.get("CLASS", ""), "")
    if a.get("SIJAMUOTO") == "kerrontosti":
        luokka = "adverbi"
    if pieni in PRONOMINIT:
        luokka = "pronomini"
    partisiippi = a.get("PARTICIPLE", "")
    return Sana(sana, PRONOMINIT.get(pieni, a.get("BASEFORM", pieni).lower()),
                "partisiippi" if partisiippi and luokka != "substantiivi" else luokka,
                SIJAT.get(a.get("SIJAMUOTO"), ""), a.get("PERSON", "") if not inf else "", a.get("MOOD", ""), partisiippi,
                bool(a.get("POSSESSIVE")), a.get("FOCUS", ""), a.get("STRUCTURE", "=").count("="), True)


def jasennin(kaytossa=True):
    """Palauta funktio (sana, alussa) -> Sana, tai None, jos Voikko tai suomen sanasto puuttuu."""
    if not kaytossa:
        return None
    try:
        from libvoikko import Voikko, VoikkoException
    except (ImportError, OSError):
        return None
    try:
        voikko = Voikko("fi")
        analysoi = lru_cache(maxsize=None)(voikko.analyze)
        if not analysoi("talo"):
            return None
    except (VoikkoException, OSError):
        return None
    return lambda sana, alussa=False: tulkitse(sana, analysoi(sana), alussa)
