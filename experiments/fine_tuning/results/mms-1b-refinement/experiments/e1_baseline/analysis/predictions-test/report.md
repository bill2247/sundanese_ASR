# Evaluation report: predictions

> Arsip Speech ASR 5.0 menggunakan referensi uji sebelum koreksi. Lihat [evaluasi pada referensi terkoreksi](../../../../../../../error_analysis/results/mms-1b-refinement/analisis/tambahan/e1_baseline-test/report.md) untuk skor akhir pada kondisi yang sama.

- Split: `test` (311 utterances, 3 speakers, 29.9 min)
- Predictions: `/kaggle/working/asr-output/mms-1b-refinement/experiments/e1_baseline/predictions/test.json`
- Checkpoint: `facebook/mms-1b-all@3d33597edbdaaba14a8e858e2c8caa76e3cec0cd · sun`
- Decoding: greedy CTC (argmax per frame, collapse repeats, drop blank)
- Normalization: `default` applied to reference and hypothesis

## Overall

| Metric | Rate | Errors | Ref. units | S | D | I |
|---|---|---|---|---|---|---|
| WER | 45.93% | 1674 | 3645 | 1282 | 257 | 135 |
| CER | 22.48% | 5130 | 22820 | 2593 | 1783 | 754 |

Corpus rates are total errors divided by total reference units (not the mean of per-utterance rates).

Per-utterance WER: mean 64.44%, median 55.56%; 3 perfect, 107 at >=100%; 0 empty hypotheses.

## Examples

| Record | Speaker | Reference | Prediction | WER | CER |
|---|---|---|---|---|---|
| `K04:S08:S08_T01_001.wav` | K04:S08 | halo perkenalkeun nami abdi sabil | halo perkenalkeun nami abdi sabil | 0.00% | 0.00% |
| `K08:S06:S06_T01_010.wav` | K08:S06 | kadang abdi kedah ngabagi waktos sacara taliti supaya teu aya nu katunda sanaos matak capé sakedik sakedik upami aya kamajuan mah rasana leuwih tenang | kadang abdi kedah ngabagi waktos sacara taliti supaya teu aya nu katunda sanaos matak cape sakedik sakedik upami aya kamajuan mah rasana leuwih tenang | 4.17% | 0.67% |
| `K08:S05:S05_T04_001.wav` | K08:S05 | kunaon manéh milih jurusan jeung pagawéan nu ayeuna kumaha mimitina nepi ka dieu | ku naon maneh milih jurusan jeung pagawean nu ayeuna kumaha mimitina nepi ka dieu | 30.77% | 3.75% |
| `K04:S08:S08_T01_034.wav` | K04:S08 | lamun ngobrol jeung jalma anu geus wawuh | lamun ngobrul jeung jalma annu bb | 57.14% | 27.50% |
| `K04:S08:S08_T03_060.wav` | K04:S08 | hal anu pangpentingna mah urang bisa silih rojong jeung silih hormat | abegje kanang kagung cukup ku dahar bebanungan ngolgrol | 100.00% | 75.00% |
| `K04:S08:S08_T03_025.wav` | K04:S08 | tina pagawéanana | ii damnal janten pada etan | 250.00% | 112.50% |

Word alignments (S = substitution, D = deletion, I = insertion):

`K04:S08:S08_T01_001.wav`

```text
REF: halo perkenalkeun nami abdi sabil
HYP: halo perkenalkeun nami abdi sabil
```

`K08:S06:S06_T01_010.wav`

```text
REF: kadang abdi kedah ngabagi waktos sacara taliti supaya teu aya nu katunda sanaos matak capé sakedik sakedik upami aya kamajuan mah rasana leuwih tenang
HYP: kadang abdi kedah ngabagi waktos sacara taliti supaya teu aya nu katunda sanaos matak cape sakedik sakedik upami aya kamajuan mah rasana leuwih tenang
                                                                                           S
```

`K08:S05:S05_T04_001.wav`

```text
REF: *  kunaon manéh milih jurusan jeung pagawéan nu ayeuna kumaha mimitina nepi ka dieu
HYP: ku naon   maneh milih jurusan jeung pagawean nu ayeuna kumaha mimitina nepi ka dieu
     I  S      S                         S
```

`K04:S08:S08_T01_034.wav`

```text
REF: lamun ngobrol jeung jalma anu  geus wawuh
HYP: lamun ngobrul jeung jalma annu *    bb   
           S                   S    D    S
```

`K04:S08:S08_T03_060.wav`

```text
REF: hal    anu    pangpentingna mah   urang bisa  silih rojong jeung      silih hormat  
HYP: abegje kanang kagung        cukup ku    dahar *     *      bebanungan *     ngolgrol
     S      S      S             S     S     S     D     D      S          D     S
```

`K04:S08:S08_T03_025.wav`

```text
REF: *  tina   *      pagawéanana *   
HYP: ii damnal janten pada        etan
     I  S      I      S           I
```

## Error types

| Error span type | Count |
|---|---|
| near_miss | 557 |
| other | 354 |
| segmentation | 48 |

`segmentation`: only word boundaries differ; `near_miss`: substitution within about one character per three; `other`: different word, deletion, or insertion.

## Most frequent word substitutions

| Reference | Prediction | Count |
|---|---|---|
| téh | teh | 37 |
| éta | eta | 17 |
| abdi | abi | 17 |
| ogé | oge | 15 |
| manéh | anjeun | 12 |
| poé | poe | 11 |
| gawé | gawe | 11 |
| béda | beda | 9 |
| abdi | apdi | 7 |
| waé | wae | 7 |
| kuliah | kulia | 6 |
| manéh | maneh | 6 |
| gaduh | gadu | 6 |
| gé | ge | 5 |
| desain | disain | 5 |

## Most often misrecognized reference words

(words occurring at least 3 times)

| Word | Occurrences | Errors (S+D) | Error rate | Train count |
|---|---|---|---|---|
| abdi | 139 | 70 | 50.36% | 487 |
| téh | 42 | 42 | 100.00% | 307 |
| ogé | 28 | 28 | 100.00% | 117 |
| jeung | 90 | 26 | 28.89% | 197 |
| kadang | 39 | 23 | 58.97% | 50 |
| kuliah | 33 | 21 | 63.64% | 85 |
| éta | 20 | 20 | 100.00% | 95 |
| lamun | 33 | 20 | 60.61% | 32 |
| keur | 28 | 19 | 67.86% | 84 |
| anu | 44 | 19 | 43.18% | 236 |
| manéh | 18 | 18 | 100.00% | 0 |
| ka | 34 | 16 | 47.06% | 192 |
| aya | 65 | 16 | 24.62% | 238 |
| di | 36 | 15 | 41.67% | 271 |
| waé | 14 | 14 | 100.00% | 17 |

## Deleted and inserted words

| Deleted word | Count |
|---|---|
| abdi | 16 |
| di | 12 |
| ka | 11 |
| kadang | 7 |
| ku | 7 |
| keur | 6 |
| lamun | 6 |
| mun | 6 |
| ti | 4 |
| kuliah | 4 |

| Inserted word | Count |
|---|---|
| ku | 8 |
| ka | 5 |
| abdi | 3 |
| imah | 3 |
| a | 3 |
| isuk | 3 |
| uliah | 3 |
| di | 3 |
| eta | 3 |
| ti | 2 |

## Effect of word frequency in the training set

| Train frequency | Ref. tokens | Distinct words | Token error rate (S+D) |
|---|---|---|---|
| unseen in train (0) | 352 | 237 | 52.84% |
| rare (1-2) | 281 | 158 | 46.26% |
| uncommon (3-9) | 578 | 229 | 47.58% |
| common (>=10) | 2434 | 217 | 38.95% |

## Character confusions

| Reference char | Predicted char | Count |
|---|---|---|
| é | e | 268 |
| a | e | 71 |
| u | a | 55 |
| e | a | 38 |
| i | a | 37 |
| a | <space> | 33 |
| a | i | 29 |
| n | a | 28 |
| a | u | 28 |
| <space> | a | 28 |
| a | n | 26 |
| h | n | 20 |
| <space> | e | 19 |
| k | a | 19 |
| a | o | 18 |

## By speaker

| Group | Utts | Speakers | Ref. words | WER | CER | S | D | I |
|---|---|---|---|---|---|---|---|---|
| K04:S08 | 183 | 1 | 1122 | 84.76% | 58.70% | 659 | 187 | 105 |
| K08:S05 | 66 | 1 | 1360 | 30.22% | 6.18% | 347 | 50 | 14 |
| K08:S06 | 62 | 1 | 1163 | 26.83% | 5.68% | 276 | 20 | 16 |

## By source corpus

| Group | Utts | Speakers | Ref. words | WER | CER | S | D | I |
|---|---|---|---|---|---|---|---|---|
| K04 | 183 | 1 | 1122 | 84.76% | 58.70% | 659 | 187 | 105 |
| K08 | 128 | 2 | 2523 | 28.66% | 5.94% | 623 | 70 | 30 |

## By gender

| Group | Utts | Speakers | Ref. words | WER | CER | S | D | I |
|---|---|---|---|---|---|---|---|---|
| m | 249 | 2 | 2482 | 54.88% | 30.64% | 1006 | 237 | 119 |
| f | 62 | 1 | 1163 | 26.83% | 5.68% | 276 | 20 | 16 |

## By utterance duration

| Group | Utts | Speakers | Ref. words | WER | CER | S | D | I |
|---|---|---|---|---|---|---|---|---|
| <3 s | 78 | 1 | 344 | 90.41% | 66.81% | 208 | 61 | 42 |
| 3-6 s | 123 | 3 | 977 | 71.34% | 46.00% | 499 | 131 | 67 |
| 6-10 s | 50 | 3 | 900 | 30.11% | 6.40% | 231 | 30 | 10 |
| >=10 s | 60 | 2 | 1424 | 27.74% | 5.57% | 344 | 35 | 16 |

## By native status

| Group | Utts | Speakers | Ref. words | WER | CER | S | D | I |
|---|---|---|---|---|---|---|---|---|
| unknown | 183 | 1 | 1122 | 84.76% | 58.70% | 659 | 187 | 105 |
| native | 128 | 2 | 2523 | 28.66% | 5.94% | 623 | 70 | 30 |

## By annotated events

| Group | Utts | Speakers | Ref. words | WER | CER | S | D | I |
|---|---|---|---|---|---|---|---|---|
| none | 183 | 1 | 1122 | 84.76% | 58.70% | 659 | 187 | 105 |
| unknown | 128 | 2 | 2523 | 28.66% | 5.94% | 623 | 70 | 30 |

## By topic

| Group | Utts | Speakers | Ref. words | WER | CER | S | D | I |
|---|---|---|---|---|---|---|---|---|
| T04 | 21 | 1 | 112 | 105.36% | 74.97% | 87 | 22 | 9 |
| T03 | 60 | 1 | 367 | 103.81% | 78.63% | 276 | 66 | 39 |
| T02 | 62 | 1 | 374 | 82.62% | 57.50% | 208 | 65 | 36 |
| T01 | 40 | 1 | 269 | 53.16% | 25.46% | 88 | 34 | 21 |
| Family | 30 | 2 | 589 | 30.39% | 6.66% | 148 | 21 | 10 |
| Hobby | 23 | 2 | 424 | 29.48% | 5.88% | 108 | 12 | 5 |
| Work_Education | 24 | 2 | 460 | 29.13% | 6.35% | 120 | 9 | 5 |
| Food | 24 | 2 | 480 | 28.12% | 5.34% | 117 | 12 | 6 |
| Daily | 27 | 2 | 570 | 26.32% | 5.40% | 130 | 16 | 4 |

## Caveats

- Groups with few utterances or a single speaker confound the grouping factor with speaker identity.
- Recording quality and environment labels are inconsistent across sources and were mapped to coarse categories.
