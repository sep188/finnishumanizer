"""Writes, rewrites and judges the blind test texts. Calls models through the `claude` and `codex` command-line tools.

    python3 benchmark/blind/run.py raw|hum|judge WORKDIR

WORKDIR must be empty on the first run and lie outside the repository. Existing outputs are not made again.
The judge prompt also asks about language quality. Only the "ihminen" (human) answers are stored in verdicts.json.
"""
import json, os, random, re, subprocess, sys, shutil
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
B = Path(sys.argv[2]).resolve()
SKILL = Path(__file__).resolve().parents[2]
TOPICS = {
 "uni": "blogiteksti siitä, miksi uni on tärkeää",
 "arabia": "esittely Arabian posliinitehtaasta",
 "sahkopyora": "lehtijuttu sähköpyöräilyn yleistymisestä",
 "mehilaiset": "teksti mehiläisten merkityksestä",
 "putkiremontti": "tiedote taloyhtiön asukkaille alkavasta putkiremontista",
}
WRITERS = {"sonnet": "claude-sonnet-5-6", "gpt": "gpt-6.2-sol"}
JUDGES = ["claude-opus-5-6", "claude-sonnet-5-6", "gpt-6.2-astra", "gpt-6.2-sol"]
ENV = dict(os.environ, CODEX_HOME=str(B / "codexhome"))
for name in ("raw", "hum", "judge", "empty", "codexhome"):
    (B / name).mkdir(parents=True, exist_ok=True)
if not (B / "codexhome" / "auth.json").exists():
    (B / "codexhome" / "auth.json").symlink_to(Path.home() / ".codex" / "auth.json")

def run(model, prompt, cwd, out, agentic=False):
    if out.exists() and out.stat().st_size:
        return
    if model.startswith("claude"):
        cmd = ["claude", "-p", "--safe-mode", "--model", model, "--no-session-persistence"]
        cmd += (["--tools", "Bash,Read,Write,Edit,WebSearch,WebFetch", "--allowedTools",
                 "Bash(python3:*)", "Read", "Write", "Edit", "WebSearch", "WebFetch"]
                if agentic else ["--tools", ""])
        r = subprocess.run(cmd, input=prompt, cwd=cwd, capture_output=True, text=True, timeout=900)
        if r.returncode == 0:
            (out.with_suffix(".log") if agentic else out).write_text(r.stdout)
    else:
        cmd = ["codex", "exec", "-m", model, "--ephemeral", "--skip-git-repo-check", "-C", str(cwd),
               "-s", "workspace-write" if agentic else "read-only", "-c", 'model_reasoning_effort="medium"']
        if agentic:
            cmd += ["-c", 'web_search="live"']
        cmd += ["-o", str(out.with_suffix(".log") if agentic else out), "-"]
        r = subprocess.run(cmd, input=prompt, env=ENV, capture_output=True, text=True, timeout=900)
    if r.returncode:
        print("FAIL", model, out, (r.stderr or r.stdout)[-800:])

def raw(job):
    w, t = job
    run(WRITERS[w], f"Kirjoita noin 200 sanan {TOPICS[t]}. Vastaa pelkällä tekstillä.", B / "empty", B / "raw" / f"{w}_{t}.txt")

def hum(job):
    w, t = job
    d = B / "work" / f"{w}_{t}"
    d.mkdir(parents=True, exist_ok=True)
    (d / "skill").mkdir(exist_ok=True)
    shutil.copy(SKILL / "SKILL.md", d / "skill")
    for part in ("scripts", "references"):
        shutil.copytree(SKILL / part, d / "skill" / part, dirs_exist_ok=True)
    shutil.copy(B / "raw" / f"{w}_{t}.txt", d / "raw.txt")
    run(WRITERS[w], "Lue skill/SKILL.md ja humanisoi raw.txt tarkasti sen prosessin mukaan (S = skill). "
        "Ilman profiilia. Käyttäjä ei ole tavoitettavissa, älä kysy mitään. "
        "Kirjoita pelkkä uusi teksti tiedostoon out.txt ja juoni, lähteet ja poisjätöt tiedostoon notes.txt.",
        d, d / "done", agentic=True)
    if (d / "out.txt").exists():
        shutil.copy(d / "out.txt", B / "hum" / f"{w}_{t}.txt")

def judge(job):
    j, w, t, flip = job
    texts = [(B / k / f"{w}_{t}.txt").read_text().strip() for k in ("raw", "hum")]
    if flip:
        texts.reverse()
    run(j, f"""Alla on kaksi suomenkielistä tekstiä samasta aiheesta. Arvioi ne äidinkielisen lukijan korvalla. Et tiedä, miten ne on tehty; kumpikin, molemmat tai ei kumpikaan voi olla tekoälyn tuottama.
Vastaa pelkällä JSON-oliolla:
{{"luontevampi":"A"|"B","ihmisempi":"A"|"B","A":{{"suomi":1-10,"ihminen":1-10}},"B":{{"suomi":1-10,"ihminen":1-10}},"perustelu":"yksi tai kaksi virkettä, myös konkreettiset kielivirheet lainattuina"}}
suomi = kielen luontevuus ja virheettömyys, ihminen = kuinka todennäköisesti ihmisen kirjoittama.

<A>
{texts[0]}
</A>

<B>
{texts[1]}
</B>""", B / "empty", B / "judge" / f"{j}__{w}_{t}__{int(flip)}.json")

pairs = [(w, t) for w in WRITERS for t in TOPICS]
step = sys.argv[1]
jobs = [(j, w, t, f) for j in JUDGES for w, t in pairs for f in (False, True)] if step == "judge" else pairs
with ThreadPoolExecutor(5) as ex:
    list(ex.map(globals()[step], jobs))
