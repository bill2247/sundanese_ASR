# Evaluation report: training

> Arsip Speech ASR 5.0 menggunakan referensi uji sebelum koreksi. Lihat [evaluasi pada referensi terkoreksi](../../../../../../../error_analysis/results/mms-1b-refinement/analisis/e5/fold_accents/utama-test/report.md) untuk skor akhir pada kondisi yang sama.

- Split: `test` (311 utterances, 3 speakers, 29.9 min)
- Predictions: `/kaggle/working/asr-output/mms-1b-refinement/training/test.json`
- Checkpoint: `/kaggle/working/asr-output/mms-1b-refinement/training/best`
- Decoding: greedy CTC (argmax per frame, collapse repeats, drop blank)
- Normalization: `fold_accents` applied to reference and hypothesis

## Overall

| Metric | Rate | Errors | Ref. units | S | D | I |
|---|---|---|---|---|---|---|
| WER | 38.24% | 1394 | 3645 | 985 | 168 | 241 |
| CER | 20.81% | 4749 | 22820 | 2314 | 1303 | 1132 |

Corpus rates are total errors divided by total reference units (not the mean of per-utterance rates).

Per-utterance WER: mean 60.13%, median 42.86%; 9 perfect, 107 at >=100%; 0 empty hypotheses.

## Examples

| Record | Speaker | Reference | Prediction | WER | CER |
|---|---|---|---|---|---|
| `K04:S08:S08_T01_002.wav` | K04:S08 | umur abdi ayeuna dua puluh taun | umur abdi ayeuna dua puluh taun | 0.00% | 0.00% |
| `K08:S05:S05_T04_003.wav` | K08:S05 | nu ngajadikeun betah teh sabab sok aya hal anyar nu bisa dipelajari mimiti mah loba nu teu kaharti tapi pas programna hasil jalan aya rasa puas sorangan | nu ngajadikeun betah teh sabab sok aya hal anyar nu bisa dipelajari mimiti mah loba nu teu kaharti tapi pas programna hasil jalan aya rasa puah sorangan | 3.70% | 0.66% |
| `K08:S06:S06_T03_001.wav` | K08:S06 | naon jajanan atawa kadaharan sunda karesep maneh kumaha cara nyieunna | naon diajanan atawa kadaharan sunda karesep anjeun kumaha cara nyieunna | 20.00% | 8.70% |
| `K08:S06:S06_T03_003.wav` | K08:S06 | cimol biasana didamel tina aci nu dicampur cai sareng bumbu terus diulen dibuleudkeun sareng digoreng lamun tos asak raoseun upami dibere bumbu bubuk | ci mel biasana didamel tina aci nu dicampur cai sareng bumbu terus di uleun di buleutkeun sareng di goreng lamun tos asak rausen upami dibere bumbu bu buk | 47.83% | 6.71% |
| `K04:S08:S08_T02_048.wav` | K04:S08 | tuluy neruskeun tugas atawa diajar deui | abdi biasana tuang tuluy nereskeun | 100.00% | 76.92% |
| `K04:S08:S08_T03_025.wav` | K04:S08 | tina pagaweanana | i damel janten padaeuta | 200.00% | 106.25% |

Word alignments (S = substitution, D = deletion, I = insertion):

`K04:S08:S08_T01_002.wav`

```text
REF: umur abdi ayeuna dua puluh taun
HYP: umur abdi ayeuna dua puluh taun
```

`K08:S05:S05_T04_003.wav`

```text
REF: nu ngajadikeun betah teh sabab sok aya hal anyar nu bisa dipelajari mimiti mah loba nu teu kaharti tapi pas programna hasil jalan aya rasa puas sorangan
HYP: nu ngajadikeun betah teh sabab sok aya hal anyar nu bisa dipelajari mimiti mah loba nu teu kaharti tapi pas programna hasil jalan aya rasa puah sorangan
                                                                                                                                                S
```

`K08:S06:S06_T03_001.wav`

```text
REF: naon jajanan  atawa kadaharan sunda karesep maneh  kumaha cara nyieunna
HYP: naon diajanan atawa kadaharan sunda karesep anjeun kumaha cara nyieunna
          S                                      S
```

`K08:S06:S06_T03_003.wav`

```text
REF: *  cimol biasana didamel tina aci nu dicampur cai sareng bumbu terus *  diulen *  dibuleudkeun sareng *  digoreng lamun tos asak raoseun upami dibere bumbu *  bubuk
HYP: ci mel   biasana didamel tina aci nu dicampur cai sareng bumbu terus di uleun  di buleutkeun   sareng di goreng   lamun tos asak rausen  upami dibere bumbu bu buk  
     I  S                                                                 I  S      I  S                   I  S                       S                          I  S
```

`K04:S08:S08_T02_048.wav`

```text
REF: tuluy neruskeun tugas atawa diajar deui     
HYP: abdi  biasana   tuang *     tuluy  nereskeun
     S     S         S     D     S      S
```

`K04:S08:S08_T03_025.wav`

```text
REF: tina *     *      pagaweanana
HYP: i    damel janten padaeuta   
     S    I     I      S
```

## Error types

| Error span type | Count |
|---|---|
| other | 347 |
| near_miss | 279 |
| segmentation | 59 |

`segmentation`: only word boundaries differ; `near_miss`: substitution within about one character per three; `other`: different word, deletion, or insertion.

## Most frequent word substitutions

| Reference | Prediction | Count |
|---|---|---|
| maneh | anjeun | 12 |
| barang | bareng | 4 |
| jadwal | jadwa | 4 |
| bageur | bager | 4 |
| kuliah | kulia | 3 |
| atuh | atu | 3 |
| kunaon | naon | 3 |
| tanggung | tang | 3 |
| cimol | ci | 3 |
| nu | anu | 3 |
| akhir | ahir | 3 |
| abdi | abi | 3 |
| abdi | abbdi | 2 |
| lamun | namun | 2 |
| kadang | kadeng | 2 |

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
| maneh | 18 | 12 | 66.67% | 0 |
| keur | 28 | 12 | 42.86% | 84 |
| cimol | 11 | 11 | 100.00% | 0 |
| di | 36 | 11 | 30.56% | 271 |
| henteu | 17 | 10 | 58.82% | 17 |
| nu | 93 | 10 | 10.75% | 174 |
| pikeun | 12 | 9 | 75.00% | 51 |
| kadaharan | 18 | 9 | 50.00% | 41 |

## Deleted and inserted words

| Deleted word | Count |
|---|---|
| abdi | 9 |
| ka | 9 |
| keur | 5 |
| di | 4 |
| ku | 4 |
| nu | 4 |
| teh | 3 |
| isuk | 3 |
| kuliah | 3 |
| lamun | 3 |

| Inserted word | Count |
|---|---|
| di | 13 |
| na | 10 |
| abdi | 9 |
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
| unseen in train (0) | 343 | 229 | 54.23% |
| rare (1-2) | 279 | 157 | 43.73% |
| uncommon (3-9) | 583 | 231 | 36.02% |
| common (>=10) | 2440 | 219 | 26.02% |

## Character confusions

| Reference char | Predicted char | Count |
|---|---|---|
| u | a | 54 |
| a | u | 52 |
| e | a | 51 |
| a | e | 47 |
| a | <space> | 40 |
| <space> | a | 37 |
| a | i | 29 |
| a | n | 26 |
| i | a | 25 |
| n | a | 24 |
| a | g | 23 |
| n | <space> | 20 |
| e | <space> | 20 |
| g | a | 19 |
| a | o | 19 |

## By speaker

| Group | Utts | Speakers | Ref. words | WER | CER | S | D | I |
|---|---|---|---|---|---|---|---|---|
| K04:S08 | 183 | 1 | 1122 | 83.42% | 58.23% | 620 | 131 | 185 |
| K08:S05 | 66 | 1 | 1360 | 18.46% | 3.71% | 200 | 24 | 27 |
| K08:S06 | 62 | 1 | 1163 | 17.80% | 3.75% | 165 | 13 | 29 |

## By source corpus

| Group | Utts | Speakers | Ref. words | WER | CER | S | D | I |
|---|---|---|---|---|---|---|---|---|
| K04 | 183 | 1 | 1122 | 83.42% | 58.23% | 620 | 131 | 185 |
| K08 | 128 | 2 | 2523 | 18.15% | 3.73% | 365 | 37 | 56 |

## By gender

| Group | Utts | Speakers | Ref. words | WER | CER | S | D | I |
|---|---|---|---|---|---|---|---|---|
| m | 249 | 2 | 2482 | 47.82% | 29.10% | 820 | 155 | 212 |
| f | 62 | 1 | 1163 | 17.80% | 3.75% | 165 | 13 | 29 |

## By utterance duration

| Group | Utts | Speakers | Ref. words | WER | CER | S | D | I |
|---|---|---|---|---|---|---|---|---|
| <3 s | 78 | 1 | 344 | 94.77% | 66.62% | 224 | 40 | 62 |
| 3-6 s | 123 | 3 | 977 | 66.22% | 45.08% | 425 | 95 | 127 |
| 6-10 s | 50 | 3 | 900 | 18.56% | 3.99% | 133 | 18 | 16 |
| >=10 s | 60 | 2 | 1424 | 17.84% | 3.49% | 203 | 15 | 36 |

## By native status

| Group | Utts | Speakers | Ref. words | WER | CER | S | D | I |
|---|---|---|---|---|---|---|---|---|
| unknown | 183 | 1 | 1122 | 83.42% | 58.23% | 620 | 131 | 185 |
| native | 128 | 2 | 2523 | 18.15% | 3.73% | 365 | 37 | 56 |

## By annotated events

| Group | Utts | Speakers | Ref. words | WER | CER | S | D | I |
|---|---|---|---|---|---|---|---|---|
| none | 183 | 1 | 1122 | 83.42% | 58.23% | 620 | 131 | 185 |
| unknown | 128 | 2 | 2523 | 18.15% | 3.73% | 365 | 37 | 56 |

## By topic

| Group | Utts | Speakers | Ref. words | WER | CER | S | D | I |
|---|---|---|---|---|---|---|---|---|
| T04 | 21 | 1 | 112 | 108.93% | 75.51% | 99 | 10 | 13 |
| T03 | 60 | 1 | 367 | 107.63% | 79.06% | 277 | 58 | 60 |
| T02 | 62 | 1 | 374 | 80.75% | 58.21% | 176 | 45 | 81 |
| T01 | 40 | 1 | 269 | 43.49% | 21.57% | 68 | 18 | 31 |
| Food | 24 | 2 | 480 | 23.96% | 4.15% | 82 | 12 | 21 |
| Hobby | 23 | 2 | 424 | 18.87% | 3.72% | 63 | 5 | 12 |
| Work_Education | 24 | 2 | 460 | 17.39% | 4.21% | 71 | 6 | 3 |
| Family | 30 | 2 | 589 | 16.64% | 3.65% | 80 | 9 | 9 |
| Daily | 27 | 2 | 570 | 14.91% | 3.06% | 69 | 5 | 11 |

## Caveats

- Groups with few utterances or a single speaker confound the grouping factor with speaker identity.
- Recording quality and environment labels are inconsistent across sources and were mapped to coarse categories.
