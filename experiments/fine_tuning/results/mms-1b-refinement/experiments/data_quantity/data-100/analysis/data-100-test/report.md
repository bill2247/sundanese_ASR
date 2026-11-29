# Evaluation report: data-100

> Arsip Speech ASR 5.0 menggunakan referensi uji sebelum koreksi. Lihat [evaluasi pada referensi terkoreksi](../../../../../../../../error_analysis/results/mms-1b-refinement/analisis/e4/data-100-test/report.md) untuk skor akhir pada kondisi yang sama.

- Split: `test` (311 utterances, 3 speakers, 29.9 min)
- Predictions: `/kaggle/working/asr-output/mms-1b-refinement/experiments/data_quantity/data-100/test.json`
- Checkpoint: `facebook/mms-1b · 100% data latih`
- Decoding: greedy CTC (argmax per frame, collapse repeats, drop blank)
- Normalization: `default` applied to reference and hypothesis

## Overall

| Metric | Rate | Errors | Ref. units | S | D | I |
|---|---|---|---|---|---|---|
| WER | 41.95% | 1529 | 3645 | 1124 | 167 | 238 |
| CER | 21.63% | 4937 | 22820 | 2553 | 1315 | 1069 |

Corpus rates are total errors divided by total reference units (not the mean of per-utterance rates).

Per-utterance WER: mean 63.21%, median 50.00%; 5 perfect, 109 at >=100%; 0 empty hypotheses.

## Examples

| Record | Speaker | Reference | Prediction | WER | CER |
|---|---|---|---|---|---|
| `K08:S05:S05_T04_008.wav` | K08:S05 | lamun lima atawa sapuluh taun deui manéh hayang jadi naon | lamun lima atawa sapuluh taun deui manéh hayang jadi naon | 0.00% | 0.00% |
| `K08:S05:S05_T04_003.wav` | K08:S05 | nu ngajadikeun betah téh sabab sok aya hal anyar nu bisa dipelajari mimiti mah loba nu teu kaharti tapi pas programna hasil jalan aya rasa puas sorangan | nu ngajadikeun betah téh sabab sok aya hal anyar nu bisa dipelajari mimiti mah loba nu teu kaharti tapi pas programna hasil jalan aya rasa puah sorangan | 3.70% | 0.66% |
| `K08:S05:S05_T05_013.wav` | K08:S05 | sanajan ayeuna geus leuwih sibuk kaulinan tetep jadi cara abdi reureuh asal waktuna teu ngaganggu tanggung jawab | sanajan ayauna geus leuwih sibuk kaulinan tetep jadi cara abdi rereuh asal waktuna teu ngaganggo tang jawab | 23.53% | 6.25% |
| `K04:S08:S08_T01_024.wav` | K04:S08 | sabab bisa papanggih deui jeung kulawarga | a imah sabab bisa papanggih deui jeung kalu | 50.00% | 34.15% |
| `K04:S08:S08_T03_060.wav` | K04:S08 | hal anu pangpentingna mah urang bisa silih rojong jeung silih hormat | rasa bekce kareng kadeng cukup ku dahar babarungan ngogrol | 100.00% | 77.94% |
| `K04:S08:S08_T03_025.wav` | K04:S08 | tina pagawéanana | i damel janten padaeukak | 200.00% | 112.50% |

Word alignments (S = substitution, D = deletion, I = insertion):

`K08:S05:S05_T04_008.wav`

```text
REF: lamun lima atawa sapuluh taun deui manéh hayang jadi naon
HYP: lamun lima atawa sapuluh taun deui manéh hayang jadi naon
```

`K08:S05:S05_T04_003.wav`

```text
REF: nu ngajadikeun betah téh sabab sok aya hal anyar nu bisa dipelajari mimiti mah loba nu teu kaharti tapi pas programna hasil jalan aya rasa puas sorangan
HYP: nu ngajadikeun betah téh sabab sok aya hal anyar nu bisa dipelajari mimiti mah loba nu teu kaharti tapi pas programna hasil jalan aya rasa puah sorangan
                                                                                                                                                S
```

`K08:S05:S05_T05_013.wav`

```text
REF: sanajan ayeuna geus leuwih sibuk kaulinan tetep jadi cara abdi reureuh asal waktuna teu ngaganggu tanggung jawab
HYP: sanajan ayauna geus leuwih sibuk kaulinan tetep jadi cara abdi rereuh  asal waktuna teu ngaganggo tang     jawab
             S                                                      S                        S         S
```

`K04:S08:S08_T01_024.wav`

```text
REF: * *    sabab bisa papanggih deui jeung kulawarga
HYP: a imah sabab bisa papanggih deui jeung kalu     
     I I                                    S
```

`K04:S08:S08_T03_060.wav`

```text
REF: hal  anu   pangpentingna mah urang  bisa  silih rojong jeung      silih hormat 
HYP: rasa bekce kareng        *   kadeng cukup ku    dahar  babarungan *     ngogrol
     S    S     S             D   S      S     S     S      S          D     S
```

`K04:S08:S08_T03_025.wav`

```text
REF: tina *     *      pagawéanana
HYP: i    damel janten padaeukak  
     S    I     I      S
```

## Error types

| Error span type | Count |
|---|---|
| other | 358 |
| near_miss | 356 |
| segmentation | 70 |

`segmentation`: only word boundaries differ; `near_miss`: substitution within about one character per three; `other`: different word, deletion, or insertion.

## Most frequent word substitutions

| Reference | Prediction | Count |
|---|---|---|
| abdi | abi | 37 |
| manéh | anjeun | 12 |
| atuh | atu | 4 |
| tanggung | tang | 4 |
| bageur | bager | 4 |
| kunaon | naon | 4 |
| desain | disaén | 4 |
| ogé | oge | 3 |
| poé | poe | 3 |
| éta | eta | 3 |
| dibereskeun | dibéréskeun | 3 |
| nu | anu | 3 |
| nyobaan | nyoban | 3 |
| cimol | cimel | 3 |
| turnamén | namén | 3 |

## Most often misrecognized reference words

(words occurring at least 3 times)

| Word | Occurrences | Errors (S+D) | Error rate | Train count |
|---|---|---|---|---|
| abdi | 139 | 74 | 53.24% | 487 |
| jeung | 90 | 26 | 28.89% | 197 |
| kadang | 39 | 18 | 46.15% | 50 |
| anu | 44 | 17 | 38.64% | 236 |
| nu | 93 | 16 | 17.20% | 174 |
| keur | 28 | 15 | 53.57% | 84 |
| lamun | 33 | 14 | 42.42% | 32 |
| manéh | 18 | 13 | 72.22% | 0 |
| ogé | 28 | 13 | 46.43% | 117 |
| kuliah | 33 | 13 | 39.39% | 85 |
| ka | 34 | 13 | 38.24% | 192 |
| di | 36 | 12 | 33.33% | 271 |
| henteu | 17 | 10 | 58.82% | 17 |
| ti | 30 | 10 | 33.33% | 111 |
| aya | 65 | 10 | 15.38% | 238 |

## Deleted and inserted words

| Deleted word | Count |
|---|---|
| abdi | 8 |
| nu | 8 |
| keur | 7 |
| ka | 7 |
| ku | 4 |
| di | 3 |
| téh | 3 |
| isuk | 3 |
| kuliah | 3 |
| lamun | 3 |

| Inserted word | Count |
|---|---|
| na | 20 |
| di | 15 |
| abdi | 9 |
| ku | 6 |
| jeung | 5 |
| ka | 5 |
| pang | 5 |
| imah | 4 |
| a | 4 |
| keun | 4 |

## Effect of word frequency in the training set

| Train frequency | Ref. tokens | Distinct words | Token error rate (S+D) |
|---|---|---|---|
| unseen in train (0) | 352 | 237 | 56.53% |
| rare (1-2) | 281 | 158 | 45.20% |
| uncommon (3-9) | 578 | 229 | 40.31% |
| common (>=10) | 2434 | 217 | 30.07% |

## Character confusions

| Reference char | Predicted char | Count |
|---|---|---|
| u | a | 59 |
| a | e | 55 |
| a | u | 48 |
| e | a | 45 |
| a | <space> | 45 |
| é | e | 41 |
| <space> | a | 37 |
| i | a | 35 |
| n | a | 33 |
| a | i | 29 |
| a | n | 26 |
| a | g | 24 |
| g | a | 23 |
| k | a | 18 |
| n | <space> | 17 |

## By speaker

| Group | Utts | Speakers | Ref. words | WER | CER | S | D | I |
|---|---|---|---|---|---|---|---|---|
| K04:S08 | 183 | 1 | 1122 | 86.01% | 58.90% | 666 | 124 | 175 |
| K08:S05 | 66 | 1 | 1360 | 23.09% | 4.63% | 253 | 28 | 33 |
| K08:S06 | 62 | 1 | 1163 | 21.50% | 4.61% | 205 | 15 | 30 |

## By source corpus

| Group | Utts | Speakers | Ref. words | WER | CER | S | D | I |
|---|---|---|---|---|---|---|---|---|
| K04 | 183 | 1 | 1122 | 86.01% | 58.90% | 666 | 124 | 175 |
| K08 | 128 | 2 | 2523 | 22.35% | 4.62% | 458 | 43 | 63 |

## By gender

| Group | Utts | Speakers | Ref. words | WER | CER | S | D | I |
|---|---|---|---|---|---|---|---|---|
| m | 249 | 2 | 2482 | 51.53% | 29.91% | 919 | 152 | 208 |
| f | 62 | 1 | 1163 | 21.50% | 4.61% | 205 | 15 | 30 |

## By utterance duration

| Group | Utts | Speakers | Ref. words | WER | CER | S | D | I |
|---|---|---|---|---|---|---|---|---|
| <3 s | 78 | 1 | 344 | 95.93% | 67.00% | 227 | 39 | 64 |
| 3-6 s | 123 | 3 | 977 | 69.50% | 45.97% | 472 | 91 | 116 |
| 6-10 s | 50 | 3 | 900 | 22.33% | 4.82% | 166 | 12 | 23 |
| >=10 s | 60 | 2 | 1424 | 22.40% | 4.37% | 259 | 25 | 35 |

## By native status

| Group | Utts | Speakers | Ref. words | WER | CER | S | D | I |
|---|---|---|---|---|---|---|---|---|
| unknown | 183 | 1 | 1122 | 86.01% | 58.90% | 666 | 124 | 175 |
| native | 128 | 2 | 2523 | 22.35% | 4.62% | 458 | 43 | 63 |

## By annotated events

| Group | Utts | Speakers | Ref. words | WER | CER | S | D | I |
|---|---|---|---|---|---|---|---|---|
| none | 183 | 1 | 1122 | 86.01% | 58.90% | 666 | 124 | 175 |
| unknown | 128 | 2 | 2523 | 22.35% | 4.62% | 458 | 43 | 63 |

## By topic

| Group | Utts | Speakers | Ref. words | WER | CER | S | D | I |
|---|---|---|---|---|---|---|---|---|
| T04 | 21 | 1 | 112 | 109.82% | 75.78% | 96 | 13 | 14 |
| T03 | 60 | 1 | 367 | 107.90% | 79.83% | 287 | 50 | 59 |
| T02 | 62 | 1 | 374 | 84.76% | 58.66% | 203 | 42 | 72 |
| T01 | 40 | 1 | 269 | 47.96% | 22.59% | 80 | 19 | 30 |
| Food | 24 | 2 | 480 | 27.08% | 4.78% | 97 | 10 | 23 |
| Work_Education | 24 | 2 | 460 | 22.39% | 5.18% | 90 | 6 | 7 |
| Daily | 27 | 2 | 570 | 21.93% | 4.38% | 99 | 10 | 16 |
| Family | 30 | 2 | 589 | 20.37% | 4.60% | 100 | 13 | 7 |
| Hobby | 23 | 2 | 424 | 20.28% | 4.18% | 72 | 4 | 10 |

## Caveats

- Groups with few utterances or a single speaker confound the grouping factor with speaker identity.
- Recording quality and environment labels are inconsistent across sources and were mapped to coarse categories.
