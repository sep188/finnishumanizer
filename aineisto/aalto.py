"""Hae Aalto-yliopiston avoimet kandidaatintyöt ennen 1.1.2023. Suljetut (401) ohitetaan. Aja työkansiossa."""

import re, json, time, subprocess, html, os, random


def curl(u, *a):
    return subprocess.run(["curl", "-sL", "-m", "90", *a, u], capture_output=True)


L = "opin/aalto.lista.json"


def kentat(r, *polku):
    o = r
    for p in polku:
        m = re.search(rf'<element name="{p}">(.*)', o, re.S)
        if not m:
            return []
        o = m[1]
    return [html.unescape(v) for v in re.findall(r'<field name="value">([^<]*)', o)[:3]]


if not os.path.exists(L):
    out = []
    off = 0
    while off < 23700:
        x = curl(f"https://aaltodoc.aalto.fi/server/oai/request?verb=ListRecords&resumptionToken=xoai///com_123456789_1/{off}").stdout.decode("utf8", "replace")
        for r in x.split("<record>")[1:]:
            pdf = next((u for n, u in re.findall(r'<field name="name">([^<]*\.pdf)</field>.*?<field name="url">([^<]*)', r, re.S)), None)
            out.append(
                dict(
                    id=re.search(r"<identifier>([^<]+)", r)[1],
                    pvm=(kentat(r, "date", "issued") or [""])[0],
                    saatavilla=(kentat(r, "date", "accessioned") or [""])[0][:10],
                    kieli=(kentat(r, "language", "iso") or [""])[0],
                    oikeudet=(kentat(r, "rights") or [""])[0],
                    ala=(kentat(r, "contributor", "school") or [""])[0],
                    pdf=pdf,
                )
            )
        off += 1600
        time.sleep(3)
    json.dump(out, open(L, "w"), ensure_ascii=False)
import collections as C

o = json.load(open(L))
print(len(o), C.Counter(x["saatavilla"][:4] for x in o), C.Counter(x["kieli"] for x in o), sum(bool(x["pdf"]) for x in o), flush=True)
o = [x for x in o if x["pdf"] and x["kieli"].startswith("fi") and "2000" < x["saatavilla"] < "2023"]
print("aalto kelpaa", len(o), flush=True)
ulos = "opin/aalto.jsonl"
valmiit = {json.loads(r)["id"] for r in open(ulos)} if os.path.exists(ulos) else set()
random.Random(6).shuffle(o)
o.sort(key=lambda x: not re.search("Kauppa|Taite", x["ala"]))
n = v = 0
for x in o:
    if n >= 400 or v > 150:
        break
    if x["id"] in valmiit:
        n += 1
        continue
    t0 = time.time()
    x["pdf"] = "https://aaltodoc.aalto.fi/server/api/core/bitstreams/" + re.search(r"bitstreams/([0-9a-f-]+)", x["pdf"])[1] + "/content"
    curl(x["pdf"], "-o", "opin/aalto.pdf")
    t = subprocess.run(["pdftotext", "-layout", "-enc", "UTF-8", "opin/aalto.pdf", "-"], capture_output=True, text=True).stdout
    if len(t) > 8000:
        open(ulos, "a").write(json.dumps({**x, "teksti": t}, ensure_ascii=False) + "\n")
        n += 1
        v = 0
    else:
        v += 1
    if os.path.exists("opin/aalto.pdf"):
        os.remove("opin/aalto.pdf")
    time.sleep(max(0, 2.5 - (time.time() - t0)))
print("aalto valmis", n)
