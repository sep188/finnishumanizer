# Measurements

The basis for the profile in `tarkista.py` and the [M] patterns. Measured on 24 December 2026. The human texts are not included in the repository because other people wrote them.

## Data

- **Human:** 489 + 46 Finnish web texts (150–700 words) from FineWeb-2, crawled before June 2022, that is, before ChatGPT. Another 295 texts for testing.
- **AI:** the same 46 topics as in the human text pairs: Claude (Opus 5.6 and Sonnet 5.6) 46, GPT-6.3 46, Gemini 4 Hydrogen 40. For testing, 24 texts on new topics (Claude and GPT).
- **External:** Juzek 2026, 99,819 news continuations, GPT-4.1-mini vs. human ([arXiv 2605.25358](https://arxiv.org/abs/2605.25358), [data](https://github.com/tjuzek/ai-34-languages)).

## Differences

| Feature | Human | Claude | GPT | Gemini |
|---|---|---|---|---|
| Coefficient of variation of sentence length | 0.53 | 0.43 | 0.38 | 0.34 |
| Sentences over 25 words, % | 7.1 | 1.2 | 1.3 | 1.8 |
| ”A, B ja C” triplets per 1,000 words | 7.2 | 14.8 | 6.4 | 13.9 |
| Texts with ”ei …, vaan”, % | 10–17 | 9 | 2 | 40 |
| Texts with a colon explanation, % | 13–25 | 65 | 0 | 58 |
| The word tämä per 1,000 words | 6.1 | 2.5 | 2.3 | 2.7 |
| -kin/-kaan per 1,000 words | 8.9 | 6.5 | 7.1 | 4.8 |
| Adjectives per 1,000 words | 140 | 148 | 149 | 187 |

The passive and -minen nouns do not separate the groups. The models make hardly any language errors.

## Profile accuracy on the test texts

| Signals, at least | Human (295) | Claude (12) | GPT (12) |
|---|---|---|---|
| 4 | 12% | 75% | 67% |
| 5 | 2% | 75% | 42% |

## Limitations

The prompts were short. Extracting web text loses paragraph breaks, so paragraph lengths were not compared. The marker word list was chosen from the same data the limits were calculated on, but accuracy was measured on different texts. The test sets are small.
