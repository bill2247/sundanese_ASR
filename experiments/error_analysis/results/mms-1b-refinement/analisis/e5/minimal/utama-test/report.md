# Analisis sensitivitas normalisasi · minimal

> Preset `minimal` diterapkan pada prediksi dan referensi uji terkoreksi. Skor utama MMS-1B memakai preset `default`. [Laporan checkpoint akhir](../../../model_utama/utama-test/report.md)

- Split: `test` (311 utterances, 3 speakers, 29.9 min)
- Predictions: `experiments/fine_tuning/results/mms-1b-refinement/training/test.json`
- Checkpoint: `minimal`
- Decoding: greedy CTC (argmax per frame, collapse repeats, drop blank)
- Normalization: `minimal` applied to reference and hypothesis

## Overall

| Metric | Rate | Errors | Ref. units | S | D | I |
|---|---|---|---|---|---|---|
| WER | 47.95% | 1707 | 3560 | 1445 | 52 | 210 |
| CER | 11.45% | 2653 | 23169 | 937 | 1118 | 598 |

Corpus rates are total errors divided by total reference units (not the mean of per-utterance rates).

Per-utterance WER: mean 56.15%, median 50.00%; 0 perfect, 34 at >=100%; 0 empty hypotheses.

## Examples

| Record | Speaker | Reference | Prediction | WER | CER |
|---|---|---|---|---|---|
| `K04:S08:S08_T02_005.wav` | K04:S08 | kuliah jeung sabaraha loba tugas anu kudu di | kuliah jeung sabaraha loba tugas anu kudu di reng | 12.50% | 11.36% |
| `K04:S08:S08_T04_015.wav` | K04:S08 | abdi, kadaharan henteu | abbdi kadaharan henteu | 33.33% | 9.09% |
| `K08:S05:S05_T04_002.wav` | K08:S05 | Ayeuna abdi kuliah di Teknik Informatika, bari gawé ogé dina widang nu sarua. Ti mimiti nyobaan ngulik komputer jeung ngoding, karasana cukup cocok. | ayeuna abdi kuliha di teknik informatika bari gowé ogé dina widang nu sarua ti mimiti nyobaan ngulih komputer jeung ngoding karasana cukup cocok | 43.48% | 8.11% |
| `K04:S08:S08_T02_041.wav` | K04:S08 | olahraga di gym. Biasana abdi olahraga sababaraha | olahraga dikim miasana abdi olahraga salubaraha | 57.14% | 14.29% |
| `K04:S08:S08_T02_035.wav` | K04:S08 | pagawéan supaya unggal jalma | gi pagawean supaya unggal jalma be | 75.00% | 25.00% |
| `K04:S08:S08_T02_008.wav` | K04:S08 | supaya henteu | p aya ngenteu bu | 200.00% | 61.54% |

Word alignments (S = substitution, D = deletion, I = insertion):

`K04:S08:S08_T02_005.wav`

```text
REF: kuliah jeung sabaraha loba tugas anu kudu di *   
HYP: kuliah jeung sabaraha loba tugas anu kudu di reng
                                                  I
```

`K04:S08:S08_T04_015.wav`

```text
REF: abdi, kadaharan henteu
HYP: abbdi kadaharan henteu
     S
```

`K08:S05:S05_T04_002.wav`

```text
REF: Ayeuna abdi kuliah di Teknik Informatika, bari gawé ogé dina widang nu sarua. Ti mimiti nyobaan ngulik komputer jeung ngoding, karasana cukup cocok.
HYP: ayeuna abdi kuliha di teknik informatika  bari gowé ogé dina widang nu sarua  ti mimiti nyobaan ngulih komputer jeung ngoding  karasana cukup cocok 
     S           S         S      S                 S                       S      S                 S                     S                       S
```

`K04:S08:S08_T02_041.wav`

```text
REF: olahraga di    gym. Biasana abdi olahraga sababaraha
HYP: olahraga dikim *    miasana abdi olahraga salubaraha
              S     D    S                     S
```

`K04:S08:S08_T02_035.wav`

```text
REF: *  pagawéan supaya unggal jalma * 
HYP: gi pagawean supaya unggal jalma be
     I  S                            I
```

`K04:S08:S08_T02_008.wav`

```text
REF: * supaya henteu  * 
HYP: p aya    ngenteu bu
     I S      S       I
```

## Error types

| Error span type | Count |
|---|---|
| near_miss | 1015 |
| other | 414 |
| segmentation | 37 |

`segmentation`: only word boundaries differ; `near_miss`: substitution within about one character per three; `other`: different word, deletion, or insertion.

## Most frequent word substitutions

| Reference | Prediction | Count |
|---|---|---|
| Abdi | abdi | 17 |
| Mun | mun | 15 |
| Nu | nu | 12 |
| Ari | ari | 11 |
| Lamun | lamun | 11 |
| Di | di | 9 |
| kuliah, | kuliah | 8 |
| Aya | aya | 8 |
| Kadang | kadang | 8 |
| manéh | anjeun | 8 |
| ogé | oge | 7 |
| Tapi | tapi | 7 |
| naon? | naon | 7 |
| Ti | ti | 7 |
| abdi, | abdi | 6 |

## Most often misrecognized reference words

(words occurring at least 3 times)

| Word | Occurrences | Errors (S+D) | Error rate | Train count |
|---|---|---|---|---|
| Abdi | 21 | 21 | 100.00% | 60 |
| Mun | 16 | 16 | 100.00% | 26 |
| Lamun | 15 | 15 | 100.00% | 10 |
| Ari | 12 | 12 | 100.00% | 30 |
| Nu | 12 | 12 | 100.00% | 17 |
| ka | 34 | 11 | 32.35% | 188 |
| Di | 10 | 10 | 100.00% | 12 |
| Sanggeus | 10 | 10 | 100.00% | 13 |
| ogé | 24 | 10 | 41.67% | 103 |
| kuliah, | 9 | 9 | 100.00% | 16 |
| nu | 81 | 9 | 11.11% | 157 |
| abdi | 105 | 9 | 8.57% | 407 |
| Aya | 8 | 8 | 100.00% | 4 |
| Bapa | 8 | 8 | 100.00% | 1 |
| Kadang | 8 | 8 | 100.00% | 4 |

## Deleted and inserted words

| Deleted word | Count |
|---|---|
| ka | 9 |
| nu | 4 |
| ku | 3 |
| Ku | 2 |
| keur | 2 |
| di | 2 |
| Bapa | 1 |
| rumah | 1 |
| téh | 1 |
| i | 1 |

| Inserted word | Count |
|---|---|
| di | 13 |
| na | 12 |
| ka | 10 |
| ci | 7 |
| kadang | 6 |
| rupa | 5 |
| masing | 5 |
| bu | 4 |
| a | 4 |
| ku | 4 |

## Effect of word frequency in the training set

| Train frequency | Ref. tokens | Distinct words | Token error rate (S+D) |
|---|---|---|---|
| unseen in train (0) | 592 | 461 | 81.76% |
| rare (1-2) | 385 | 256 | 66.49% |
| uncommon (3-9) | 637 | 262 | 51.18% |
| common (>=10) | 1946 | 202 | 22.15% |

## Character confusions

| Reference char | Predicted char | Count |
|---|---|---|
| é | e | 94 |
| A | a | 55 |
| - | <space> | 52 |
| S | s | 50 |
| T | t | 32 |
| K | k | 29 |
| a | e | 28 |
| N | n | 26 |
| M | m | 26 |
| B | b | 23 |
| I | i | 16 |
| J | j | 16 |
| D | d | 16 |
| e | a | 15 |
| e | é | 14 |

## By speaker

| Group | Utts | Speakers | Ref. words | WER | CER | S | D | I |
|---|---|---|---|---|---|---|---|---|
| K04:S08 | 183 | 1 | 1073 | 61.70% | 18.91% | 523 | 18 | 121 |
| K08:S06 | 62 | 1 | 1137 | 42.39% | 8.16% | 420 | 10 | 52 |
| K08:S05 | 66 | 1 | 1350 | 41.70% | 8.15% | 502 | 24 | 37 |

## By source corpus

| Group | Utts | Speakers | Ref. words | WER | CER | S | D | I |
|---|---|---|---|---|---|---|---|---|
| K04 | 183 | 1 | 1073 | 61.70% | 18.91% | 523 | 18 | 121 |
| K08 | 128 | 2 | 2487 | 42.02% | 8.16% | 922 | 34 | 89 |

## By gender

| Group | Utts | Speakers | Ref. words | WER | CER | S | D | I |
|---|---|---|---|---|---|---|---|---|
| m | 249 | 2 | 2423 | 50.56% | 13.07% | 1025 | 42 | 158 |
| f | 62 | 1 | 1137 | 42.39% | 8.16% | 420 | 10 | 52 |

## By utterance duration

| Group | Utts | Speakers | Ref. words | WER | CER | S | D | I |
|---|---|---|---|---|---|---|---|---|
| <3 s | 78 | 1 | 334 | 64.67% | 20.01% | 170 | 7 | 39 |
| 3-6 s | 123 | 3 | 937 | 57.10% | 16.69% | 433 | 15 | 87 |
| 6-10 s | 50 | 3 | 886 | 41.20% | 8.30% | 319 | 17 | 29 |
| >=10 s | 60 | 2 | 1403 | 42.12% | 7.84% | 523 | 13 | 55 |

## By native status

| Group | Utts | Speakers | Ref. words | WER | CER | S | D | I |
|---|---|---|---|---|---|---|---|---|
| unknown | 183 | 1 | 1073 | 61.70% | 18.91% | 523 | 18 | 121 |
| native | 128 | 2 | 2487 | 42.02% | 8.16% | 922 | 34 | 89 |

## By annotated events

| Group | Utts | Speakers | Ref. words | WER | CER | S | D | I |
|---|---|---|---|---|---|---|---|---|
| none | 183 | 1 | 1073 | 61.70% | 18.91% | 523 | 18 | 121 |
| unknown | 128 | 2 | 2487 | 42.02% | 8.16% | 922 | 34 | 89 |

## By topic

| Group | Utts | Speakers | Ref. words | WER | CER | S | D | I |
|---|---|---|---|---|---|---|---|---|
| T03 | 60 | 1 | 338 | 65.98% | 19.76% | 178 | 7 | 38 |
| T04 | 21 | 1 | 101 | 62.38% | 21.13% | 49 | 0 | 14 |
| T02 | 62 | 1 | 368 | 61.96% | 17.66% | 182 | 2 | 44 |
| T01 | 40 | 1 | 266 | 55.64% | 18.75% | 114 | 9 | 25 |
| Food | 24 | 2 | 474 | 48.10% | 8.96% | 193 | 10 | 25 |
| Family | 30 | 2 | 578 | 41.87% | 8.12% | 213 | 9 | 20 |
| Hobby | 23 | 2 | 417 | 41.73% | 7.93% | 150 | 5 | 19 |
| Daily | 27 | 2 | 562 | 39.50% | 7.49% | 198 | 5 | 19 |
| Work_Education | 24 | 2 | 456 | 39.25% | 8.38% | 168 | 5 | 6 |

## Caveats

- Groups with few utterances or a single speaker confound the grouping factor with speaker identity.
- Recording quality and environment labels are inconsistent across sources and were mapped to coarse categories.
