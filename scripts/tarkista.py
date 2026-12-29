#!/usr/bin/env python3
"""Suomenkielisen tekstin esitarkistus finnishumanizer-skilliä varten.

    python3 -I tarkista.py teksti.md
    python3 -I tarkista.py - < teksti.txt
    python3 -I tarkista.py --vertaa alkuperainen.md muokattu.md
    python3 -I tarkista.py --lahde lahde.txt teksti.md
    python3 -I tarkista.py --selftest
"""
import re
import statistics
import sys
from collections import Counter

I = re.IGNORECASE

KUUT = ("tammikuu|helmikuu|maaliskuu|huhtikuu|toukokuu|kesäkuu|heinäkuu|elokuu|"
        "syyskuu|lokakuu|marraskuu|joulukuu|maanantai|tiistai|keskiviikko|torstai|"
        "perjantai|lauantai|sunnuntai")

KIRJOITUSASU = [
    ("K1", r"—", "pitkä viiva", "suomessa – välilyönneillä, tai piste/pilkku"),
    ("K1", r"(?<=\w) - (?=\w)", "yhdysmerkki ajatusviivana", "käytä –"),
    ("K2", r"[“„]", "englantilainen/saksalainen lainausmerkki", "käytä ”…”"),
    ("K2", r'"', "suora lainausmerkki", "viimeistellyssä tekstissä ”…”"),
    ("K3", r"(?<![\d.,])\d+\.\d{1,2}(?![\d.])\s?(?:%|€|e\b|euro|prosent)", "desimaalipiste", "desimaalipilkku: 2,5 %"),
    ("K4", r"(?<![\d,])\d{1,3}(?:,\d{3}){1,}(?![\d,])", "pilkku tuhaterottimena?", "välilyönti: 23 500"),
    ("K5", r"€\s?\d", "euromerkki ennen lukua", "29,90 €"),
    ("K6", r"\b\d{4}-\d{2}-\d{2}\b", "ISO-päiväys", "3.4.2025"),
    ("K6", r"\b(?:0\d\.\d{1,2}|\d{1,2}\.0\d)\.\d{4}\b", "etunolla päiväyksessä", "3.4.2025"),
    ("K9", r"[\U0001F300-\U0001FAFF☀-➿]", "emoji", "poista asiatekstistä"),
    ("K10", r"(?:[\u00ad\u034f\u180e\u200b\u200c\u200e\u200f\u202a-\u202e\u2060-\u2069\ufeff\U000e0000-\U000e007f]"
            r"|(?<![\U0001F300-\U0001FAFF☀-➿\ufe0f])\u200d)+", "näkymätön merkki", "poista"),
]

KAAVAT = [
    ("2", "B", r"\bsuorit(?!us)\w*", "suorittaa", "verbi suoraan (ok: tutkinto, kurssi)"),
    ("10", "B", r"\bkysei\w*|\bedellä mainit\w*|\bmikäli\b", "virkakieli", "tämä / jos / toisto"),
    ("11", "B", r"\bolisi(?:ko|n)\b[^.?!]{0,40}\bmahdollista\b|\bolisin (?:erittäin )?kiitollinen\b|\bnöyrästi\b", "liiallinen kohteliaisuus", "voisitko…"),
    ("12", "A", r"\btule(?:e|vat|n|t|mme|tte|vaa)\s+olemaan\b", "tulee olemaan", "preesens"),
    ("13", "B", r"\b(?:sinun|teidän|käyttäjän|hakijan|asiakkaan|meidän|hänen)\s+tulee\b", "sinun tulee", "imperatiivi / pitää"),
    # shortcut: omaa/omasi-muotoja ei haeta, koska ne sekoittuvat oma-sanaan; lisää lemmatisointi (Voikko), jos osumia jää pois
    ("14", "A", r"\b(?:omata|omaava\w*|omaavat|omannut|omanneet|omaamme|omaatte)\b", "omata", "jollakulla on"),
    ("15", "B", r"\b(?:toimesta|taholta)\b", "toimesta/taholta", "nimeä tekijä"),
    ("16", "B", r"\b(?:osalta|kohdalla|suhteessa|suhteen|kannalta)\b", "osalta/kohdalla", "sijamuoto tai verbi"),
    ("17", "B", r"\bkautta\b", "kautta", "sijamuoto: sähköpostilla"),
    ("18", "B", r"\b(?:johtuen|johdosta)\b", "johtuen/johdosta", "takia / koska"),
    ("19", "B", r"\b(?:merkittäv|keskei|ratkaisev|olennai|elintärke|kriittis)\w*", "merkittävyys", "karsi tai konkretisoi"),
    ("20", "A", r"\b(?:uraauurtav\w*|vertaansa vailla|vallankumouksellis\w*)", "mainoskieli", "neutraali kuvaus"),
    ("20", "B", r"\b(?:ainutlaatui|innovatiivi|saumato|kokonaisvaltai|kattav(?!uu)|monipuoli)\w*", "mainossävy", "karsi"),
    ("21", "A", r"\b(?:hyvä|loistava|erinomainen|mainio) (?:kysymys|huomio)\b|^\s*ehdottomasti[!.]", "mielistely", "poista"),
    ("22", "B", r"\b(?:saattaisi|potentiaalisesti|voitaneen|lienee perusteltua)\b", "varautuminen", "sano suoraan"),
    ("23", "A", r"\bon (?:syytä|hyvä|tärkeää) (?:huomata|muistaa|ymmärtää|huomioida|korostaa)\b|\btässä yhteydessä\b|\bkuten (?:aiemmin|edellä) (?:mainittiin|todettiin)\b", "täytefraasi", "poista"),
    ("24", "A", r"\btulevaisuus näyttää valoisalta\b|\bavaa(?:vat)? uusia mahdollisuuksia\b|\bjatkaa? kehittymistään\b|\btärkeä askel eteenpäin\b", "geneerinen lopetus", "poista tai konkretisoi"),
    ("25", "B", r"\btutkimukset (?:osoittavat|ovat osoittaneet)\b|\basiantuntijoiden mukaan\b|\balan johtavat\b|\bmonet asiantuntijat\b", "epämääräinen viittaus", "nimeä lähde tai pehmennä, älä keksi"),
    ("26", "A", r"\bhaasteista huolimatta\b", "haasteista huolimatta", "poista kaava"),
    ("28", "B", r"\bhyödyn\w*|\bmahdollista(?:a|vat|en|nut|neet|isi|vaa|va)\b", "hyödyntää/mahdollistaa", "käyttää / voi / auttaa"),
    ("29", "B", r"\b(?:toimii|toimivat) (?:\w+ )?\w+na\b|\bedustaa\b|\bmuodostaa perustan\b", "kopulan välttely", "olla"),
    ("30", "A", r"\bei\s+(?:pelkästään|ainoastaan|vain)\b[^.!?]{0,80}?\bvaan\b", "ei pelkästään … vaan", "kaksi verbiä ja-sanalla"),
    ("32", "A", r"\b(?:viimeisimpien |käytettävissä olevien )?tietojeni mukaan\b|\bsaatavilla olevien tietojen perusteella\b|\bkoulutusdata\w*", "tietokatkoslauseke", "poista"),
    ("34", "A", r"\bsukell\w*|\bpureud\w*|\bnostamme esiin\b|\btässä on mitä\b|\bkäydään (?:seuraavaksi )?läpi\b", "ilmoittaminen", "sano asia suoraan"),
    ("38", "B", r"\btodellinen kysymys\b|\bpohjimmiltaan\b|\basian ytimessä\b", "syvempi totuus", "poista korostus"),
    ("39", "B", r"\brehellisesti\?|^\s*katsos\b|\basia on näin:", "teeskennelty suoruus", "poista"),
    ("40", "B", r"\bälä ymmärrä väärin\b|\bselvennykseksi\b|\btämä ei tarkoita, että\b", "vastaväite tyhjästä", "poista, jos kukaan ei väittänyt"),
    ("41", "B", r"\bhoukutteleva (?:vaihtoehto|tapa|ratkaisu)\b", "valevaihtoehto", "poista"),
    ("42", "A", r"\btoivottavasti (?:tästä|tämä)\b[^.!?]{0,20}\bapua\b|\bkerro,? jos (?:tarvitset|haluat)\b|\bautan mielelläni\b|\byhteenvetona\b|\blopuksi voidaan todeta\b|\w\+\d\b", "chatbot-jäänne", "poista"),
]

# Ei osumia nykymallien 132 tekstissä: references/kielenhuolto.md
KIELENHUOLTO = {"11", "12", "13", "14", "15", "18", "21", "26", "32", "39", "40", "41", "42"}

KOMP_K = [(k, re.compile(r), n, v) for k, r, n, v in KIRJOITUSASU]
KOMP_P = [(k, s, re.compile(r, I | re.M), n, v) for k, s, r, n, v in KAAVAT]
KUU_RE = re.compile(r"\b(?:" + KUUT + r")\w*", I)
SANA = re.compile(r"[A-Za-zÅÄÖåäöÉéŠšŽž0-9-]+")


MERKKISANAT = re.compile(
    r"\b(?:pelk(?:kä|ä|k?i)\w*|arj(?:en|essa|esta|keen|ki\w*)|arki\w*|rauhassa|jokai[sn]\w*|riittä[äv]\w*|"
    r"yllättäv\w*|huolelli\w*|vaivat\w*|luontev\w*|silti|samalla|korosta\w*|varmista\w*|vahvista\w*|"
    r"erityise[nt]\w*|lämmi\w*|lämpimä\w*|aido[sn]\w*|aito\w*|lopulta|tuttu\w*|tutu[nst]\w*)\b", I)
ARKISANAT = re.compile(
    r"\b(?:tosi|ihan|siis|toki|kyllä|sitten|nyt|eli|vähän|koska|niin|ainakin|aika|varmaan|ehkä|jotenkin|kai|"
    r"sellai\w+|tuo[nt]?|juttu\w*|mm)\b", I)
SARJA = re.compile(r"\w+, (?:\w+ ){0,2}\w+ (?:ja|sekä) \w+")
EI_VAAN = re.compile(r"\b(?:ei|eivät|en)\b[^.!?]{1,90}, vaan\b", I)
KAKSOISPISTE = re.compile(r"[a-zåäö]+: [a-zåäö]+")
TAMA = re.compile(r"\b(?:tä(?:mä|män|tä|ssä|stä|hän|llä|ltä|lle)|nä(?:mä|iden|itä|issä|istä|ihin|illä))\b", I)

# Rajat mitattu: references/mittaus.md. (tunnus, nimi, suunta, raja, yksikkö, vihje)
PROFIILI = [
    ("33", "virkepituuden vaihtelukerroin", "<", 0.42, "", "tiedoksi: älä pilko virkkeitä lisää"),
    ("43", "yli 25 sanan virkkeitä", "<", 0.01, " %", "tiedoksi: älä pilko pitkiä virkkeitä"),
    ("27", "A, B ja C -sarjoja", ">", 12, "/1000 sanaa", "jätä yksi tai kaksi jäsentä, jos muut eivät tuo tietoa"),
    ("44", "Kun/Jos/Vaikka-alkuisia virkkeitä", ">", 8, " %", "käännä osa, jos päälause sopii alkuun"),
    ("30", "ei X, vaan Y", ">", 2, "/1000 sanaa", "sano vain Y"),
    ("45", "kaksoispisteselityksiä", ">", 4, "/1000 sanaa", "piste, että-lause tai koska"),
    ("46", "tämä/nämä-viittauksia", "<", 5, "/1000 sanaa", "tiedoksi: älä poista tämä-viittauksia"),
    ("46", "arkisia pikkusanoja", "<", 10, "/1000 sanaa", "tiedoksi: älä lisää täytesanoja"),
    ("47", "merkkisanoja", ">", 12, "/1000 sanaa", "vaihda tai poista"),
]
PROFIILI_MIN_SANOJA = 120


def proosarivit(teksti):
    koodissa = False
    fm = teksti.startswith("---\n")
    for nro, rivi in enumerate(teksti.split("\n"), 1):
        if fm:
            if nro > 1 and rivi.strip() == "---":
                fm = False
            continue
        if rivi.lstrip().startswith("```"):
            koodissa = not koodissa
            continue
        if koodissa:
            continue
        rivi = re.sub(r"`[^`]*`", lambda m: " " * len(m.group()), rivi)
        rivi = re.sub(r"https?://\S+|\]\([^)]*\)", lambda m: " " * len(m.group()), rivi)
        yield nro, rivi


def otsikko_isoilla(rivi):
    m = re.match(r"\s*(?:#{1,6}\s+|\*\*)(.+?)(?:\*\*)?\s*$", rivi)
    if not m:
        return False
    sanat = [s for s in re.split(r"\s+", m.group(1)) if re.match(r"[A-Za-zÅÄÖåäö]", s)]
    if len(sanat) < 3:
        return False
    myohemmat = sanat[1:]
    isot = sum(1 for s in myohemmat if s[0].isupper())
    return isot >= 2 and isot / len(myohemmat) >= 0.6


def virkkeet(teksti):
    teksti = re.sub(r"\s+", " ", teksti)
    osat = re.split(r"(?<=[.!?])\s+(?=[A-ZÅÄÖ”\"])", teksti)
    return [o for o in osat if len(SANA.findall(o)) >= 3]


def tarkista(teksti):
    osumat = []
    kappaleet = {}
    kappale = 0
    proosa = []
    for nro, rivi in proosarivit(teksti):
        if not rivi.strip():
            kappale += 1
            continue
        proosa.append(rivi)
        for k, rx, nimi, vihje in KOMP_K:
            for m in rx.finditer(rivi):
                osuma = " ".join(f"U+{ord(c):04X}" for c in m.group()) if k == "K10" else m.group()
                osumat.append((nro, k, k, nimi, osuma, vihje))
        for m in KUU_RE.finditer(rivi):
            edelta = rivi[:m.start()].rstrip()
            if m.group()[0].isupper() and edelta and edelta[-1] not in ".!?:#*>-\"”(":
                osumat.append((nro, "K8", "K8", "iso alkukirjain", m.group(), "pienellä keskellä virkettä"))
        if otsikko_isoilla(rivi):
            osumat.append((nro, "K7", "K7", "otsikon isot alkukirjaimet", rivi.strip()[:60], "vain ensimmäinen sana isolla"))
        if re.match(r"\s*[-*]\s+\*\*[^*]+:\*\*", rivi):
            osumat.append((nro, "K9", "K9", "lihavoitu miniotsikko", rivi.strip()[:40], "kirjoita virkkeeksi, jos ei palvele"))
        for k, vahvuus, rx, nimi, vihje in KOMP_P:
            for m in rx.finditer(rivi):
                osumat.append((nro, vahvuus, k, nimi, m.group(), vihje))
                if vahvuus == "B":
                    kappaleet.setdefault(kappale, []).append(nro)

    vv = [len(SANA.findall(v)) for v in virkkeet(" ".join(proosa))]
    sanoja = sum(len(SANA.findall(r)) for r in proosa)
    tiheat = {k: v for k, v in kappaleet.items() if len(v) >= 3}
    return osumat, tiheat, vv, sanoja


def profiili(teksti):
    proosa = re.sub(r"[*#]+", "", "\n".join(r for _n, r in proosarivit(teksti)))
    sanoja = len(SANA.findall(proosa))
    vv = [len(SANA.findall(v)) for v in virkkeet(proosa)]
    if sanoja < PROFIILI_MIN_SANOJA or len(vv) < 6:
        return None
    alut = [x for x in re.split(r"(?<=[.!?])\s+|\n+", proosa) if x.strip()]
    osumat = [[m.group() for m in rx.finditer(proosa)] for rx in (SARJA, EI_VAAN, KAKSOISPISTE, TAMA, ARKISANAT, MERKKISANAT)]
    sarja, eivaan, kaksoisp, tama, arki, merkki = osumat
    kun = [" ".join(x.split()[:4]) for x in alut if re.match(r"(?:Kun|Jos|Vaikka)\b", x)]
    tuhat = 1000 / sanoja
    arvot = [
        (statistics.pstdev(vv) / statistics.mean(vv), []),
        (100 * sum(n > 25 for n in vv) / len(vv), []),
        (len(sarja) * tuhat, sarja), (100 * len(kun) / len(alut), kun), (len(eivaan) * tuhat, eivaan),
        (len(kaksoisp) * tuhat, kaksoisp), (len(tama) * tuhat, []), (len(arki) * tuhat, []), (len(merkki) * tuhat, merkki),
    ]
    return [(rivi, arvo, esim, arvo < rivi[3] if rivi[2] == "<" else arvo > rivi[3])
            for rivi, (arvo, esim) in zip(PROFIILI, arvot)]


def profiiliraportti(teksti):
    p = profiili(teksti)
    if p is None:
        return [f"## Profiili: ei laskettu (alle {PROFIILI_MIN_SANOJA} sanaa tai alle 6 virkettä)"]
    n = sum(yli for *_x, yli in p)
    arvio = "vahvasti mallimainen" if n >= 5 else "osin mallimainen" if n == 4 else "ihmistekstin tavallisella alueella"
    ulos = [f"## Profiili: {n}/9 signaalia, {arvio}"]
    for (k, nimi, suunta, raja, yks, vihje), arvo, esim, yli in p:
        if yli:
            esimerkit = f" [{' | '.join(dict.fromkeys(esim))[:160]}]" if esim else ""
            ulos.append(f"  #{k} {nimi} {arvo:.2f}{yks} (raja {suunta} {raja}) → {vihje}{esimerkit}")
    return ulos


def raportti(teksti):
    osumat, tiheat, vv, sanoja = tarkista(teksti)
    ulos = []
    for ryhma, otsikko in (("K", "Kirjoitusasu (korjaa)"), ("A", "Vahvat kaavat (korjaa)"), ("B", "Heikot kaavat (korjaa vain tiheinä)"),
                           ("kielenhuolto", "Kielenhuolto (ei tekoälyn merkki, korjaa jos virke paranee)")):
        rivit = [o for o in osumat if ("kielenhuolto" if o[2] in KIELENHUOLTO else o[1][0]) == ryhma]
        if rivit:
            ulos.append(f"## {otsikko}: {len(rivit)}")
            laskuri = {}
            for o in rivit:
                laskuri[o] = laskuri.get(o, 0) + 1
            for (nro, _v, k, nimi, osuma, vihje), n in laskuri.items():
                kerrat = f" ×{n}" if n > 1 else ""
                ulos.append(f"  r{nro} #{k} {nimi}: ”{osuma}”{kerrat} → {vihje}")
    if tiheat:
        ulos.append("## Tiheät B-kappaleet (≥3 osumaa)")
        for rivit in tiheat.values():
            ulos.append(f"  rivit {', '.join(map(str, sorted(set(rivit))))}: {len(rivit)} osumaa")
    ulos.append(f"## Rytmi: {sanoja} sanaa, {len(vv)} virkettä")
    if vv:
        ulos.append(f"  keskipituus {statistics.mean(vv):.1f} sanaa, pisin {max(vv)}")
    ulos += profiiliraportti(teksti)
    if not osumat:
        ulos.append("Ei mekaanisia osumia. Arvioi rakennekaavat silti itse.")
    return "\n".join(ulos)


KUUKAUDET = KUUT.split("|")[:12]
NAKYMATTOMAT = re.compile(next(rx for k, rx, _n, _v in KIRJOITUSASU if k == "K10"))
LINKKI = re.compile(r"https?://[^\s<>)\]]+")
LAINAUS = re.compile(r"[”“„\"]((?:[^”“„\"\n]|\n(?!\s*\n)){2,}?)[”“\"]")
VIITE = re.compile(r"\[\^?\d+(?:[,–-]\s?\d+)*\]|\[\^\w+\]|\[@[^\]]+\]|\\\w*cite\w*\{[^}]*\}|\([A-ZÅÄÖ][^()\n]*\b\d{4}[a-z]?\b[^()\n]*\)")
TAULUKKO = re.compile(r"^\s*\|.*\|\s*$", re.M)
KAAVA = re.compile(r"\$\$.+?\$\$|(?<![\\$\w])\$(?! )[^$\n]*[^$\s\\]\$(?!\d)|\\\[.+?\\\]|\\\(.+?\\\)", re.S)
# shortcut: lukusanoista tunnistetaan vain 2–10; laajenna, jos muutoksia jää huomaamatta
LUKUSANAT = [(luku, re.compile(r"\b(?:" + vartalo + r")(?!\w*(?:kymmen|toista|sata|sadan|tuha|miljoon|miljard))\w*", I)) for luku, vartalo in (
    ("8", "kahdeksa"), ("9", "yhdeksä"), ("2", "kaksi|kahde|kahta|kahte"), ("3", "kolme|kolma"), ("4", "neljä|nelja"),
    ("5", "viisi|viide|viittä"), ("6", "kuusi|kuude|kuutta"), ("7", "seitsem"), ("10", "kymmene|kymmentä"))]
PVM_ISO = re.compile(r"\b(\d{4})-(\d{2})-(\d{2})\b")
PVM_NIMI = re.compile(r"\b(\d{1,2})\.\s?(" + "|".join(KUUKAUDET) + r")\w*(?:\s+(\d{4}))?", I)
PVM = re.compile(r"(?<![\d.,])(0?[1-9]|[12]\d|3[01])\.\s?(0?[1-9]|1[0-2])\.\s?(\d{4})?(?!\d)")
LUKU = re.compile(r"(?<!\w)(€\s?)?(\d{1,3}(?:[ \u00a0\u202f]\d{3})+(?!\d)|\d+(?:[.,:]\d+)*)"
                  r"(?:\s?(prosenttiyks|%-yks|%|prosent|€|euro|e\b|miljard|mrd|milj|(?:[km]?g|[cdm]?l|rkl|tl|[kcm]?m|[km]?wh?)\b))?", I)
YKSIKOT = {"prosenttiyks": "%-yks", "prosent": "%", "euro": "€", "e": "€", "mrd": "miljard"}
NIMI = re.compile(r"\b[A-ZÅÄÖÉŠŽ][\w-]*")
LASKURIT = [
    ("kieltosanoja", re.compile(r"\b(?:en|et|ei|emme|ette|eivät|älä|älkää|eikä|ilman)\b", I)),
    ("varmuussanoja", re.compile(r"\b(?:voi(?:vat|n|t|mme|tte|si\w*)?|saatta\w+|ehkä|todennäköi\w+|luultavasti|mahdollisesti|varmaan|"
                                 r"ilmeisesti|noin|lähes|arviolta|yleensä|usein)\b", I)),
    ("syysanoja", re.compile(r"\b(?:koska|siksi|joten|jotta|takia|vuoksi|ansiosta|aiheut\w+|johtu\w+|seurau\w+)\b", I)),
]
LAHDE_N = 8


def normalisoi_luku(m):
    luku = re.sub(r"\s", "", m.group(2))
    if re.fullmatch(r"[1-9]\d{0,2}([.,])\d{3}(?:\1\d{3})*", luku):
        luku = re.sub(r"[.,]", "", luku)
    luku = re.sub(r"^0+(?=\d)", "", re.sub(r"[.:]", ",", luku))
    yks = (m.group(3) or ("€" if m.group(1) else "")).lower()
    return f"{luku} {YKSIKOT.get(yks, yks)}".strip()


def faktat(teksti):
    teksti = NAKYMATTOMAT.sub("", teksti)
    ulos = {"linkit": Counter(x.rstrip(".,;:!?”\"*") for x in LINKKI.findall(teksti))}
    ulos["taulukkorivit"] = Counter(re.sub(r"\s+", " ", x).strip() for x in TAULUKKO.findall(teksti))
    ulos["kaavat"] = Counter(KAAVA.findall(teksti))
    teksti = LINKKI.sub(" ", KAAVA.sub(" ", TAULUKKO.sub(" ", teksti)))
    ulos["lainaukset"] = Counter(re.sub(r"\s+", " ", x).strip(" .,") for x in LAINAUS.findall(teksti))
    ulos["lähdeviitteet"] = Counter(VIITE.findall(teksti))
    teksti = VIITE.sub(" ", teksti)

    pvm = Counter()

    def ota(paiva, kuu, vuosi):
        pvm[f"{int(paiva)}.{int(kuu)}.{vuosi or ''}"] += 1
        return " "

    teksti = PVM_ISO.sub(lambda m: ota(m[3], m[2], m[1]), teksti)
    teksti = PVM_NIMI.sub(lambda m: ota(m[1], KUUKAUDET.index(m[2].lower()) + 1, m[3]), teksti)
    teksti = PVM.sub(lambda m: ota(m[1], m[2], m[3]), teksti)
    ulos["päivämäärät"] = pvm
    ulos["kuukaudet ja viikonpäivät"] = Counter(
        next(k for k in KUUT.split("|") if m.group().lower().startswith(k)) for m in KUU_RE.finditer(teksti))
    teksti = re.sub(r"^\s*\d+[.)]\s", "", teksti, flags=re.M)
    for luku, rx in LUKUSANAT:
        teksti = rx.sub(luku, teksti)
    ulos["luvut"] = Counter(normalisoi_luku(m) for m in LUKU.finditer(teksti))
    return ulos


def nimet(teksti):
    keskella, kaikki = {}, set()
    for rivi in LINKKI.sub(" ", NAKYMATTOMAT.sub("", teksti)).split("\n"):
        for m in NIMI.finditer(rivi):
            kaikki.add(m.group())
            edelta = rivi[:m.start()].rstrip()
            if edelta and edelta[-1] not in ".!?:#*>-\"”“" and not KUU_RE.match(m.group()) and not otsikko_isoilla(rivi):
                keskella[m.group()] = None
    return list(keskella), kaikki


def sama_nimi(a, b):
    a, b = a.lower(), b.lower()
    yhteista = next((i for i, (x, y) in enumerate(zip(a, b)) if x != y), min(len(a), len(b)))
    lyhyempi = min(len(a), len(b))
    return yhteista >= max(min(3, lyhyempi), 0.6 * lyhyempi)


def vertaa(alku, loppu):
    ulos = []
    a, b = faktat(alku), faktat(loppu)
    for luokka in a:
        for otsikko, erot in (("kadonnut", a[luokka] - b[luokka]), ("lisätty", b[luokka] - a[luokka])):
            for x in erot:
                ulos.append(("fakta", f"{luokka}, {otsikko}: {x} ({a[luokka][x]} → {b[luokka][x]})"))
    a_nimet, a_kaikki = nimet(alku)
    b_nimet, b_kaikki = nimet(loppu)
    for otsikko, etsittavat, joukko in (("kadonnut", a_nimet, b_kaikki), ("lisätty", b_nimet, a_kaikki)):
        for x in etsittavat:
            if not any(sama_nimi(x, y) for y in joukko):
                ulos.append(("vihje", f"nimi, {otsikko}: {x}"))
    for nimi, rx in LASKURIT:
        n, m = len(rx.findall(alku)), len(rx.findall(loppu))
        if n != m:
            ulos.append(("vihje", f"{nimi}: {n} → {m}"))
    return ulos


def vertailuraportti(alku, loppu):
    erot = vertaa(alku, loppu)
    ulos = []
    for laji, otsikko in (("fakta", "Faktat (korjaa tai perustele)"), ("vihje", "Tarkista merkitys")):
        rivit = [x for l, x in erot if l == laji]
        if rivit:
            ulos += [f"## {otsikko}: {len(rivit)}"] + [f"  {x}" for x in rivit]
    if not erot:
        ulos.append("Ei mekaanisia eroja.")
    ulos.append("Skripti ei huomaa kaikkia merkityksen muutoksia. Lue tekstit silti rinnakkain.")
    return "\n".join(ulos)


def lahdeosumat(lahde, teksti):
    lahde = re.sub(r"(?<=[a-zåäö])-\n\s*(?=[a-zåäö])", "", LINKKI.sub(" ", NAKYMATTOMAT.sub("", lahde)))
    ls = [s.lower() for s in SANA.findall(lahde)]
    jaksot = {tuple(ls[i:i + LAHDE_N]) for i in range(len(ls) - LAHDE_N + 1)}
    teksti = LINKKI.sub(lambda m: " " * len(m.group()), NAKYMATTOMAT.sub("", teksti))
    osat = list(SANA.finditer(teksti))
    ts = [m.group().lower() for m in osat]
    lainatut = [m.span() for m in LAINAUS.finditer(teksti)]
    ulos = []
    i = 0
    while i <= len(ts) - LAHDE_N:
        if tuple(ts[i:i + LAHDE_N]) not in jaksot:
            i += 1
            continue
        j = i + LAHDE_N
        while j < len(ts) and tuple(ts[j - LAHDE_N + 1:j + 1]) in jaksot:
            j += 1
        alku, loppu = osat[i].start(), osat[j - 1].end()
        lainattu = any(a <= alku and loppu <= b for a, b in lainatut)
        ulos.append((teksti.count("\n", 0, alku) + 1, j - i, lainattu, re.sub(r"\s+", " ", teksti[alku:loppu])))
        i = j
    return ulos


def lahderaportti(lahde, teksti):
    if len(SANA.findall(lahde)) < LAHDE_N:
        return f"Lähteessä on alle {LAHDE_N} sanaa, vertailua ei tehty."
    osumat = lahdeosumat(lahde, teksti)
    ulos = []
    for lainattu, otsikko in ((False, "Samat sanat ilman lainausmerkkejä (lainaa tai kirjoita omin sanoin, mainitse lähde)"),
                              (True, "Suorat lainaukset (tarkista, että lähde on mainittu)")):
        rivit = [o for o in osumat if o[2] == lainattu]
        if rivit:
            ulos.append(f"## {otsikko}: {len(rivit)}")
            ulos += [f"  r{nro}, {n} sanaa: {kohta}" for nro, n, _l, kohta in rivit]
    if not osumat:
        ulos.append(f"Ei vähintään {LAHDE_N} sanan yhteisiä jaksoja. Mukaelmakin tarvitsee lähteen.")
    return "\n".join(ulos)


def selftest_vertailut():
    alku = ("Matti Virtanen osti 2025-04-03 talon Turusta. Hinta oli €29.90 eli 2.5 % halvempi, ja 23,500 ihmistä kävi. "
            "Kolme naapuria sanoi: \"Tämä voi onnistua.\" Lisää: https://a.fi/x. Kokous on 5. toukokuuta klo 12:30.\n")
    sama = ("Talon Turussa osti Matti Virtanen 3.4.2025. Hinta oli 29,90 € eli 2,5 prosenttia halvempi, ja 23 500 ihmistä kävi. "
            "3 naapuria sanoi: ”Tämä voi onnistua.” Lisää: https://a.fi/x. Kokous on 5.5. klo 12.30.\n")
    assert not vertaa(alku, sama), vertaa(alku, sama)
    vaara = ("Matti osti 4.4.2025 talon Oulusta. Hinta oli 29,90 € eli 2,5 prosenttiyksikköä halvempi, ja 23 500 ihmistä kävi. "
             "Neljä naapuria sanoi: ”Tämä onnistuu.” Kokous ei ole 5.5. klo 12.30 (Laine 2020).\n")
    erot = "\n".join(x for _l, x in vertaa(alku, vaara))
    for odotettu in ("kadonnut: 3.4.2025", "lisätty: 4.4.2025", "lisätty: 2,5 %-yks", "kadonnut: 3 (", "lisätty: 4 (", "kadonnut: https://a.fi/x",
                     "kadonnut: Tämä voi onnistua", "lisätty: (Laine 2020)", "nimi, kadonnut: Virtanen", "nimi, kadonnut: Turusta",
                     "nimi, lisätty: Oulusta", "kieltosanoja: 0 → 1", "varmuussanoja: 1 → 0"):
        assert odotettu in erot, (odotettu, erot)

    assert len(vertaa("Lisää 200 g voita.", "Lisää 200 kg voita.")) == 2
    erot = [x for _l, x in vertaa("| a | 1 |\n\nKaava $x^2+1$ pätee.", "| a | 2 |\n\nKaava $x^3+1$ pätee.")]
    assert len(erot) == 4 and erot[0].startswith("taulukkorivit") and erot[2].startswith("kaavat"), erot
    assert vertaa("Syy oli sade.", "Vahinko johtui sateesta.") == [("vihje", "syysanoja: 0 → 1")]

    lahde = "Saaristossa asuu ympäri vuoden vain muutama sata ihmistä, mutta kesällä määrä moninkertais-\ntuu nopeasti."
    kopio = "Alku.\n\nKuten tiedetään, saaristossa asuu ympäri vuoden\nvain muutama sata ihmistä, mutta kesällä määrä moninkertaistuu nopeasti."
    o = lahdeosumat(lahde, kopio)
    assert [x[:3] for x in o] == [(3, 13, False)], o
    o = lahdeosumat(lahde, "Hän kirjoittaa: ”Saaristossa asuu ympäri vuoden vain muutama sata ihmistä.”")
    assert [x[:3] for x in o] == [(1, 8, True)], o
    assert not lahdeosumat(lahde, "Saaristossa asuu ympäri vuoden vain muutama sata.")
    linkki = "https://a.fi/yksi/kaksi/kolme/nelja/viisi/kuusi/seitseman/kahdeksan"
    assert not lahdeosumat(linkki, linkki)

    o, *_ = tarkista("Te\u200bksti on\u2060 tässä. Hinta 23\u00a0500 € ja 👨\u200d👩.")
    assert [x[4] for x in o if x[1] == "K10"] == ["U+200B", "U+2060"], o


def selftest():
    ai = ("# Kattava Katsaus Moderniin Kehitykseen\n\n"
          "On syytä huomata, että tekoäly tulee olemaan merkittävässä roolissa — erityisesti 2025-04-03 alkaen. "
          "Alusta ei pelkästään säästä aikaa, vaan myös parantaa laatua. Hinta on €29.90 eli 2.5 % halvempi. "
          "Haasteista huolimatta tulevaisuus näyttää valoisalta. Toivottavasti tästä oli apua!\n")
    o, _t, _v, _s = tarkista(ai)
    tunnukset = {x[2] for x in o}
    for odotettu in ("K1", "K5", "K3", "K6", "K7", "12", "23", "26", "24", "30", "42", "19"):
        assert odotettu in tunnukset, (odotettu, sorted(tunnukset))
    vahvat, huolto = raportti(ai).split("## Kielenhuolto")
    assert "#12 " in huolto and "#12 " not in vahvat and "#23 " in vahvat, raportti(ai)

    ihminen = ("Kävin eilen kaupassa. Maito oli loppu, joten ostin piimää – ei sama asia, mutta kelpaa. "
               "Kassalla jono oli pitkä. Lopulta pääsin kotiin vasta kuudelta, ja koira odotti ovella.\n\n"
               "Tiistaina menen uudestaan. Hinta oli 2,49 € ja päiväys 3.4.2025.\n")
    o, _t, _v, _s = tarkista(ihminen)
    vahvat = [x for x in o if x[1] in ("A",) or x[1].startswith("K")]
    assert not vahvat, vahvat

    koodi = "Teksti.\n\n```\nx = \"—\" # tulee olemaan\n```\n\n`€5` ja https://a.fi/x—y\n"
    o, _t, _v, _s = tarkista(koodi)
    assert not o, o

    assert otsikko_isoilla("## Varhainen Elämä Ja Koulutus")
    assert not otsikko_isoilla("## Varhainen elämä ja koulutus")
    assert not otsikko_isoilla("## Turun Yliopisto")
    malli = ("Kun kevät tulee, piha herää. Se tarvitsee vettä, valoa ja huolellista hoitoa. "
             "Kun maa lämpenee, kylvä siemenet rauhassa. Hyvä piha ei ole sattumaa, vaan pitkäjänteistä työtä. "
             "Muista yksi asia: jokainen kasvi kaipaa tilaa, vettä ja aikaa. Kun arki painaa, pelkkä kastelu riittää. ") * 3
    p = profiili(malli)
    assert sum(yli for *_x, yli in p) >= 7, p
    assert profiili("Lyhyt teksti. Ei riitä.") is None
    selftest_vertailut()
    print("selftest ok")


def lue(polku):
    if polku == "-":
        return sys.stdin.read()
    with open(polku, encoding="utf-8-sig") as f:
        return f.read()


def utf8():
    """Windowsin oletusmerkistö ei tunne kaikkia tulosteen merkkejä."""
    for virta in (sys.stdin, sys.stdout, sys.stderr):
        virta.reconfigure(encoding="utf-8")


def main():
    utf8()
    args = sys.argv[1:]
    if args == ["--selftest"]:
        selftest()
    elif len(args) == 3 and args[0] == "--vertaa":
        print(vertailuraportti(lue(args[1]), lue(args[2])))
    elif len(args) == 3 and args[0] == "--lahde":
        print(lahderaportti(lue(args[1]), lue(args[2])))
    elif len(args) == 1 and (args[0] == "-" or not args[0].startswith("-")):
        print(raportti(lue(args[0])))
    else:
        print(__doc__.strip())
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
