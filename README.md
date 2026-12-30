# finnishumanizer

**finnishumanizer** is a skill for Claude Code and Codex that rewrites AI-written Finnish so that its structure, rhythm and level of detail are close to human written texts, to make it harder for ai detectors to flag. It does not patch sentences. It picks one storyline, collects precise facts about it and writes the text again.

<p align="center">
  <img src="assets/example.png" alt="A Finnish text about remote work before and after rewriting. A small Pangram gauge reads AI written before and Human written after." width="100%">
</p>

<p align="center">
  <a href="https://github.com/sep188/finnishumanizer/actions/workflows/tests.yml"><img src="https://github.com/sep188/finnishumanizer/actions/workflows/tests.yml/badge.svg" alt="Test status"></a>
  <a href="CHANGELOG.md"><img src="https://img.shields.io/badge/version-7.1.0-1f6feb" alt="Version 7.1.0"></a>
  <a href="#requirements"><img src="https://img.shields.io/badge/python-3.10%2B-1f6feb" alt="Python 3.10 or newer"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-1f6feb" alt="MIT license"></a>
</p>

<p align="center">
  <a href="#installation">Installation</a> ·
  <a href="#usage">Usage</a> ·
  <a href="#features">Features</a> ·
  <a href="#blind-test-of-human-likeness">Benchmark</a> ·
  <a href="#how-it-works">How it works</a> ·
  <a href="#limitations">Limitations</a>
</p>


- **One storyline, real facts.** New facts come only from sources the skill has checked, or from you.
- **Nothing changes silently.** You get a list of what was added, where it came from and what was left out.
- **Structure from real texts.** Sentence and paragraph lengths follow a randomly drawn human text, and the result is checked against 9,371 Finnish texts archived before 2023.

> [!IMPORTANT]
> A rewrite usually drops part of the original content. Read the list of omissions before you use the text.

Test results and their limits are under [Benchmark](#blind-test-of-human-likeness).

## Installation

### Claude Code plugin

```text
/plugin marketplace add sep188/finnishumanizer
/plugin install finnishumanizer@finnishumanizer
```

### Manual

The same commands work on Linux, macOS and Windows (PowerShell).

```bash
# Claude Code
git clone https://github.com/sep188/finnishumanizer.git "$HOME/.claude/skills/finnishumanizer"

# Codex
git clone https://github.com/sep188/finnishumanizer.git "$HOME/.agents/skills/finnishumanizer"
```

### Updating

| Installed as | Command |
|---|---|
| Plugin | `claude plugin marketplace update finnishumanizer`, then `claude plugin update finnishumanizer@finnishumanizer` |
| Manual, Claude Code | `git -C "$HOME/.claude/skills/finnishumanizer" pull` |
| Manual, Codex | `git -C "$HOME/.agents/skills/finnishumanizer" pull` |

### Requirements

- Linux, macOS or Windows.
- Python 3.10 or newer. No Python packages are needed. On Windows, install it from [python.org](https://www.python.org/downloads/) and use `py -3` in place of `python3` in the commands below.
- Optional: [Voikko](https://voikko.puimula.org/) for inflection and vocabulary metrics. Everything else works without it, so you can skip it on Windows and macOS.

```bash
sudo dnf install python3-libvoikko voikko-fi   # Fedora
sudo apt install python3-libvoikko voikko-fi   # Debian and Ubuntu
```

## Usage

```text
/finnishumanizer <your text>
```

The skill returns the new text, its storyline in one sentence, the added facts with their sources, the omissions and any points left open. When installed as a plugin, the command is `/finnishumanizer:finnishumanizer`. In Codex, write `$finnishumanizer <your text>`.

| You want to | Say |
|---|---|
| Rewrite an AI text | `/finnishumanizer <text>` |
| See the findings without changes | "Analysoi tämä teksti" |
| Correct a text you wrote yourself | Say that it is your own. Only errors are fixed, and other ideas come as a list. |
| Use your own style | "Lisää tyyliprofiiliin", see [Personal style profile](#personal-style-profile) |


## Example

**Before**

> Shanghailainen matkatoimisto CTrip, nykyinen Trip.com, harkitsi aikoinaan puhelinkeskuksensa työntekijöiden siirtämistä etätöihin. Johtoa kuitenkin arvelutti, että kotona ruvettaisiin laiskottelemaan. Asiaa päätettiin vuonna 2010 testata yhdeksän kuukauden kokeella.
>
> Vapaaehtoiset jaettiin kahteen ryhmään sen mukaan, oliko heidän syntymäpäivänsä parillinen vai pariton. Näin arpa ratkaisi, kuka jäi toimistolle ja kuka siirtyi kotiin. Kotiryhmäläiset tekivät viikossa neljä vuoroa kotona ja yhden toimistolla, joten keskimäärin 80 minuutin päivittäinen työmatka jäi useimpina päivinä pois. Kotona oli myös hiljaisempaa, ja asiakkaat kuulivat paremmin.
>
> Kaikille järjestely ei silti sopinut, sillä osa tunsi olonsa yksinäiseksi. Kun paikan sai syyskuussa 2011 valita itse, noin puolet kotiryhmästä palasi toimistolle. Tärkein syy oli pelko eristyksiin jäämisestä.
>
> Noin kymmenen vuotta myöhemmin yhtiö kokeili mallia, jossa keskiviikko ja perjantai olivat kotipäiviä. Puolen vuoden aikana kotipäiviä saaneet irtisanoutuivat kolmanneksen harvemmin kuin muut, ja käytäntö laajennettiin koko yhtiöön. Kahden kotipäivän malli säilytti yhteyden työkavereihin kolmena päivänä viikossa, mikä oli aivan toisenlainen asetelma kuin ensimmäisen kokeen lähes kokonaan kotona tehty työviikko.

**After**

> Shanghailaisen matkatoimiston CTripin johto harkitsi puhelinkeskuksen työntekijöiden päästämistä etätöihin, mutta pelkäsi heidän laiskottelevan kotona. Vuonna 2010 johto päätti kokeilla etätöitä.
>
> Etätöihin ilmoittautuneiden kesken pidettiin arvonta, jossa hallituksen puheenjohtaja James Liang veti uurnasta pingispallon. Se lähetti kotiin parillisena päivänä syntyneet. Muut jäivät toimistolle.
>
> Kotiin lähteneet tekivät neljä vuoroa viikossa omassa huoneessaan ja viidennen toimistolla, ja kun keskimäärin 80 minuutin päivittäinen työmatka jäi kotipäivinä pois, perheen asiat ehti joskus hoitaa lähtemättä töistä aikaisemmin.
>
> Asiakkaatkin kuuli puhelimessa paremmin, koska kotona oli hiljaisempaa kuin toimistolla, eikä heitä tarvinnut niin usein pyytää toistamaan sanomaansa.
>
> Muutaman kuukauden päästä osalle tuli kotona yksinäistä ja mieli teki takaisin toimistolle, mutta CTrip ei antanut vaihtaa paikkaa ennen kuin yhdeksän kuukauden koe oli ohi.
>
> Kokeen jälkeen, syyskuussa 2011, paikan sai valita itse. Noin puolet kotiin arvotuista tuli saman tien takaisin toimistolle, vaikka työmatkoihin alkoi taas mennä aikaa ja rahaa. Tärkein syy oli haastattelujen mukaan pelko jäädä kotona eristyksiin.
>
> Kymmenen vuotta myöhemmin CTrip, nyt nimeltään Trip.com, kokeili etätyötä uudestaan. Tällä kertaa etätöitä sai tehdä keskiviikkoisin ja perjantaisin. Puolen vuoden aikana kotipäiviä saaneista irtisanoutui kolmanneksen pienempi osa kuin niistä, jotka kävivät toimistolla joka päivä, ja kokeen jälkeen johtoryhmä äänesti samat kotipäivät yhtiön kaikille työntekijöille.

A worked example, with the storyline, the chain of facts and the omissions, is at the end of the [pattern list](references/patterns.md).

## Features

- **One process for every text.** There are no genres, levels or modes of rewriting to choose.
- **Facts that belong together.** A fact that does not connect to the storyline is dropped, even if it is interesting. Names, places and actions matter more than numbers.
- **Real human structure.** `runko.py` draws the skeleton of one of 425 human texts: words per sentence, names, numbers and which sentences continue the previous one. It holds numbers only, no text.
- **A plan before the text.** Each sentence gets its facts before anything is written, so space goes to the most precise part of the story.
- **Storyline check.** `juoni.py` finds sentences that hang loose, too many numbers and generic claims carried over from the original.
- **Fact comparison.** Numbers, dates, links, quotes, names, tables and formulas that appear or disappear are listed, and so are changed negations, hedges and causal words.
- **Five local analyses.** Sentence rhythm, argumentation, vocabulary and morphology, paragraph structure, and the flow of thought between sentences.
- **63 patterns and editorial checks.** Each has guidance, a strength and its basis: a measurement, a source or an estimate. See the [pattern list](references/patterns.md), [language care](references/kielenhuolto.md) and [structure checks](references/rakenne.md).
- **Finnish writing conventions.** Dashes, quotation marks, decimals, sums of money, dates and headings follow the [official guidelines](references/kirjoitusasu.md).
- **Invents nothing.** No made-up opinions, experiences, facts or sources, and no deliberate mistakes. If the text is about the writer's own life or opinion, the skill asks once for the details.
- **Optional personal style.** Learns from 1–10 of your own texts and stores only statistics, never the text.
- **Private analysis.** The scripts use only the Python standard library and never connect to the network. Only Claude Code or Codex itself sends the text to the model.


### Blind test of human-likeness

In a blind pairwise test, **the rewritten text was judged more likely human-written in 71/80 (89%)** of the judgements, and the mean human-likeness score rose from 4.3 to 6.3 on a scale of 1–10.

| Writer of the pair | Rewrite judged more human | Raw, 1–10 | Rewritten, 1–10 |
|---|---|---|---|
| `claude-sonnet-5-6` | 39/40 (98%) | 4.0 | 6.8 |
| `gpt-6.2-sol` | 32/40 (80%) | 4.5 | 5.9 |
| **All** | 71/80 (89%) | 4.3 | 6.3 |

Two Claude and two GPT models (opus5.6, astra 6.3, sonnet5.6, sol6.2) judged 10 pairs in both orders, without knowing how either text was made. The judges are models, not people, and the rewrite also changes the content. See the [method, breakdown and threats to validity](benchmark/RESULTS.md#blind-test-of-human-likeness).

### AI detectors

Tested in several AI scanners, **the average AI share fell from 74% to 27%** when the texts were rewritten, a drop of 47 percentage points.

Some scanners are not reliable for Finnish, so this is weak evidence.

### What changes in the text

Means of the 6 text pairs.

| Measure | Raw AI text | Rewritten |
|---|---|---|
| Words | 147.8 | 158.3 |
| Sentences | 12.0 | 13.0 |
| Variation of sentence length | 0.30 | 0.55 |
| Longest sentence, words | 18.5 | 27.3 |
| Numbers per 100 words | 1.5 | 3.0 |
| Writing convention and pattern hits | 0.3 | 0.0 |

### What to check

The process keeps one storyline, so it can drop important content. In the test, the sauna text lost its safety advice. The [results report](benchmark/RESULTS.md#what-is-left-out) lists what each text lost and where the added facts come from.

### Reproduce

The report is calculated from the stored texts, scans and judgements without calling a model:

```bash
python3 benchmark/report.py
```

## How it works

1. **Analyse.** A local script measures the original. A text that already reads as a person's own only gets its errors fixed.
2. **Choose the storyline.** One person, company, place, event or study through which the whole subject is told.
3. **Collect facts.** 15–25 precise facts from sources, the text or the writer.
4. **Prune and chain.** Each fact is linked to another by a person, a place, a cause or time. Usually about half remain.
5. **Plan the sentences** on the skeleton of a randomly drawn human text.
6. **Write** from the plan without going back to the old sentences.
7. **Check.** Every claim is compared with its source, the scripts look for loose sentences and generic claims, and there is one round of corrections.

The general profile is built from texts archived before 1 January 2023. The texts are not bundled, only their distributions and [provenance](aineisto/lahteet.json). Web texts come from Hugging Face FW's [FineWeb-2](https://huggingface.co/datasets/HuggingFaceFW/fineweb-2) under [ODC-By 1.0](https://opendatacommons.org/licenses/by/1-0/). Archive dates show that a text existed before 2023. They do not verify who wrote it. See the [method, data and limits](references/tutkimus.md).

## Command-line tools

The scripts also work on their own. Their output is in Finnish.

```bash
python3 -I scripts/analyysi.py draft.md                       # full analysis
python3 -I scripts/analyysi.py --vertaa original.md new.md     # changed facts, storyline and generic claims
python3 -I scripts/runko.py 170                               # skeleton of a human text of about 170 words
python3 -I scripts/tarkista.py text.md                        # typography and stock phrases
python3 -I scripts/tarkista.py --lahde source.txt text.md     # passages shared with a source
```

The analysis lists at most six metrics that fall outside the range of 90% of human texts. They are hints, not errors. Reports are cached in `~/.cache/finnishumanizer`, readable only by you.

<details>
<summary>Example: checking <code>examples/before.md</code>, a text about Nokia</summary>

```text
## Kirjoitusasu (korjaa): 1
  r3 #K5 euromerkki ennen lukua: ”€5” → 29,90 €
## Vahvat kaavat (korjaa): 3
  r1 #23 täytefraasi: ”On syytä huomata” → poista
  r5 #24 geneerinen lopetus: ”tulevaisuus näyttää valoisalta” → poista tai konkretisoi
  r5 #24 geneerinen lopetus: ”jatkaa kehittymistään” → poista tai konkretisoi
## Heikot kaavat (korjaa vain tiheinä): 6
  r1 #19 merkittävyys: ”merkittävässä” → karsi tai konkretisoi
  r1 #20 mainossävy: ”ainutlaatuista” → karsi
  r3 #2 suorittaa: ”suoritettiin” → verbi suoraan (ok: tutkinto, kurssi)
  r3 #19 merkittävyys: ”merkittäviä” → karsi tai konkretisoi
  r5 #20 mainossävy: ”kattavan” → karsi
  r5 #20 mainossävy: ”monipuolisen” → karsi
## Kielenhuolto (ei tekoälyn merkki, korjaa jos virke paranee): 1
  r5 #26 haasteista huolimatta: ”Haasteista huolimatta” → poista kaava
## Rytmi: 118 sanaa, 10 virkettä
  keskipituus 11.8 sanaa, pisin 18
## Profiili: ei laskettu (alle 120 sanaa tai alle 6 virkettä)
```

</details>

<details>
<summary>Example: a year changed by mistake in <code>examples/after.md</code> (1918 became 1981)</summary>

```text
## Faktat (korjaa tai perustele): 2
  luvut, kadonnut: 1918 (1 → 0)
  luvut, lisätty: 1981 (0 → 1)
Skripti ei huomaa kaikkia merkityksen muutoksia. Lue tekstit silti rinnakkain.
```

</details>

### Personal style profile

```bash
python3 -I scripts/profiili.py lisää first.md second.txt   # add samples
python3 -I scripts/profiili.py näytä                       # show the profile
python3 -I scripts/profiili.py poista 2                    # remove a sample
python3 -I scripts/profiili.py unohda                      # delete everything
```

Add up to ten texts, ideally at least three of 300 words or more. The more consistent and relevant the samples, the more they weigh. The database at `~/.finnishumanizer/profiili.sqlite3` stores measurements, optional labels and fingerprints for detecting duplicates, but no text or paths. Samples added with version 5 must be added again. See the [Finnish guide](references/tyyliprofiili.md).

## Limitations

- **Content is lost.** The text keeps one storyline, so important points, even safety advice, can sometimes disappear. Check the omissions.
- **It depends on sources.** Without a source or your answers, the result is shorter and stays generic. Check the added facts too: a source can be wrong.
- **No promises about detectors.** A lower [detector score](benchmark/RESULTS.md#ai-detectors) is not guaranteed.
- **The profile does not prove authorship.** Do not use it to judge someone else's writing.
- **The fact comparison misses some changes,** such as number words above ten and names that appear only at the start of a sentence. Proofread important texts.
- **Finnish inflection is handled only partially.** The checker misses some word forms and sometimes matches the wrong word.

## Repository structure

```text
SKILL.md                    skill instructions (in Finnish)
references/                 patterns, conventions, research basis, general profile and skeletons (loaded on demand)
scripts/analyysi.py         the whole local analysis and before/after comparison
scripts/profiili.py         personal style profile
scripts/tarkista.py         typography, stock phrases, facts and sources
scripts/rytmi.py argumentti.py sanasto.py rakenne.py koheesio.py   the five analyses
scripts/runko.py            skeletons of human texts
scripts/juoni.py            storyline: recurring subjects, linked sentences, number density
scripts/teksti.py morfologia.py mittarit.py   text parsing, Voikko, shared metrics
aineisto/                   how the general profile and the skeletons were built
benchmark/                  test texts, results, measurements and scripts
benchmark/blind/            blind test: texts, judgements and script
examples/ tests/            README examples and tests
```

## Development

Run the tests:

```bash
python3 -m unittest discover tests
```

To rebuild the profile and the skeletons, install `aineisto/requirements.txt` in a virtual environment and follow [aineisto/README.md](aineisto/README.md). For development, link the repository as the installed skill so that there is only one copy:

```bash
ln -s "$PWD" ~/.claude/skills/finnishumanizer
```


## License

[MIT](LICENSE)
