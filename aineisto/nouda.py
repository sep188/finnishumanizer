"""Valitse ehdokkaat URL:n perusteella ja nouda vain niiden riviryhmät FineWeb-2:sta."""

import duckdb, random, collections as C, json, sys, time, os
from concurrent.futures import ThreadPoolExecutor
import pyarrow.parquet as pq, fsspec
from url import cdn

K = [  # laji, url-ehto, poissulku, enintään/verkkotunnus, enintään/tiedosto, harvinainen
    (
        "lukio",
        "//(www\\.)?(inspos\\.fi|[^/]*lukio[^/]*lehti[^/]*|otaniemenlukionverkkolehti\\.fi)/|lukiolai[^/]*(nakokulma|essee|kirjoitus)|/(aidinkielen-)?essee[^/]*lukio",
        "kategoria|category|/tag/",
        999,
        400,
        1,
    ),
    ("opiskelija", "esseepankki\\.proakatemia\\.fi/.|y-akatemia\\.fi/esseet/.", "category|/page/|/tag/", 70, 75, 1),
    (
        "akateeminen",
        "//(www\\.)?(journal\\.fi/.*/article/view|ennenjanyt\\.net/.|elore\\.|duodecimlehti\\.fi/.|laakarilehti\\.fi/tieteessa|tieteessatapahtuu\\.fi/.|alueymparisto|avainlehti|aikuiskasvatus\\.fi/.|lahikuva|widerscreen\\.fi/.|historiallinenaikakauskirja|kielikello\\.fi/.|virittaja|jargonia|agricolaverkko\\.fi/review)",
        "kategoria|category|/tag/",
        25,
        90,
        1,
    ),
    (
        "raportti",
        "stat\\.fi/til/.*(kat|tie)_|bofit\\.fi/fi/seuranta|tilastoraportti|toimintakertomus|vuosikertomus|loppuraportti|hankeraportti|vuosikatsaus|osavuosikatsaus|thl\\.fi/.*tilasto|luke\\.fi/.*tilasto",
        "ottelu|liiga|docplayer|mtv\\.fi",
        12,
        90,
        1,
    ),
    ("mielipide", "/lukijalta[/-]|/lukijoilta[/-]|yleisonosasto|yleisolta/|mielipidekirjoitu|/mielipide/lukij", "aihe/|/tag/|laheta|laita", 14, 110, 0),
    (
        "virallinen",
        "//(www\\.)?([^/]*ministerio\\.fi|vero\\.fi|kela\\.fi|eduskunta\\.fi|finlex\\.fi|poliisi\\.fi|oikeus\\.fi|avi\\.fi|te-palvelut\\.fi|tietosuoja\\.fi|valtioneuvosto\\.fi|traficom\\.fi|thl\\.fi|ruokavirasto\\.fi|[^/]*kunta\\.fi|dvv\\.fi|migri\\.fi|kkv\\.fi|valvira\\.fi|tukes\\.fi|vnk\\.fi|vm\\.fi|stm\\.fi|okm\\.fi|minedu\\.fi)/.",
        "tag/|haku|search",
        8,
        110,
        0,
    ),
    (
        "blogi",
        "//[^/]*(blogspot\\.|vuodatus\\.net|wordpress\\.com|lily\\.fi|rantapallo\\.fi|bloggaaja\\.fi|blogit\\.)[^/]*/.*[a-z]",
        "/tag/|/search|/category|archive|/label/",
        1,
        330,
        0,
    ),
    ("foorumi", "keskustelu\\.suomi24\\.fi/t/|vauva\\.fi/keskustelu/\\d|//(foorumi|keskustelu)\\.[^/]+/.", "page=|members|login", 15, 70, 0),
    (
        "asia",
        "//(www\\.)?(yle\\.fi/uutiset|tiede\\.fi/artikkeli|tiedetuubi\\.fi/.|[a-z-]+\\.fi/[^?]*[a-z]+-[a-z]+-[a-z]+)",
        "mielipide|kolumni|blog|lukijalta|kauppa|tuote|tag/|category|keskustelu",
        1,
        330,
        0,
    ),
]


def yksi(n):
    ulos = f"teksti/{n}.jsonl"
    if os.path.exists(ulos):
        return n, "oli"
    t0 = time.time()
    c = duckdb.connect()
    c.execute("set threads=2; set memory_limit='1GB'")
    rnd = random.Random(n)
    ryhmat = set()
    valitut = {}
    for laji, rx, pois, dmax, tmax, harva in K:
        rivit = c.execute(
            f"select rivi,url,pvm,ls,mh,regexp_extract(lower(url),'//(?:www\\.)?([^/]+)',1) from 'url/{n}.parquet' where regexp_matches(lower(url),'{rx}') and not regexp_matches(lower(url),'{pois}') and ls>0.99"
        ).fetchall()
        rnd.shuffle(rivit)
        rivit.sort(key=lambda r: 0 if harva else r[0] // 1000 not in ryhmat)
        d = C.Counter()
        k = 0
        for r in rivit:
            if k >= tmax:
                break
            if r[0] in valitut or d[r[5]] >= dmax or not harva and r[0] // 1000 not in ryhmat:
                continue
            valitut[r[0]] = (laji, *r[1:])
            ryhmat.add(r[0] // 1000)
            d[r[5]] += 1
            k += 1
    u = cdn(n)
    loc = __import__("threading").local()

    def ryhma(g):
        if not hasattr(loc, "pf"):
            loc.pf = pq.ParquetFile(fsspec.filesystem("http").open(u, block_size=2**20, cache_type="readahead"))
        for y in range(3):
            try:
                t = loc.pf.read_row_group(g, columns=["text"]).column(0)
                break
            except Exception:
                if y == 2:
                    return []
                time.sleep(1)
                del loc.pf
                loc.pf = pq.ParquetFile(fsspec.filesystem("http").open(u, block_size=2**20, cache_type="readahead"))
        return [dict(zip(("laji", "url", "pvm", "ls", "mh", "d"), valitut[i]), t=t[i % 1000].as_py()) for i in valitut if i // 1000 == g]

    with ThreadPoolExecutor(12) as ex, open(ulos + ".osa", "w") as f:
        m = 0
        for o in ex.map(ryhma, sorted(ryhmat)):
            for x in o:
                f.write(json.dumps(x, ensure_ascii=False) + "\n")
                m += 1
    os.rename(ulos + ".osa", ulos)
    return n, len(ryhmat), m, round(time.time() - t0), dict(C.Counter(v[0] for v in valitut.values()))


if __name__ == "__main__":
    os.makedirs("teksti", exist_ok=True)
    with ThreadPoolExecutor(3) as ex:
        for r in ex.map(yksi, sys.argv[1:]):
            print(*r, flush=True)
