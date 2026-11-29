# Evaluation report: training

> Arsip Speech ASR 5.0 menggunakan referensi uji sebelum koreksi. Lihat [evaluasi pada referensi terkoreksi](../../../../../../../error_analysis/results/mms-1b-refinement/analisis/e5/no_fillers/utama-test/report.md) untuk skor akhir pada kondisi yang sama.

- Split: `test` (311 utterances, 3 speakers, 29.9 min)
- Predictions: `/kaggle/working/asr-output/mms-1b-refinement/training/test.json`
- Checkpoint: `/kaggle/working/asr-output/mms-1b-refinement/training/best`
- Decoding: greedy CTC (argmax per frame, collapse repeats, drop blank)
- Normalization: `no_fillers` applied to reference and hypothesis

## Overall

| Metric | Rate | Errors | Ref. units | S | D | I |
|---|---|---|---|---|---|---|
| WER | 39.40% | 1436 | 3645 | 1033 | 165 | 238 |
| CER | 21.21% | 4841 | 22820 | 2470 | 1271 | 1100 |

Corpus rates are total errors divided by total reference units (not the mean of per-utterance rates).

Per-utterance WER: mean 61.57%, median 50.00%; 7 perfect, 108 at >=100%; 0 empty hypotheses.

## Examples

| Record | Speaker | Reference | Prediction | WER | CER |
|---|---|---|---|---|---|
| `K04:S08:S08_T01_002.wav` | K04:S08 | umur abdi ayeuna dua puluh taun | umur abdi ayeuna dua puluh taun | 0.00% | 0.00% |
| `K08:S05:S05_T04_003.wav` | K08:S05 | nu ngajadikeun betah téh sabab sok aya hal anyar nu bisa dipelajari mimiti mah loba nu teu kaharti tapi pas programna hasil jalan aya rasa puas sorangan | nu ngajadikeun betah téh sabab sok aya hal anyar nu bisa dipelajari mimiti mah loba nu teu kaharti tapi pas programna hasil jalan aya rasa puah sorangan | 3.70% | 0.66% |
| `K08:S06:S06_T05_003.wav` | K08:S06 | mimitina abdi resep sabab aya rasa bungah mun gaduh barang énggal sanés ngan ukur meserna tapi ningali sareng ngagunakeun barang énggal téh matak senang | mimitina abdi resep sabab aya arana bungah mun gaduh bareng énggal sanés nganu ukur mésérna tapi ningali sareng ngagunakeun bareng énggal téh matak senang | 20.83% | 4.61% |
| `K04:S08:S08_T01_024.wav` | K04:S08 | sabab bisa papanggih deui jeung kulawarga | ai mah sabab bisa papanggih deui jeung kalu | 50.00% | 34.15% |
| `K04:S08:S08_T03_044.wav` | K04:S08 | topik obrolanana rupa rupa | kulwarga biasana kamit | 100.00% | 76.92% |
| `K04:S08:S08_T03_025.wav` | K04:S08 | tina pagawéanana | i damel janten padaeuta | 200.00% | 106.25% |

Word alignments (S = substitution, D = deletion, I = insertion):

`K04:S08:S08_T01_002.wav`

```text
REF: umur abdi ayeuna dua puluh taun
HYP: umur abdi ayeuna dua puluh taun
```

`K08:S05:S05_T04_003.wav`

```text
REF: nu ngajadikeun betah téh sabab sok aya hal anyar nu bisa dipelajari mimiti mah loba nu teu kaharti tapi pas programna hasil jalan aya rasa puas sorangan
HYP: nu ngajadikeun betah téh sabab sok aya hal anyar nu bisa dipelajari mimiti mah loba nu teu kaharti tapi pas programna hasil jalan aya rasa puah sorangan
                                                                                                                                                S
```

`K08:S06:S06_T05_003.wav`

```text
REF: mimitina abdi resep sabab aya rasa  bungah mun gaduh barang énggal sanés ngan  ukur meserna tapi ningali sareng ngagunakeun barang énggal téh matak senang
HYP: mimitina abdi resep sabab aya arana bungah mun gaduh bareng énggal sanés nganu ukur mésérna tapi ningali sareng ngagunakeun bareng énggal téh matak senang
                                   S                      S                   S          S                                       S
```

`K04:S08:S08_T01_024.wav`

```text
REF: *  *   sabab bisa papanggih deui jeung kulawarga
HYP: ai mah sabab bisa papanggih deui jeung kalu     
     I  I                                   S
```

`K04:S08:S08_T03_044.wav`

```text
REF: topik    obrolanana rupa rupa 
HYP: kulwarga biasana    *    kamit
     S        S          D    S
```

`K04:S08:S08_T03_025.wav`

```text
REF: tina *     *      pagawéanana
HYP: i    damel janten padaeuta   
     S    I     I      S
```

## Error types

| Error span type | Count |
|---|---|
| other | 347 |
| near_miss | 317 |
| segmentation | 57 |

`segmentation`: only word boundaries differ; `near_miss`: substitution within about one character per three; `other`: different word, deletion, or insertion.

## Most frequent word substitutions

| Reference | Prediction | Count |
|---|---|---|
| manéh | anjeun | 12 |
| barang | bareng | 4 |
| jadwal | jadwa | 4 |
| bageur | bager | 4 |
| karédok | karedok | 4 |
| kuliah | kulia | 3 |
| ogé | oge | 3 |
| poé | poe | 3 |
| atuh | atu | 3 |
| kunaon | naon | 3 |
| tanggung | tang | 3 |
| cimol | ci | 3 |
| nu | anu | 3 |
| akhir | ahir | 3 |
| abdi | abi | 3 |

## Most often misrecognized reference words

(words occurring at least 3 times)

| Word | Occurrences | Errors (S+D) | Error rate | Train count |
|---|---|---|---|---|
| abdi | 139 | 42 | 30.22% | 487 |
| jeung | 90 | 25 | 27.78% | 197 |
| kadang | 39 | 18 | 46.15% | 50 |
| anu | 44 | 16 | 36.36% | 236 |
| lamun | 33 | 15 | 45.45% | 32 |
| ka | 34 | 14 | 41.18% | 192 |
| kuliah | 33 | 13 | 39.39% | 85 |
| manéh | 18 | 12 | 66.67% | 0 |
| keur | 28 | 12 | 42.86% | 84 |
| cimol | 11 | 11 | 100.00% | 0 |
| ogé | 28 | 11 | 39.29% | 117 |
| di | 36 | 11 | 30.56% | 271 |
| henteu | 17 | 10 | 58.82% | 17 |
| aya | 65 | 10 | 15.38% | 238 |
| nu | 93 | 10 | 10.75% | 174 |

## Deleted and inserted words

| Deleted word | Count |
|---|---|
| abdi | 9 |
| ka | 9 |
| keur | 5 |
| di | 4 |
| ku | 4 |
| nu | 4 |
| téh | 3 |
| isuk | 3 |
| kuliah | 3 |
| kadang | 3 |

| Inserted word | Count |
|---|---|
| di | 13 |
| abdi | 9 |
| na | 9 |
| ka | 8 |
| ci | 6 |
| ku | 5 |
| kuliah | 4 |
| jeung | 4 |
| ti | 3 |
| i | 3 |

## Effect of word frequency in the training set

| Train frequency | Ref. tokens | Distinct words | Token error rate (S+D) |
|---|---|---|---|
| unseen in train (0) | 352 | 237 | 57.67% |
| rare (1-2) | 281 | 158 | 46.98% |
| uncommon (3-9) | 578 | 229 | 37.72% |
| common (>=10) | 2434 | 217 | 26.50% |

## Character confusions

| Reference char | Predicted char | Count |
|---|---|---|
| u | a | 54 |
| a | e | 51 |
| a | u | 49 |
| é | e | 46 |
| <space> | a | 40 |
| a | <space> | 39 |
| e | a | 39 |
| a | i | 31 |
| i | a | 26 |
| a | n | 26 |
| n | a | 24 |
| n | <space> | 23 |
| a | g | 22 |
| g | a | 20 |
| h | n | 18 |

## By speaker

| Group | Utts | Speakers | Ref. words | WER | CER | S | D | I |
|---|---|---|---|---|---|---|---|---|
| K04:S08 | 183 | 1 | 1122 | 85.65% | 58.97% | 651 | 128 | 182 |
| K08:S06 | 62 | 1 | 1163 | 18.83% | 4.14% | 177 | 13 | 29 |
| K08:S05 | 66 | 1 | 1360 | 18.82% | 3.83% | 205 | 24 | 27 |

## By source corpus

| Group | Utts | Speakers | Ref. words | WER | CER | S | D | I |
|---|---|---|---|---|---|---|---|---|
| K04 | 183 | 1 | 1122 | 85.65% | 58.97% | 651 | 128 | 182 |
| K08 | 128 | 2 | 2523 | 18.83% | 3.98% | 382 | 37 | 56 |

## By gender

| Group | Utts | Speakers | Ref. words | WER | CER | S | D | I |
|---|---|---|---|---|---|---|---|---|
| m | 249 | 2 | 2482 | 49.03% | 29.51% | 856 | 152 | 209 |
| f | 62 | 1 | 1163 | 18.83% | 4.14% | 177 | 13 | 29 |

## By utterance duration

| Group | Utts | Speakers | Ref. words | WER | CER | S | D | I |
|---|---|---|---|---|---|---|---|---|
| <3 s | 78 | 1 | 344 | 95.93% | 67.19% | 228 | 40 | 62 |
| 3-6 s | 123 | 3 | 977 | 68.37% | 45.85% | 452 | 92 | 124 |
| 6-10 s | 50 | 3 | 900 | 19.33% | 4.25% | 140 | 18 | 16 |
| >=10 s | 60 | 2 | 1424 | 18.54% | 3.68% | 213 | 15 | 36 |

## By native status

| Group | Utts | Speakers | Ref. words | WER | CER | S | D | I |
|---|---|---|---|---|---|---|---|---|
| unknown | 183 | 1 | 1122 | 85.65% | 58.97% | 651 | 128 | 182 |
| native | 128 | 2 | 2523 | 18.83% | 3.98% | 382 | 37 | 56 |

## By annotated events

| Group | Utts | Speakers | Ref. words | WER | CER | S | D | I |
|---|---|---|---|---|---|---|---|---|
| none | 183 | 1 | 1122 | 85.65% | 58.97% | 651 | 128 | 182 |
| unknown | 128 | 2 | 2523 | 18.83% | 3.98% | 382 | 37 | 56 |

## By topic

| Group | Utts | Speakers | Ref. words | WER | CER | S | D | I |
|---|---|---|---|---|---|---|---|---|
| T04 | 21 | 1 | 112 | 108.93% | 75.78% | 99 | 10 | 13 |
| T03 | 60 | 1 | 367 | 108.17% | 79.66% | 285 | 55 | 57 |
| T02 | 62 | 1 | 374 | 84.49% | 59.12% | 190 | 45 | 81 |
| T01 | 40 | 1 | 269 | 46.84% | 22.47% | 77 | 18 | 31 |
| Food | 24 | 2 | 480 | 25.21% | 4.45% | 88 | 12 | 21 |
| Hobby | 23 | 2 | 424 | 19.58% | 3.99% | 66 | 5 | 12 |
| Work_Education | 24 | 2 | 460 | 18.04% | 4.55% | 74 | 6 | 3 |
| Family | 30 | 2 | 589 | 16.64% | 3.75% | 80 | 9 | 9 |
| Daily | 27 | 2 | 570 | 15.79% | 3.32% | 74 | 5 | 11 |

## Caveats

- Groups with few utterances or a single speaker confound the grouping factor with speaker identity.
- Recording quality and environment labels are inconsistent across sources and were mapped to coarse categories.
