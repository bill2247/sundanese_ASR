# Evaluation report: training

> Arsip Speech ASR 5.0 menggunakan referensi uji sebelum koreksi. Lihat [evaluasi pada referensi terkoreksi](../../../../../../../error_analysis/results/mms-1b-refinement/analisis/e5/minimal/utama-test/report.md) untuk skor akhir pada kondisi yang sama.

- Split: `test` (311 utterances, 3 speakers, 29.9 min)
- Predictions: `/kaggle/working/asr-output/mms-1b-refinement/training/test.json`
- Checkpoint: `/kaggle/working/asr-output/mms-1b-refinement/training/best`
- Decoding: greedy CTC (argmax per frame, collapse repeats, drop blank)
- Normalization: `minimal` applied to reference and hypothesis

## Overall

| Metric | Rate | Errors | Ref. units | S | D | I |
|---|---|---|---|---|---|---|
| WER | 57.41% | 2060 | 3588 | 1644 | 143 | 273 |
| CER | 24.57% | 5752 | 23414 | 2935 | 1791 | 1026 |

Corpus rates are total errors divided by total reference units (not the mean of per-utterance rates).

Per-utterance WER: mean 75.12%, median 65.22%; 0 perfect, 117 at >=100%; 0 empty hypotheses.

## Examples

| Record | Speaker | Reference | Prediction | WER | CER |
|---|---|---|---|---|---|
| `K08:S05:S05_T02_008.wav` | K08:S05 | Aya pangalaman jeung kulawarga nu nepi ka ayeuna teu bisa dipopohokeun teu? | aya pangalaman jeung kulawarga nu nepi ka ayeuna teu bisa dipopohokeun t | 16.67% | 5.33% |
| `K08:S05:S05_T03_007.wav` | K08:S05 | Abdi mah resepna mun dahar bareng téh mesen sababaraha menu tuluy dibagi. Jadi nu datang teu ngan nyobaan hiji rasa hungkul, tapi bisa ngarasa suasana dahar Sunda ogé. | abdi mah resepna mundahar bareng téh meseng sababaraha mennu tuluy di bagi jadi nu datang teu ngan nyobaan hiji rasa wungkul tapi bisa ngarasa suasana dahar sunda ogé | 39.29% | 6.59% |
| `K08:S06:S06_T01_001.wav` | K08:S06 | Cing caritakeun, biasana ti hudang isuk-isuk dugi ka badé saré deui, kagiatan manéh naon waé? | cing caritakeun biasana ti hudang isuk isuk dugi ka bada saré deui kagiatan anjeun naon waé | 53.33% | 11.83% |
| `K04:S08:S08_T02_006.wav` | K04:S08 | Lamun poé éta aya kuliah isuk, | sekeun lamun poe eta aya kuliah | 83.33% | 53.33% |
| `K04:S08:S08_T04_014.wav` | K04:S08 | jeung bisa nyumponan | ken dipanggihan pikeun | 100.00% | 85.00% |
| `K04:S08:S08_T03_025.wav` | K04:S08 | Tina pagawéanana, | i damel janten padaeuta | 200.00% | 105.88% |

Word alignments (S = substitution, D = deletion, I = insertion):

`K08:S05:S05_T02_008.wav`

```text
REF: Aya pangalaman jeung kulawarga nu nepi ka ayeuna teu bisa dipopohokeun teu?
HYP: aya pangalaman jeung kulawarga nu nepi ka ayeuna teu bisa dipopohokeun t   
     S                                                                      S
```

`K08:S05:S05_T03_007.wav`

```text
REF: Abdi mah resepna mun dahar    bareng téh mesen  sababaraha menu  tuluy *  dibagi. Jadi nu datang teu ngan nyobaan hiji rasa hungkul, tapi bisa ngarasa suasana dahar Sunda ogé.
HYP: abdi mah resepna *   mundahar bareng téh meseng sababaraha mennu tuluy di bagi    jadi nu datang teu ngan nyobaan hiji rasa wungkul  tapi bisa ngarasa suasana dahar sunda ogé 
     S                D   S                   S                 S           I  S       S                                         S                                        S     S
```

`K08:S06:S06_T01_001.wav`

```text
REF: Cing caritakeun, biasana ti hudang *    isuk-isuk dugi ka badé saré deui, kagiatan manéh  naon waé?
HYP: cing caritakeun  biasana ti hudang isuk isuk      dugi ka bada saré deui  kagiatan anjeun naon waé 
     S    S                             I    S                 S         S              S           S
```

`K04:S08:S08_T02_006.wav`

```text
REF: *      Lamun poé éta aya kuliah isuk,
HYP: sekeun lamun poe eta aya kuliah *    
     I      S     S   S              D
```

`K04:S08:S08_T04_014.wav`

```text
REF: jeung bisa        nyumponan
HYP: ken   dipanggihan pikeun   
     S     S           S
```

`K04:S08:S08_T03_025.wav`

```text
REF: Tina *     *      pagawéanana,
HYP: i    damel janten padaeuta    
     S    I     I      S
```

## Error types

| Error span type | Count |
|---|---|
| near_miss | 818 |
| other | 456 |
| segmentation | 33 |

`segmentation`: only word boundaries differ; `near_miss`: substitution within about one character per three; `other`: different word, deletion, or insertion.

## Most frequent word substitutions

| Reference | Prediction | Count |
|---|---|---|
| Abdi | abdi | 15 |
| Mun | mun | 15 |
| Nu | nu | 12 |
| Ari | ari | 10 |
| Di | di | 9 |
| Lamun | lamun | 8 |
| manéh | anjeun | 8 |
| Aya | aya | 7 |
| naon? | naon | 7 |
| Kadang | kadang | 7 |
| Ti | ti | 7 |
| Tapi | tapi | 6 |
| deui, | deui | 6 |
| Sok | sok | 6 |
| sorangan. | sorangan | 6 |

## Most often misrecognized reference words

(words occurring at least 3 times)

| Word | Occurrences | Errors (S+D) | Error rate | Train count |
|---|---|---|---|---|
| abdi | 107 | 31 | 28.97% | 407 |
| jeung | 88 | 25 | 28.41% | 192 |
| Abdi | 21 | 21 | 100.00% | 60 |
| Lamun | 16 | 16 | 100.00% | 10 |
| Mun | 16 | 16 | 100.00% | 26 |
| anu | 42 | 16 | 38.10% | 225 |
| ka | 34 | 14 | 41.18% | 188 |
| keur | 28 | 13 | 46.43% | 84 |
| Ari | 12 | 12 | 100.00% | 30 |
| Nu | 12 | 12 | 100.00% | 17 |
| ogé | 25 | 11 | 44.00% | 103 |
| di | 26 | 11 | 42.31% | 254 |
| Di | 10 | 10 | 100.00% | 12 |
| Sanggeus | 10 | 10 | 100.00% | 13 |
| henteu | 17 | 10 | 58.82% | 13 |

## Deleted and inserted words

| Deleted word | Count |
|---|---|
| ka | 9 |
| abdi | 7 |
| keur | 5 |
| di | 4 |
| ku | 4 |
| nu | 4 |
| téh | 3 |
| jeung | 3 |
| rumah | 2 |
| abdi. | 2 |

| Inserted word | Count |
|---|---|
| di | 14 |
| na | 10 |
| abdi | 9 |
| ka | 8 |
| ci | 7 |
| masing | 5 |
| isuk | 4 |
| kuliah | 4 |
| ku | 4 |
| ti | 3 |

## Effect of word frequency in the training set

| Train frequency | Ref. tokens | Distinct words | Token error rate (S+D) |
|---|---|---|---|
| unseen in train (0) | 593 | 463 | 83.64% |
| rare (1-2) | 384 | 255 | 70.05% |
| uncommon (3-9) | 645 | 261 | 56.59% |
| common (>=10) | 1966 | 200 | 33.42% |

## Character confusions

| Reference char | Predicted char | Count |
|---|---|---|
| u | a | 51 |
| A | a | 48 |
| é | e | 48 |
| a | e | 47 |
| S | s | 46 |
| a | u | 46 |
| a | <space> | 45 |
| - | <space> | 41 |
| e | a | 40 |
| <space> | a | 36 |
| i | a | 33 |
| a | i | 32 |
| a | n | 28 |
| n | a | 26 |
| M | m | 26 |

## By speaker

| Group | Utts | Speakers | Ref. words | WER | CER | S | D | I |
|---|---|---|---|---|---|---|---|---|
| K04:S08 | 183 | 1 | 1101 | 92.19% | 60.49% | 722 | 109 | 184 |
| K08:S06 | 62 | 1 | 1137 | 42.39% | 8.16% | 420 | 10 | 52 |
| K08:S05 | 66 | 1 | 1350 | 41.70% | 8.15% | 502 | 24 | 37 |

## By source corpus

| Group | Utts | Speakers | Ref. words | WER | CER | S | D | I |
|---|---|---|---|---|---|---|---|---|
| K04 | 183 | 1 | 1101 | 92.19% | 60.49% | 722 | 109 | 184 |
| K08 | 128 | 2 | 2487 | 42.02% | 8.16% | 922 | 34 | 89 |

## By gender

| Group | Utts | Speakers | Ref. words | WER | CER | S | D | I |
|---|---|---|---|---|---|---|---|---|
| m | 249 | 2 | 2451 | 64.38% | 32.52% | 1224 | 133 | 221 |
| f | 62 | 1 | 1137 | 42.39% | 8.16% | 420 | 10 | 52 |

## By utterance duration

| Group | Utts | Speakers | Ref. words | WER | CER | S | D | I |
|---|---|---|---|---|---|---|---|---|
| <3 s | 78 | 1 | 337 | 101.48% | 68.68% | 243 | 35 | 64 |
| 3-6 s | 123 | 3 | 962 | 79.21% | 47.95% | 559 | 78 | 125 |
| 6-10 s | 50 | 3 | 886 | 41.20% | 8.30% | 319 | 17 | 29 |
| >=10 s | 60 | 2 | 1403 | 42.12% | 7.84% | 523 | 13 | 55 |

## By native status

| Group | Utts | Speakers | Ref. words | WER | CER | S | D | I |
|---|---|---|---|---|---|---|---|---|
| unknown | 183 | 1 | 1101 | 92.19% | 60.49% | 722 | 109 | 184 |
| native | 128 | 2 | 2487 | 42.02% | 8.16% | 922 | 34 | 89 |

## By annotated events

| Group | Utts | Speakers | Ref. words | WER | CER | S | D | I |
|---|---|---|---|---|---|---|---|---|
| none | 183 | 1 | 1101 | 92.19% | 60.49% | 722 | 109 | 184 |
| unknown | 128 | 2 | 2487 | 42.02% | 8.16% | 922 | 34 | 89 |

## By topic

| Group | Utts | Speakers | Ref. words | WER | CER | S | D | I |
|---|---|---|---|---|---|---|---|---|
| T03 | 60 | 1 | 360 | 110.83% | 79.62% | 296 | 47 | 56 |
| T04 | 21 | 1 | 111 | 109.91% | 76.23% | 98 | 10 | 14 |
| T02 | 62 | 1 | 364 | 92.31% | 60.49% | 222 | 34 | 80 |
| T01 | 40 | 1 | 266 | 59.40% | 26.92% | 106 | 18 | 34 |
| Food | 24 | 2 | 474 | 48.10% | 8.96% | 193 | 10 | 25 |
| Family | 30 | 2 | 578 | 41.87% | 8.12% | 213 | 9 | 20 |
| Hobby | 23 | 2 | 417 | 41.73% | 7.93% | 150 | 5 | 19 |
| Daily | 27 | 2 | 562 | 39.50% | 7.49% | 198 | 5 | 19 |
| Work_Education | 24 | 2 | 456 | 39.25% | 8.38% | 168 | 5 | 6 |

## Caveats

- Groups with few utterances or a single speaker confound the grouping factor with speaker identity.
- Recording quality and environment labels are inconsistent across sources and were mapped to coarse categories.
