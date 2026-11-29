# Evaluation report: predictions

> Arsip Speech ASR 5.0 menggunakan referensi uji sebelum koreksi. Lihat [evaluasi pada referensi terkoreksi](../../../../../../../error_analysis/results/mms-1b-refinement/analisis/tambahan/normalisasi_audio-test/report.md) untuk skor akhir pada kondisi yang sama.

- Split: `test` (311 utterances, 3 speakers, 29.9 min)
- Predictions: `/kaggle/working/asr-output/mms-1b-refinement/experiments/normalisasi_audio/predictions/test.json`
- Checkpoint: `/kaggle/working/asr-output/mms-1b-refinement/training/best`
- Decoding: greedy CTC (argmax per frame, collapse repeats, drop blank)
- Normalization: `default` applied to reference and hypothesis

## Overall

| Metric | Rate | Errors | Ref. units | S | D | I |
|---|---|---|---|---|---|---|
| WER | 39.51% | 1440 | 3645 | 1036 | 166 | 238 |
| CER | 21.24% | 4847 | 22820 | 2482 | 1270 | 1095 |

Corpus rates are total errors divided by total reference units (not the mean of per-utterance rates).

Per-utterance WER: mean 61.66%, median 50.00%; 7 perfect, 108 at >=100%; 0 empty hypotheses.

## Examples

| Record | Speaker | Reference | Prediction | WER | CER |
|---|---|---|---|---|---|
| `K04:S08:S08_T01_002.wav` | K04:S08 | umur abdi ayeuna dua puluh taun | umur abdi ayeuna dua puluh taun | 0.00% | 0.00% |
| `K08:S05:S05_T04_003.wav` | K08:S05 | nu ngajadikeun betah téh sabab sok aya hal anyar nu bisa dipelajari mimiti mah loba nu teu kaharti tapi pas programna hasil jalan aya rasa puas sorangan | nu ngajadikeun betah téh sabab sok aya hal anyar nu bisa dipelajari mimiti mah loba nu teu kaharti tapi pas programna hasil jalan aya rasa puah sorangan | 3.70% | 0.66% |
| `K08:S05:S05_T01_012.wav` | K08:S05 | sok aya waé poé nu rasana hayang rebahan hungkul tapi nya kudu tetep dijalankeun anu penting aya waktos keur saré jeung ngecas tanaga deui | sok aya wé poé nu rasana hayang rebahan wungkul tapi nya kudu tetep di jalankeun anu penting aya waktos keur saré jeung ngecas tnaga deui | 20.83% | 2.90% |
| `K04:S08:S08_T01_031.wav` | K04:S08 | gumantung kana saha anu keur diajak ngobrol | awa gu mantung kana saha anu keur diajak ngobro | 57.14% | 13.95% |
| `K04:S08:S08_T03_044.wav` | K04:S08 | topik obrolanana rupa rupa | kuwarga biasana kamit | 100.00% | 76.92% |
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

`K08:S05:S05_T01_012.wav`

```text
REF: sok aya waé poé nu rasana hayang rebahan hungkul tapi nya kudu tetep *  dijalankeun anu penting aya waktos keur saré jeung ngecas tanaga deui
HYP: sok aya wé  poé nu rasana hayang rebahan wungkul tapi nya kudu tetep di jalankeun   anu penting aya waktos keur saré jeung ngecas tnaga  deui
             S                                S                           I  S                                                         S
```

`K04:S08:S08_T01_031.wav`

```text
REF: *   *  gumantung kana saha anu keur diajak ngobrol
HYP: awa gu mantung   kana saha anu keur diajak ngobro 
     I   I  S                                   S
```

`K04:S08:S08_T03_044.wav`

```text
REF: topik   obrolanana rupa rupa 
HYP: kuwarga biasana    *    kamit
     S       S          D    S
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
| other | 348 |
| near_miss | 316 |
| segmentation | 58 |

`segmentation`: only word boundaries differ; `near_miss`: substitution within about one character per three; `other`: different word, deletion, or insertion.

## Most frequent word substitutions

| Reference | Prediction | Count |
|---|---|---|
| manéh | anjeun | 12 |
| jadwal | jadwa | 5 |
| barang | bareng | 4 |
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
| abdi | 139 | 41 | 29.50% | 487 |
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
| ka | 9 |
| abdi | 8 |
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
| abdi | 8 |
| na | 8 |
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
| uncommon (3-9) | 578 | 229 | 38.06% |
| common (>=10) | 2434 | 217 | 26.58% |

## Character confusions

| Reference char | Predicted char | Count |
|---|---|---|
| u | a | 54 |
| a | e | 50 |
| a | u | 49 |
| é | e | 46 |
| a | <space> | 40 |
| <space> | a | 40 |
| e | a | 39 |
| a | i | 32 |
| i | a | 29 |
| a | n | 26 |
| n | <space> | 24 |
| n | a | 24 |
| a | g | 23 |
| g | a | 21 |
| h | n | 18 |

## By speaker

| Group | Utts | Speakers | Ref. words | WER | CER | S | D | I |
|---|---|---|---|---|---|---|---|---|
| K04:S08 | 183 | 1 | 1122 | 85.83% | 59.04% | 652 | 128 | 183 |
| K08:S06 | 62 | 1 | 1163 | 18.92% | 4.15% | 179 | 13 | 28 |
| K08:S05 | 66 | 1 | 1360 | 18.90% | 3.83% | 205 | 25 | 27 |

## By source corpus

| Group | Utts | Speakers | Ref. words | WER | CER | S | D | I |
|---|---|---|---|---|---|---|---|---|
| K04 | 183 | 1 | 1122 | 85.83% | 59.04% | 652 | 128 | 183 |
| K08 | 128 | 2 | 2523 | 18.91% | 3.98% | 384 | 38 | 55 |

## By gender

| Group | Utts | Speakers | Ref. words | WER | CER | S | D | I |
|---|---|---|---|---|---|---|---|---|
| m | 249 | 2 | 2482 | 49.15% | 29.54% | 857 | 153 | 210 |
| f | 62 | 1 | 1163 | 18.92% | 4.15% | 179 | 13 | 28 |

## By utterance duration

| Group | Utts | Speakers | Ref. words | WER | CER | S | D | I |
|---|---|---|---|---|---|---|---|---|
| <3 s | 78 | 1 | 344 | 95.64% | 67.28% | 227 | 40 | 62 |
| 3-6 s | 123 | 3 | 977 | 68.68% | 45.90% | 454 | 92 | 125 |
| 6-10 s | 50 | 3 | 900 | 19.33% | 4.24% | 140 | 18 | 16 |
| >=10 s | 60 | 2 | 1424 | 18.68% | 3.70% | 215 | 16 | 35 |

## By native status

| Group | Utts | Speakers | Ref. words | WER | CER | S | D | I |
|---|---|---|---|---|---|---|---|---|
| unknown | 183 | 1 | 1122 | 85.83% | 59.04% | 652 | 128 | 183 |
| native | 128 | 2 | 2523 | 18.91% | 3.98% | 384 | 38 | 55 |

## By annotated events

| Group | Utts | Speakers | Ref. words | WER | CER | S | D | I |
|---|---|---|---|---|---|---|---|---|
| none | 183 | 1 | 1122 | 85.83% | 59.04% | 652 | 128 | 183 |
| unknown | 128 | 2 | 2523 | 18.91% | 3.98% | 384 | 38 | 55 |

## By topic

| Group | Utts | Speakers | Ref. words | WER | CER | S | D | I |
|---|---|---|---|---|---|---|---|---|
| T04 | 21 | 1 | 112 | 108.93% | 75.78% | 99 | 10 | 13 |
| T03 | 60 | 1 | 367 | 108.17% | 79.66% | 285 | 55 | 57 |
| T02 | 62 | 1 | 374 | 84.49% | 59.20% | 190 | 45 | 81 |
| T01 | 40 | 1 | 269 | 47.58% | 22.65% | 78 | 18 | 32 |
| Food | 24 | 2 | 480 | 25.42% | 4.48% | 90 | 12 | 20 |
| Hobby | 23 | 2 | 424 | 19.81% | 4.03% | 66 | 6 | 12 |
| Work_Education | 24 | 2 | 460 | 18.04% | 4.55% | 74 | 6 | 3 |
| Family | 30 | 2 | 589 | 16.64% | 3.75% | 80 | 9 | 9 |
| Daily | 27 | 2 | 570 | 15.79% | 3.29% | 74 | 5 | 11 |

## Caveats

- Groups with few utterances or a single speaker confound the grouping factor with speaker identity.
- Recording quality and environment labels are inconsistent across sources and were mapped to coarse categories.
