# Evaluation report: data-50

> Evaluasi ini menggunakan referensi uji terkoreksi. Protokol, skor pembanding, dan konteks penghitungan ulang tersedia pada [ringkasan evaluasi akhir](../../../ringkasan_evaluasi.md).

- Split: `test` (311 utterances, 3 speakers, 29.9 min)
- Predictions: `experiments/fine_tuning/results/mms-1b-refinement/experiments/data_quantity/data-50/test.json`
- Checkpoint: `50% data latih`
- Decoding: greedy CTC (argmax per frame, collapse repeats, drop blank)
- Normalization: `default` applied to reference and hypothesis

## Overall

| Metric | Rate | Errors | Ref. units | S | D | I |
|---|---|---|---|---|---|---|
| WER | 31.35% | 1133 | 3614 | 875 | 116 | 142 |
| CER | 8.35% | 1885 | 22579 | 507 | 707 | 671 |

Corpus rates are total errors divided by total reference units (not the mean of per-utterance rates).

Per-utterance WER: mean 41.95%, median 33.33%; 11 perfect, 26 at >=100%; 0 empty hypotheses.

## Examples

| Record | Speaker | Reference | Prediction | WER | CER |
|---|---|---|---|---|---|
| `K04:S08:S08_T01_036.wav` | K04:S08 | santai tapi lamun ngobrol jeung jalma anu kakara | santai tapi lamun ngobrol jeung jalma anu kakara | 0.00% | 0.00% |
| `K08:S06:S06_T01_006.wav` | K08:S06 | mun libur mah abdi resep olahraga supados badan tetep seger saatos saminggu seueur diuk sareng mikirkeun tugas | mun libur mah abdi resep olahraga supados badan retep seger saatos saminggu seueur diuk sareng mikirkeun tugas | 5.88% | 0.91% |
| `K08:S06:S06_T04_008.wav` | K08:S06 | nu paling matak bungah téh mun hasil desain dipuji ku dosen sanaos pujianana sederhana abdi ngarasa usaha sareng waktos nu dikaluarkeun téh aya hasilna | nu paling matak bungah téh mun hasil disan di puji ku dosen sanaos pujianana sederhana abi ngarasa usaha sareng waktos nu dikaluarkan téh aya hasilna | 20.83% | 3.97% |
| `K08:S05:S05_T04_009.wav` | K08:S05 | targétna mah hayang jadi bos maksudna hayang boga tanggung jawab leuwih gedé bisa mingpin tim atawa malah ngawangun usaha sorangan | targetna mah hayang jadi bos maksutna hayang boga tang jaap leuwih gedé bisang mimpin tim atawa malah ngawang usaha sorangan | 35.00% | 10.77% |
| `K04:S08:S08_T02_010.wav` | K04:S08 | mandi tuluy nyiapkeun barang barang anu rék dibawa ka kampus | sihmandi tulu nyapkeun bareng barang anu rek dibawa ka kam | 60.00% | 16.67% |
| `K04:S08:S08_T03_025.wav` | K04:S08 | damel janten padagang | i damnal janteung pada ukak | 166.67% | 52.38% |

Word alignments (S = substitution, D = deletion, I = insertion):

`K04:S08:S08_T01_036.wav`

```text
REF: santai tapi lamun ngobrol jeung jalma anu kakara
HYP: santai tapi lamun ngobrol jeung jalma anu kakara
```

`K08:S06:S06_T01_006.wav`

```text
REF: mun libur mah abdi resep olahraga supados badan tetep seger saatos saminggu seueur diuk sareng mikirkeun tugas
HYP: mun libur mah abdi resep olahraga supados badan retep seger saatos saminggu seueur diuk sareng mikirkeun tugas
                                                     S
```

`K08:S06:S06_T04_008.wav`

```text
REF: nu paling matak bungah téh mun hasil desain *  dipuji ku dosen sanaos pujianana sederhana abdi ngarasa usaha sareng waktos nu dikaluarkeun téh aya hasilna
HYP: nu paling matak bungah téh mun hasil disan  di puji   ku dosen sanaos pujianana sederhana abi  ngarasa usaha sareng waktos nu dikaluarkan  téh aya hasilna
                                          S      I  S                                          S                                   S
```

`K08:S05:S05_T04_009.wav`

```text
REF: targétna mah hayang jadi bos maksudna hayang boga tanggung jawab leuwih gedé bisa   mingpin tim atawa malah ngawangun usaha sorangan
HYP: targetna mah hayang jadi bos maksutna hayang boga tang     jaap  leuwih gedé bisang mimpin  tim atawa malah ngawang   usaha sorangan
     S                            S                    S        S                 S      S                       S
```

`K04:S08:S08_T02_010.wav`

```text
REF: mandi    tuluy nyiapkeun barang barang anu rék dibawa ka kampus
HYP: sihmandi tulu  nyapkeun  bareng barang anu rek dibawa ka kam   
     S        S     S         S                 S             S
```

`K04:S08:S08_T03_025.wav`

```text
REF: * damel  janten   padagang *   
HYP: i damnal janteung pada     ukak
     I S      S        S        I
```

## Error types

| Error span type | Count |
|---|---|
| near_miss | 470 |
| other | 332 |
| segmentation | 83 |

`segmentation`: only word boundaries differ; `near_miss`: substitution within about one character per three; `other`: different word, deletion, or insertion.

## Most frequent word substitutions

| Reference | Prediction | Count |
|---|---|---|
| manéh | anjeun | 12 |
| abdi | abi | 6 |
| jadwal | jadual | 5 |
| capé | cape | 4 |
| jeung | jeun | 4 |
| nyobaan | nyobahan | 4 |
| taun | tahun | 3 |
| tuluy | tulu | 3 |
| penting | ting | 3 |
| béda | beda | 3 |
| téh | teh | 3 |
| cimol | cimal | 3 |
| cimol | mal | 3 |
| jajanan | diajanan | 3 |
| kuliah | kulia | 2 |

## Most often misrecognized reference words

(words occurring at least 3 times)

| Word | Occurrences | Errors (S+D) | Error rate | Train count |
|---|---|---|---|---|
| abdi | 137 | 23 | 16.79% | 245 |
| nu | 93 | 14 | 15.05% | 79 |
| manéh | 18 | 12 | 66.67% | 0 |
| ti | 30 | 11 | 36.67% | 52 |
| ka | 34 | 11 | 32.35% | 88 |
| jeung | 86 | 11 | 12.79% | 98 |
| kuliah | 34 | 10 | 29.41% | 43 |
| di | 36 | 10 | 27.78% | 127 |
| cimol | 11 | 9 | 81.82% | 0 |
| nyobaan | 17 | 8 | 47.06% | 12 |
| tanggung | 7 | 7 | 100.00% | 1 |
| jadwal | 9 | 7 | 77.78% | 2 |
| ku | 18 | 7 | 38.89% | 35 |
| kulawarga | 20 | 7 | 35.00% | 18 |
| keur | 27 | 7 | 25.93% | 40 |

## Deleted and inserted words

| Deleted word | Count |
|---|---|
| nu | 9 |
| ka | 8 |
| ku | 7 |
| ti | 5 |
| abdi | 4 |
| di | 4 |
| mun | 4 |
| jeung | 3 |
| rumah | 2 |
| hal | 2 |

| Inserted word | Count |
|---|---|
| di | 12 |
| na | 11 |
| a | 11 |
| ka | 9 |
| n | 4 |
| ci | 4 |
| nga | 3 |
| sa | 3 |
| ang | 2 |
| e | 2 |

## Effect of word frequency in the training set

| Train frequency | Ref. tokens | Distinct words | Token error rate (S+D) |
|---|---|---|---|
| unseen in train (0) | 487 | 308 | 54.62% |
| rare (1-2) | 420 | 207 | 40.00% |
| uncommon (3-9) | 691 | 196 | 28.80% |
| common (>=10) | 2016 | 133 | 17.76% |

## Character confusions

| Reference char | Predicted char | Count |
|---|---|---|
| é | e | 78 |
| e | a | 34 |
| a | e | 23 |
| é | u | 16 |
| o | a | 13 |
| h | n | 13 |
| é | a | 10 |
| u | a | 9 |
| g | k | 7 |
| e | i | 7 |
| e | é | 7 |
| u | e | 6 |
| d | t | 6 |
| b | p | 6 |
| <space> | t | 5 |

## By speaker

| Group | Utts | Speakers | Ref. words | WER | CER | S | D | I |
|---|---|---|---|---|---|---|---|---|
| K04:S08 | 183 | 1 | 1091 | 51.24% | 16.67% | 418 | 41 | 100 |
| K08:S05 | 66 | 1 | 1360 | 24.78% | 4.86% | 268 | 51 | 18 |
| K08:S06 | 62 | 1 | 1163 | 20.38% | 4.48% | 189 | 24 | 24 |

## By source corpus

| Group | Utts | Speakers | Ref. words | WER | CER | S | D | I |
|---|---|---|---|---|---|---|---|---|
| K04 | 183 | 1 | 1091 | 51.24% | 16.67% | 418 | 41 | 100 |
| K08 | 128 | 2 | 2523 | 22.75% | 4.68% | 457 | 75 | 42 |

## By gender

| Group | Utts | Speakers | Ref. words | WER | CER | S | D | I |
|---|---|---|---|---|---|---|---|---|
| m | 249 | 2 | 2451 | 36.56% | 10.26% | 686 | 92 | 118 |
| f | 62 | 1 | 1163 | 20.38% | 4.48% | 189 | 24 | 24 |

## By utterance duration

| Group | Utts | Speakers | Ref. words | WER | CER | S | D | I |
|---|---|---|---|---|---|---|---|---|
| <3 s | 78 | 1 | 338 | 58.28% | 18.27% | 148 | 10 | 39 |
| 3-6 s | 123 | 3 | 952 | 42.33% | 13.84% | 304 | 38 | 61 |
| 6-10 s | 50 | 3 | 900 | 22.11% | 4.80% | 158 | 25 | 16 |
| >=10 s | 60 | 2 | 1424 | 23.46% | 4.51% | 265 | 43 | 26 |

## By native status

| Group | Utts | Speakers | Ref. words | WER | CER | S | D | I |
|---|---|---|---|---|---|---|---|---|
| unknown | 183 | 1 | 1091 | 51.24% | 16.67% | 418 | 41 | 100 |
| native | 128 | 2 | 2523 | 22.75% | 4.68% | 457 | 75 | 42 |

## By annotated events

| Group | Utts | Speakers | Ref. words | WER | CER | S | D | I |
|---|---|---|---|---|---|---|---|---|
| none | 183 | 1 | 1091 | 51.24% | 16.67% | 418 | 41 | 100 |
| unknown | 128 | 2 | 2523 | 22.75% | 4.68% | 457 | 75 | 42 |

## By topic

| Group | Utts | Speakers | Ref. words | WER | CER | S | D | I |
|---|---|---|---|---|---|---|---|---|
| T04 | 21 | 1 | 101 | 61.39% | 20.31% | 42 | 3 | 17 |
| T03 | 60 | 1 | 343 | 59.18% | 18.21% | 146 | 18 | 39 |
| T02 | 62 | 1 | 378 | 47.88% | 16.14% | 143 | 11 | 27 |
| T01 | 40 | 1 | 269 | 42.01% | 13.97% | 87 | 9 | 17 |
| Food | 24 | 2 | 480 | 27.92% | 5.21% | 106 | 12 | 16 |
| Hobby | 23 | 2 | 424 | 25.47% | 4.80% | 82 | 12 | 14 |
| Work_Education | 24 | 2 | 460 | 22.39% | 5.18% | 87 | 15 | 1 |
| Daily | 27 | 2 | 570 | 19.82% | 3.95% | 92 | 14 | 7 |
| Family | 30 | 2 | 589 | 19.69% | 4.46% | 90 | 22 | 4 |

## Caveats

- Groups with few utterances or a single speaker confound the grouping factor with speaker identity.
- Recording quality and environment labels are inconsistent across sources and were mapped to coarse categories.
