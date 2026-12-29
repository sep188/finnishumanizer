"""Hae kandidaatintyöt OAI-rajapinnasta ja PDF:t palvelimen viivettä noudattaen. Tulos: teksti + metadata, PDF poistetaan."""

import re, sys, time, json, html, subprocess, random, os

nimi, oai, setti, viive, maara = sys.argv[1], sys.argv[2], sys.argv[3], float(sys.argv[4]), int(sys.argv[5])


def curl(u, *a):
    return subprocess.run(["curl", "-sL", "-m", "90", *a, u], capture_output=True)


def listaa():
    out = []
    for v in range(2016, 2023):
        u = f"{oai}?verb=ListRecords&metadataPrefix=kk&set={setti}&from={v}-01-01&until={v}-12-31"
        s = 0
        while u and s < 6:
            x = curl(u).stdout.decode("utf8", "replace")
            s += 1
            for r in x.split("<record>")[1:]:
                f = lambda e, q=None: [html.unescape(w) for w in re.findall(r'element="%s"%s [^>]*?value="([^"]*)"' % (e, f' qualifier="{q}"' if q else ""), r)]
                t = re.search(r'bundle="ORIGINAL" href="([^"]+)"[^>]*type="application/pdf" size="(\d+)"', r)
                if t and int(t[2]) < 8e6:
                    out.append(
                        dict(
                            id=re.search(r"<identifier>([^<]+)", r)[1],
                            kerätty=re.search(r"<datestamp>([^<]+)", r)[1][:10],
                            pvm=(f("date", "thesis") or f("date", "issued") or [""])[0],
                            saatavilla=(f("date", "available") or f("date", "accessioned") or [""])[0][:10],
                            kieli=(f("language", "iso") or f("language") or [""])[0],
                            louhinta=(f("permission", "mining") or [""])[0],
                            oikeudet=(f("rights") or [""])[0][:200],
                            ala=(f("contributor", "faculty") or f("contributor", "studysubject") or [""])[0],
                            pdf=html.unescape(t[1]),
                        )
                    )
            m = re.search(r"<resumptionToken[^>]*>([^<]+)", x)
            u = f"{oai}?verb=ListRecords&resumptionToken={m[1]}" if m else None
            time.sleep(1)
    return out


L = f"opin/{nimi}.lista.json"
if not os.path.exists(L):
    json.dump(listaa(), open(L, "w"), ensure_ascii=False)
o = [
    x
    for x in json.load(open(L))
    if x["kieli"].startswith("fi")
    and x["saatavilla"][:4].isdigit()
    and x["saatavilla"] < "2023"
    and (nimi != "trepo" or x["louhinta"] == "Mining permission given")
]
print(nimi, "kelpaa", len(o), flush=True)
random.Random(6).shuffle(o)
laskuri = {}
for x in o:
    laskuri[x["ala"]] = laskuri.get(x["ala"], 0) + 1
    x["_j"] = laskuri[x["ala"]]
o.sort(key=lambda x: x["_j"])
n = 0
ulos = f"opin/{nimi}.jsonl"
valmiit = {json.loads(r)["id"] for r in open(ulos)} if os.path.exists(ulos) else set()
for x in o:
    if n >= maara:
        break
    if x["id"] in valmiit:
        n += 1
        continue
    t0 = time.time()
    p = f"opin/{nimi}.pdf"
    curl(x["pdf"], "-o", p)
    t = subprocess.run(["pdftotext", "-layout", "-enc", "UTF-8", p, "-"], capture_output=True, text=True).stdout if os.path.exists(p) else ""
    if len(t) > 8000:
        with open(ulos, "a") as f:
            f.write(json.dumps({**x, "teksti": t}, ensure_ascii=False) + "\n")
        n += 1
    if os.path.exists(p):
        os.remove(p)
    time.sleep(max(0, viive - (time.time() - t0)))
print(nimi, "valmis", n)
