# Changelog

This project follows [Semantic Versioning](https://semver.org/).

## [7.1.0] - 2026-12-30

### Added

- Instructions for Codex, Windows and macOS.
- The tests also run on Windows and macOS.

### Fixed

- The scripts print UTF-8 on Windows instead of stopping at characters such as `→`.

## [7.0.0] - 2026-12-29

The skill now rewrites a text instead of editing its sentences.

### Added

- One seven-step process for every text: choose a storyline, collect precise facts from sources, drop the facts that do not connect, plan each sentence, write, and check.
- `runko.py`: draws the paragraph and sentence structure from one of 425 human texts, stored as numbers only.
- `juoni.py`: checks that a text stays on one storyline (recurring subjects, linked sentences, number density) against ranges from about 7,000 human texts. `--vertaa` lists generic sentences carried over from the original.
- A reminder to run watermarks-remover separately on the finished text.
- Blind test of human-likeness with model judges: texts, judgements and script in `benchmark/blind/`, results in `benchmark/RESULTS.md`.

### Changed

- A rewrite can leave facts out and add sourced ones. The skill lists both.
- Every text is compared with one general profile. False alarms on human texts were measured again with it.
- Benchmark, README example, picture and references rebuilt for the rewriting process.

### Removed

- Genre detection, `--laji`, the genre profiles and the genre-dependent levels.
- Blind tests and detector scans of the older versions.

### Fixed

- `aineisto/kalibroi.py` works with the general profile.

## [6.0.0] - 2026-12-29

Merges the 5.1.0 repository and the separately maintained 3.2.0 skill into one source.

### Added

- `analyysi.py`: one local report with genre, deviations from the genre profile, findings with line numbers, a paragraph map and typography. `--ohje` prints the guidance for selected checks only, and `--vertaa` also lists edited sentences that may have got worse.
- Five analysis modules: rhythm, argumentation, vocabulary and morphology, paragraph structure, and cohesion.
- Ten genre profiles and a general profile from texts archived before 2023, a local genre detector and `--laji`.
- Personal profiles are blended with the genre profile by reliability: number, length, genre and measured within-writer variation.
- The fact comparison covers tables, formulas and more causal words.
- From 3.2.0: the bundled humanizer 5.0.2 and the mode that only corrects errors in your own draft.

### Changed

- One model call and a short report replace the two passes that loaded every rule file. SKILL.md is less than half its previous size.
- Vocabulary diversity is measured from base forms with length-independent methods.

### Removed

- Invented opinions and deliberate spelling slips from 4.0.0, in every mode.
- The question before editing texts of more than 500 words.
- Samples added with version 5 are listed but not used, because the metrics changed.

## [5.1.0] - 2026-12-28

- Use an offline Finnish reference profile by default when there are no personal samples.
- Add a pre-2023 corpus filter, source attribution and explicit general-only and no-profile modes.

## [5.0.0] - 2026-12-28

- Add optional local writing profiles for up to ten samples, with per-run opt-out and individual removal.
- Review paragraph structure and argumentation with line numbers and checks 52–63.
- Use Voikko when available. Keep the existing checker and historical results unchanged.
- Preserve the writer's opinions and avoid intentional spelling slips when applying a personal profile.

## [4.0.0] - 2026-12-28

### Added

- The skill asks for the writer's own details before it edits a generic personal text, essay or opinion piece.
- It adds invented opinions and reflection to those genres and lists them after the text. Facts and experiences are never invented.
- Casual texts get one or two small slips of the kind Finns commonly make.

### Changed

- The 13 patterns that never matched current AI models moved to `references/kielenhuolto.md`, and the checker prints them as a separate group.
- The README has a new example text and picture, and more benchmark figures.

## [3.0.0] - 2026-12-26

### Changed

- The skill no longer rewrites every sentence. It fixes only a named fault and keeps the better of the old and new sentence.
- The register follows the genre. Everyday student Finnish is the default only for texts in a personal voice, no longer for news, essays and instructions.
- The benchmark uses new texts, because the old ones were used for tuning. There are now two judges.
- The results include a text-level analysis, a breakdown by genre and a chart.

### Fixed

- Three examples in the pattern list changed the content of the text.

## [2.3.0] - 2026-12-26

### Added

- `--vertaa` lists facts that changed during editing.
- `--lahde` shows passages copied word for word from a source.
- K10 finds invisible characters.
- Benchmark with 24 texts.

### Changed

- The skill always runs the fact comparison before returning a text.

## [2.2.0] - 2026-12-24

### Changed

- The default register is everyday student Finnish. Official text stays in standard Finnish.

## [2.1.0] - 2026-12-24

### Added

- The text first goes through the `humanizer` skill if it is installed.

## [2.0.0] - 2026-12-24

### Added

- `tarkista.py` compares the profile of a text with human writing.
- Patterns 43–51.

### Changed

- The patterns were measured on 132 AI texts and 535 human texts.
- Patterns 3, 8, 27, 30 and 33 were rewritten.

## [1.0.0] - 2026-11-18

- First version, based on finnish-humanizer 1.3.0.
