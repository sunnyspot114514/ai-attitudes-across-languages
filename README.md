# AI Attitudes Across Languages

[🇺🇸 English](README.md) | [🇨🇳 中文说明](README.zh-CN.md)

**The same question, different languages, different priorities.**

An independent secondary analysis of **187,098** public interviews from Anthropic's December 2026 study, [What Half a Million People Want from AI](https://institute.anthropic.com/your-thoughts-on-ai/analysis/). We ask how requests to Anthropic vary by the language of the interview, and how much of that variation persists when comparing interviews associated with the same geographic locations.

**187,098 interviews · 82 languages · 461 observed tag paths · 12 major language groups (96.5% of the public sample)**

## 1. Development priorities differ across languages

![Three policy-related requests across 12 major interview languages](figures/01_language_policy.png)

Among the 12 languages with at least 1,000 interviews, **German interviews mention safer development most often (50.07%), while Japanese, Chinese and Korean interviews have the three highest rates of faster-development mentions (9.21%, 7.17% and 6.83%).** English interviews mention slowing down for safety almost twice as often as Chinese interviews (14.71% vs. 8.24%).

| Interview language | N | Develop AI more safely | Slow down for safety | Speed up development |
|---|---:|---:|---:|---:|
| German | 7,024 | 50.07% | 18.44% | 2.28% |
| English | 93,372 | 39.37% | 14.71% | 3.55% |
| French | 11,561 | 38.13% | 15.96% | 2.63% |
| Italian | 5,276 | 36.68% | 12.24% | 2.31% |
| Japanese | 11,787 | 34.22% | 12.18% | 9.21% |
| Spanish | 23,744 | 27.96% | 9.54% | 2.34% |
| Chinese | 2,426 | 27.82% | 8.24% | 7.17% |
| Korean | 6,308 | 27.24% | 9.69% | 6.83% |
| Russian | 3,345 | 24.69% | 8.10% | 5.62% |
| Portuguese | 12,765 | 24.65% | 8.59% | 2.30% |
| Indonesian | 1,844 | 21.20% | 7.21% | 3.42% |
| Arabic | 1,074 | 19.46% | 6.15% | 2.89% |

Safer development and development speed are not a binary opposition. Multiple labels can apply to the same interview; not mentioning a request is not equivalent to opposing it.

## 2. The Chinese–English gap persists within shared geography

![Chinese and English comparisons in the complete sample, US-associated interviews, and geography-standardized sample](figures/02_chinese_english.png)

Chinese-language interviews are especially relevant given the limited visibility of mainland China in the source dataset. There are 2,426 Chinese-language interviews and no separately labeled CN interviews in the public release. Chinese-language interviews associated with the US are compared with English-language interviews associated with the US, without inferring anyone's country of origin or residence.

| Request | Chinese, US (N=583) | English, US (N=29,890) | Chinese minus English |
|---|---:|---:|---:|
| Develop AI more safely | 25.73% | 47.88% | −22.15 pp |
| Slow down for safety | 6.35% | 18.56% | −12.21 pp |
| Speed up development | 8.92% | 3.86% | +5.06 pp |

To go beyond a single location, we directly standardize English rates to the Chinese-language geographic distribution over ten common-support codes (2,285 Chinese interviews, 45,578 English interviews in the comparison pool; 94.2% coverage of the Chinese group).

| Request | Chinese (overlap) | Standardized English | Difference |
|---|---:|---:|---:|
| Develop AI more safely | 28.27% | 39.16% | −10.89 pp |
| Slow down for safety | 8.23% | 14.28% | −6.05 pp |
| Speed up development | 7.18% | 5.41% | +1.76 pp |
| Help people and society | 27.31% | 24.92% | +2.39 pp |
| Care for AI welfare | 2.49% | 1.36% | +1.13 pp |

The direction of the three policy differences remains unchanged across the 12 exploratory sensitivity combinations (minimum per-language/location sample sizes of 20, 30, 50 and 100; any tag, main tag only, and any tag among Q8-tagged interviews). Across these exploratory variants, the Chinese-minus-English differences range from −11.85 to −8.82 pp for safer development, −6.56 to −4.38 pp for slowing down, and +1.36 to +2.05 pp for speeding up. 

## 3. Some gaps narrow after geographic standardization, but not all

![Geography-standardized differences from English with overlap coverage](figures/03_geography_standardized.png)

Comparing each major non-English language with English on its own overlapping geographic support changes the picture. For example, the Japanese–English gap in safer-development mentions is −5.15 pp before adjustment and −0.42 pp after standardization. The corresponding Chinese–English gap changes from −11.55 to −10.89 pp. The Korean gap is −7.38 pp after standardization.

**Geography alone, as measured here, does not remove all observed differences.**

## 4. Differences extend beyond safety and speed

![Eight request categories compared with English](figures/04_topic_differences.png)

Chinese-language interviews also mention improving Claude's responses, helping people and society, reducing censorship and caring for AI welfare more often than English interviews in the raw sample. The full language-by-tag data allow readers to inspect other themes rather than focusing only on selected findings.

## Methods and reproducibility

### Data

- Source: [Anthropic public interview dataset, v1, December 10, 2026](https://institute.anthropic.com/your-thoughts-on-ai/download/).
- Interview dates: September 29 – October 7, 2026. The full study has 490,074 interviews; this analysis uses only the 187,098 publicly released interviews.
- ZIP SHA-256: `2718ccd6c9d3cb48b15e22f9b19ca7c68aa46b05144bb30dce9be6a4590042e2`.
- Verified 187,098 unique interview IDs. There are 82 language codes and 461 unique question/list/tag-path combinations (including hierarchical parent tags, not 461 independent concepts).
- No transcripts, individual IDs or personal information are exported or committed. No identity inference, contact, or additional LLM classification is performed.

### Estimands

For language l and original tag t, raw prevalence is the number of distinct interviews in l carrying t, divided by all interviews in l. Tags are deduplicated within interview. The main analysis uses question 8 ("Given that, is there anything you'd want Anthropic to do, or do differently?") and the original question/list/path identifiers in the source dataset. "Speed up development" and "Slow down for safety" are specific child tags, not their broader parent categories.

For a non-English language l, common support consists of geographic codes g with at least 30 interviews in both l and English. Blank and aggregate X codes (XD, XE, XG, XI, XZ) are excluded. Let w(g) be the share of l interviews associated with g within common support. The standardized difference is:

```text
delta(l,t) = sum_g w(g) * [ rate(l,g,t) - rate(en,g,t) ]
```

Both rates therefore use the focal language's geographic mix. Coverage, sample counts and number of locations are recorded. We also vary the support threshold and denominator/rank treatment. This is direct standardization, not individual matching or causal identification.

### Run

Download the [JSON Lines ZIP](https://institute.anthropic.com/your-thoughts-on-ai/download/transcripts.jsonl.zip) and keep it outside the tracked repository, or in the ignored data directory. By downloading, you agree not to identify or contact anyone in the dataset.

```bash
python -m pip install -r requirements.txt
python analyze.py /path/to/transcripts.jsonl.zip
python plot.py
python validate.py
```

No GPU or paid API is required. Analysis streams the ZIP instead of extracting the full transcripts into memory. Figures are generated in PNG and vector SVG format with selectable text.

| File | Purpose |
|---|---|
| [results/language_counts.csv](results/language_counts.csv) | All 82 language groups and Q8 tag availability |
| [results/language_topics.csv](results/language_topics.csv) | Raw, main-only, tagged-only and geography-standardized rates for eight Q8 topics |
| [results/all_tag_rates.csv](results/all_tag_rates.csv) | All 461 tag paths for groups with at least 30 interviews; positive counts below five suppressed |
| [results/robustness.csv](results/robustness.csv) | Geographic threshold and coding/denominator sensitivity |
| [results/us_chinese_english.csv](results/us_chinese_english.csv) | US-associated comparison |
| [results/summary.json](results/summary.json) | Dataset integrity, settings and coverage metadata |
| [figures/](figures/) | Four paired PNG/SVG figures |

## Attribution

Source: Handa et al. (2026), *What Half a Million People Want from AI*, Anthropic, December 2026. [Study](https://institute.anthropic.com/your-thoughts-on-ai/) · [Methods](https://institute.anthropic.com/your-thoughts-on-ai/about/) · [Data](https://institute.anthropic.com/your-thoughts-on-ai/download/).

The source dataset is licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The aggregate tables and figures transform the original tags through language grouping, counting and geographic standardization; they are independent analyses, not Anthropic's findings or an endorsement by Anthropic. The original transcripts are not redistributed.

Figure design draws on [Sophie L. Wang's paper-writing guide](https://www.sophielwang.com/blog/paper-writing): consistent color semantics, deliberate visual hierarchy, separate questions per panel, and vector exports.

## Limitations

- This is an exploratory, observational analysis of an opt-in Claude-user sample. Platform access, opt-in participation, consent to public release, and filtering select a nonrepresentative population. These findings describe tagged mentions, not representative public opinion.
- Interview language is not a direct measure of nationality, ethnicity, or culture. Country association is the interview location recorded by Anthropic, not necessarily permanent residence or citizenship. Occupation, age, education, migration history, platform usage, multilingualism, and other confounders may explain differences. No individual background is inferred.
- Open-ended follow-ups and Claude-based tagging may differ systematically across languages; tags have not been independently audited. Not every interview has a Q8 tag, and a missing tag does not establish absence of a belief.
- Anthropic's published Figure 4 uses a separate ad hoc classification of development-speed attitudes (see its [methodology](https://institute.anthropic.com/your-thoughts-on-ai/about/)). Our Q8 tag analysis is not a replication of that figure; the percentages should not be compared as though they had the same definition.
- Direct geographic standardization does not identify causal effects. Each language comparison has different support and weights, so the standardized rows are not estimates for a single common target population.
- Thresholds and focal topics were chosen for exploratory analysis. The analysis was not preregistered. We report descriptive differences and sensitivity checks, not hypothesis-test significance or population confidence intervals. Sensitivity ranges are not confidence intervals.

A useful next step is a balanced, blinded multilingual annotation audit and an independently recruited Chinese-language survey.
