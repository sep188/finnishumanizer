"""Calculates the results from the stored texts and scans and writes benchmark/RESULTS.md. Works offline.

    python3 benchmark/report.py
"""
import importlib.util
import json
import re
from math import comb
from pathlib import Path
from statistics import mean, pstdev

HERE = Path(__file__).resolve().parent
_sp = importlib.util.spec_from_file_location("tarkista", HERE.parent / "scripts" / "tarkista.py")
T = importlib.util.module_from_spec(_sp)
_sp.loader.exec_module(T)

ERRORS = {
    "number changes": (re.compile(r"(?m)(?<!\d)(?!^\d+[.)]\s)\d+"), lambda m: str(int(m.group()) + 1)),
    "name changes": (re.compile(r"(?<=[a-zåäö,] )[A-ZÅÄÖ][a-zåäö]{2,}"), lambda m: "Xerxes"),
    "negation disappears": (re.compile(r"\b(?:ei|en|eivät|emme|et|älä) ", re.I), lambda m: ""),
    "hedge disappears": (re.compile(r"\b(?:ehkä|noin|lähes|yleensä|usein|voi|voivat|saattaa) ", re.I), lambda m: ""),
}


def data():
    return json.loads((HERE / "results.json").read_text(encoding="utf-8"))


def read(row, kind):
    return (HERE / "rewrite" / f"{row['file']}_{kind}.txt").read_text(encoding="utf-8")


def measure(text):
    hits = T.tarkista(text)[0]
    lengths = [len(s.split()) for s in T.virkkeet(text)]
    words = len(text.split())
    return {"Words": words, "Sentences": len(lengths), "Variation of sentence length": pstdev(lengths) / mean(lengths),
            "Longest sentence, words": max(lengths), "Numbers per 100 words": 100 * len(re.findall(r"\d+(?:[ ,.–]\d+)*", text)) / words,
            "Writing convention and pattern hits": sum(o[1][0] in "KAB" for o in hits)}


def percent(x):
    return "–" if x is None else f"{x:.0f}%"


def detectors(d):
    pairs = [r for r in d["texts"] if not r["hand_corrected"]] + d["pangram"]["runs"]
    raw, edited = (round(mean(r[k] for r in pairs)) for k in ("raw", "edited"))
    return [f"Tested in several AI scanners, **the average AI share fell from {raw}% to {edited}%** when the texts were rewritten, "
            f"a drop of {raw - edited} percentage points.", "",
            "Some scanners are not reliable for Finnish, so this is weak evidence."]


def error_test(texts):
    out = {}
    for name, (rx, replace) in ERRORS.items():
        total = found = 0
        for t in texts:
            for m in rx.finditer(t):
                total += 1
                found += bool(T.vertaa(t, t[:m.start()] + replace(m) + t[m.end():]))
        out[name] = (found, total)
    return out


def share(a, b):
    return f"{a}/{b} ({100 * a / b:.0f}%)" if b else "–"


def verdicts():
    return json.loads((HERE / "blind" / "verdicts.json").read_text(encoding="utf-8"))


def blind_row(label, rows):
    n = len(rows)
    chosen = sum(r["more_human"] == "rewritten" for r in rows)
    return (f"| {label} | {chosen}/{n} ({100 * chosen / n:.0f}%) | "
            f"{mean(r['raw'] for r in rows):.1f} | {mean(r['rewritten'] for r in rows):.1f} |")


def blind_table(label, groups):
    return [f"| {label} | Rewrite judged more human | Raw, 1–10 | Rewritten, 1–10 |", "|---|---|---|---|",
            *(blind_row(name, rows) for name, rows in groups)]


def blind_headline(d):
    rows = d["verdicts"]
    chosen = sum(r["more_human"] == "rewritten" for r in rows)
    return (f"In a blind pairwise test, **the rewritten text was judged more likely human-written in {chosen}/{len(rows)} "
            f"({100 * chosen / len(rows):.0f}%)** of the judgements, and the mean human-likeness score rose from "
            f"{mean(r['raw'] for r in rows):.1f} to {mean(r['rewritten'] for r in rows):.1f} on a scale of 1–10.")


def blind():
    d = verdicts()
    rows = d["verdicts"]

    def by(key, value):
        return [r for r in rows if r[key] == value]

    pairs = [[r for r in rows if r["writer"] == w and r["topic"] == t] for w in d["writers"] for t in d["topics"]]
    share_of = [mean(r["more_human"] == "rewritten" for r in p) for p in pairs]
    wins, losses = sum(x > 0.5 for x in share_of), sum(x < 0.5 for x in share_of)
    n = wins + losses
    p_value = min(1.0, 2 * sum(comb(n, k) for k in range(max(wins, losses), n + 1)) / 2 ** n)
    second = mean((r["more_human"] == "rewritten") == (r["rewrite_position"] == "B") for r in rows)
    writers = ", ".join(f"`{m}`" for m in d["writers"].values())
    judges = ", ".join(f"`{m}`" for m in d["judges"])
    return ["## Blind test of human-likeness", "", blind_headline(d), "",
            "### Method", "",
            f"- **Date:** {d['date']}, process version 7.0.0.",
            f"- **Writers:** {writers}. Each wrote a text of about 200 Finnish words on {len(d['topics'])} topics without the skill, "
            "then rewrote its own text with it, without a style profile and without asking the user anything.",
            f"- **Judges:** {judges}. Language models, no human readers.",
            f"- **Design:** {len(pairs)} raw and rewritten pairs. Every judge saw every pair twice, in both orders, "
            f"each time in a fresh session ({len(rows)} judgements). The judges were not told how either text was made.",
            "- **Outcome:** which of the two texts is more likely written by a human (forced choice), and a score of 1–10 for each.",
            "- **Isolation:** no project or user instructions were loaded when the raw texts were written or judged.", "",
            "### Results", "",
            *blind_table("Writer of the pair", [*((f"`{m}`", by("writer", w)) for w, m in d["writers"].items()), ("**All**", rows)]), "",
            *blind_table("Judge", [(f"`{j}`", by("judge", j)) for j in d["judges"]]), "",
            *blind_table("Topic", [(name, by("topic", t)) for t, name in d["topics"].items()]), "",
            f"The majority of judgements favoured the rewrite in {wins} of {len(pairs)} pairs "
            f"(exact two-sided sign test on pairs, p = {p_value:.3f}). The text shown second was chosen in {100 * second:.0f}% of the judgements.", "",
            "### Threats to validity", "",
            "- The judges are language models, and two of the four are also writers. Their idea of human writing may differ from that of Finnish readers.",
            "- Ten pairs from one run each. The judgements of one pair are not independent, so the sign test uses pairs.",
            "- The rewrite changes the content and adds facts, so the judges may react to the detail rather than the style. The added facts were not verified.",
            "- The test measures how human a text reads, not whether it is better Finnish or still does the job asked for.", "",
            "Texts, the rewriter's notes with sources, the judgements and the script are in [blind/](blind/)."]


def report():
    d = data()
    rows = d["texts"]
    out = ["# Results", "", "Generated by `benchmark/report.py`. Do not edit by hand.", "",
           f"These results are for the rewriting process of version 7.0.0, measured on {d['date']}. "
           "The blind test comes first and names its own models. In the sections after it, "
           f"raw texts were written by `{d['models']['raw']}` without the skill and rewritten by `{d['models']['rewrite']}` with it.", "",
           "**What has not been tested:** no human readers. These results do not show that the rewritten text is better Finnish.", "",
           *blind(), "",
           "## AI detectors", "", *detectors(d), "",
           "## What changes in the text", "", f"Means of the {len(rows)} text pairs.", "",
           "| Measure | Raw AI text | Rewritten |", "|---|---|---|"]
    before, after = ([measure(read(r, kind)) for r in rows] for kind in ("raw", "edited"))
    for key in before[0]:
        a, b = (mean(x[key] for x in m) for m in (before, after))
        digits = 2 if key.startswith("Variation") else 1
        out.append(f"| {key} | {a:.{digits}f} | {b:.{digits}f} |")
    out += ["", "## What is left out", "",
            "The process keeps one storyline, so it drops content and adds facts from sources. Check both before using a rewritten text.", "",
            "| Topic | Left out of the original | Sources of added facts |", "|---|---|---|",
            *(f"| {r['topic']} | {r['left_out']} | " + ", ".join(f"[{i}]({u})" for i, u in enumerate(r["sources"], 1)) + " |" for r in rows), "",
            "## Are errors caught?", "",
            "One error at a time was added to the rewritten texts, and `--vertaa` was run on each. This tests the script, not the facts in the texts.", "",
            "| Error | Found |", "|---|---|"]
    v = error_test([read(r, "edited") for r in rows])
    out += [f"| {k} | {share(*x)} |" for k, x in v.items()]
    out.append(f"| **Total** | **{share(sum(x[0] for x in v.values()), sum(x[1] for x in v.values()))}** |")
    out += ["", "## Limitations", "",
            "- One run per text and few texts.",
            "- Some texts were made with slightly earlier builds of the process.",
            "- Scanner scores say a only a little about quality."]
    return "\n".join(out) + "\n"


if __name__ == "__main__":
    (HERE / "RESULTS.md").write_text(report(), encoding="utf-8")
    print(report())
