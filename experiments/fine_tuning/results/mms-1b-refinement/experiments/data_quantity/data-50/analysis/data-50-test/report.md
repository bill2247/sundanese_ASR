# Evaluation report: data-50

> Arsip Speech ASR 5.0 menggunakan referensi uji sebelum koreksi. Lihat [evaluasi pada referensi terkoreksi](../../../../../../../../error_analysis/results/mms-1b-refinement/analisis/e4/data-50-test/report.md) untuk skor akhir pada kondisi yang sama.

- Split: `test` (311 utterances, 3 speakers, 29.9 min)
- Predictions: `/kaggle/working/asr-output/mms-1b-refinement/experiments/data_quantity/data-50/test.json`
- Checkpoint: `facebook/mms-1b · 50% data latih`
- Decoding: greedy CTC (argmax per frame, collapse repeats, drop blank)
- Normalization: `default` applied to reference and hypothesis

## Overall

| Metric | Rate | Errors | Ref. units | S | D | I |
|---|---|---|---|---|---|---|
| WER | 41.89% | 1527 | 3645 | 1118 | 207 | 202 |
| CER | 21.67% | 4946 | 22820 | 2545 | 1339 | 1062 |

Corpus rates are total errors divided by total reference units (not the mean of per-utterance rates).

Per-utterance WER: mean 62.69%, median 50.00%; 4 perfect, 110 at >=100%; 0 empty hypotheses.

## Examples

| Record | Speaker | Reference | Prediction | WER | CER |
|---|---|---|---|---|---|
| `K08:S05:S05_T04_006.wav` | K08:S05 | nu pangpikaresepeun mah bisa terus diajar jeung nyobaan ngaréngsékeun masalah unggal manggihan cara nu leuwih hadé rasana aya kamajuan | nu pangpikaresepeun mah bisa terus diajar jeung nyobaan ngaréngsékeun masalah unggal manggihan cara nu leuwih hadé rasana aya kamajuan | 0.00% | 0.00% |
| `K08:S06:S06_T01_006.wav` | K08:S06 | mun libur mah abdi resep olahraga supados badan tetep seger saatos saminggu seueur diuk sareng mikirkeun tugas | mun libur mah abdi resep olahraga supados badan retep seger saatos saminggu seueur diuk sareng mikirkeun tugas | 5.88% | 0.91% |
| `K08:S05:S05_T02_010.wav` | K08:S05 | nu matak berkesan lain ngan tempatna tapi momen keur dahar bareng jalan bari ngobrol jeung nyieun kenangan anyar mun inget deui sok hayang bisa liburan bareng deui | nu matak berkesan lain ngan tempatna tapi momon ker dahar bareng jalan bari ngobrol jeung nyikenangan anyar muninget deui sok hayang bisa liburan bareng deui | 22.22% | 4.29% |
| `K04:S08:S08_T02_018.wav` | K04:S08 | tapi aya ogé poé anu jadwalna rada kosong | kuliah tapi aya ogé poé anu jedwalnya reda | 50.00% | 41.46% |
| `K04:S08:S08_T02_043.wav` | K04:S08 | olahraga téh penting pikeun ngajaga kaséhatan | nurutkeun abdi ulahraolahraga teh n | 100.00% | 77.78% |
| `K04:S08:S08_T03_025.wav` | K04:S08 | tina pagawéanana | i damnal janteung pada ukak | 250.00% | 125.00% |

Word alignments (S = substitution, D = deletion, I = insertion):

`K08:S05:S05_T04_006.wav`

```text
REF: nu pangpikaresepeun mah bisa terus diajar jeung nyobaan ngaréngsékeun masalah unggal manggihan cara nu leuwih hadé rasana aya kamajuan
HYP: nu pangpikaresepeun mah bisa terus diajar jeung nyobaan ngaréngsékeun masalah unggal manggihan cara nu leuwih hadé rasana aya kamajuan
```

`K08:S06:S06_T01_006.wav`

```text
REF: mun libur mah abdi resep olahraga supados badan tetep seger saatos saminggu seueur diuk sareng mikirkeun tugas
HYP: mun libur mah abdi resep olahraga supados badan retep seger saatos saminggu seueur diuk sareng mikirkeun tugas
                                                     S
```

`K08:S05:S05_T02_010.wav`

```text
REF: nu matak berkesan lain ngan tempatna tapi momen keur dahar bareng jalan bari ngobrol jeung nyieun kenangan    anyar mun inget    deui sok hayang bisa liburan bareng deui
HYP: nu matak berkesan lain ngan tempatna tapi momon ker  dahar bareng jalan bari ngobrol jeung *      nyikenangan anyar *   muninget deui sok hayang bisa liburan bareng deui
                                               S     S                                          D      S                 D   S
```

`K04:S08:S08_T02_018.wav`

```text
REF: *      tapi aya ogé poé anu jadwalna  rada kosong
HYP: kuliah tapi aya ogé poé anu jedwalnya reda *     
     I                           S         S    D
```

`K04:S08:S08_T02_043.wav`

```text
REF: olahraga  téh  penting        pikeun ngajaga kaséhatan
HYP: nurutkeun abdi ulahraolahraga teh    n       *        
     S         S    S              S      S       D
```

`K04:S08:S08_T03_025.wav`

```text
REF: * tina   *        pagawéanana *   
HYP: i damnal janteung pada        ukak
     I S      I        S           I
```

## Error types

| Error span type | Count |
|---|---|
| other | 367 |
| near_miss | 340 |
| segmentation | 67 |

`segmentation`: only word boundaries differ; `near_miss`: substitution within about one character per three; `other`: different word, deletion, or insertion.

## Most frequent word substitutions

| Reference | Prediction | Count |
|---|---|---|
| manéh | anjeun | 12 |
| abdi | abi | 6 |
| jadwal | jadual | 5 |
| nyobaan | nyobahan | 4 |
| tuluy | tulu | 3 |
| capé | cape | 3 |
| cimol | cimal | 3 |
| cimol | mal | 3 |
| jajanan | diajanan | 3 |
| taun | tahun | 2 |
| téknik | teknik | 2 |
| kadang | kadan | 2 |
| kuliah | kuli | 2 |
| ti | di | 2 |
| ngarasa | ngara | 2 |

## Most often misrecognized reference words

(words occurring at least 3 times)

| Word | Occurrences | Errors (S+D) | Error rate | Train count |
|---|---|---|---|---|
| abdi | 139 | 45 | 32.37% | 245 |
| jeung | 90 | 29 | 32.22% | 98 |
| anu | 44 | 19 | 43.18% | 113 |
| kadang | 39 | 17 | 43.59% | 22 |
| kuliah | 33 | 16 | 48.48% | 43 |
| nu | 93 | 15 | 16.13% | 79 |
| ti | 30 | 13 | 43.33% | 52 |
| lamun | 33 | 13 | 39.39% | 15 |
| di | 36 | 13 | 36.11% | 127 |
| manéh | 18 | 12 | 66.67% | 0 |
| keur | 28 | 12 | 42.86% | 40 |
| ka | 34 | 12 | 35.29% | 88 |
| henteu | 17 | 11 | 64.71% | 5 |
| ku | 19 | 10 | 52.63% | 35 |
| aya | 65 | 10 | 15.38% | 108 |

## Deleted and inserted words

| Deleted word | Count |
|---|---|
| abdi | 10 |
| nu | 9 |
| ka | 8 |
| ku | 5 |
| jeung | 5 |
| keur | 4 |
| kadang | 4 |
| di | 4 |
| ti | 4 |
| mun | 4 |

| Inserted word | Count |
|---|---|
| di | 13 |
| ka | 7 |
| abdi | 6 |
| a | 5 |
| na | 4 |
| keun | 4 |
| kuliah | 4 |
| jeung | 4 |
| ci | 4 |
| imah | 3 |

## Effect of word frequency in the training set

| Train frequency | Ref. tokens | Distinct words | Token error rate (S+D) |
|---|---|---|---|
| unseen in train (0) | 489 | 309 | 58.28% |
| rare (1-2) | 422 | 206 | 45.97% |
| uncommon (3-9) | 697 | 194 | 37.45% |
| common (>=10) | 2037 | 132 | 28.72% |

## Character confusions

| Reference char | Predicted char | Count |
|---|---|---|
| u | a | 56 |
| e | a | 55 |
| a | u | 51 |
| é | e | 46 |
| a | <space> | 45 |
| a | e | 43 |
| <space> | a | 39 |
| n | a | 37 |
| i | a | 32 |
| a | i | 25 |
| g | a | 22 |
| a | n | 22 |
| o | a | 21 |
| h | n | 20 |
| a | g | 20 |

## By speaker

| Group | Utts | Speakers | Ref. words | WER | CER | S | D | I |
|---|---|---|---|---|---|---|---|---|
| K04:S08 | 183 | 1 | 1122 | 84.94% | 58.90% | 661 | 132 | 160 |
| K08:S05 | 66 | 1 | 1360 | 24.78% | 4.86% | 268 | 51 | 18 |
| K08:S06 | 62 | 1 | 1163 | 20.38% | 4.48% | 189 | 24 | 24 |

## By source corpus

| Group | Utts | Speakers | Ref. words | WER | CER | S | D | I |
|---|---|---|---|---|---|---|---|---|
| K04 | 183 | 1 | 1122 | 84.94% | 58.90% | 661 | 132 | 160 |
| K08 | 128 | 2 | 2523 | 22.75% | 4.68% | 457 | 75 | 42 |

## By gender

| Group | Utts | Speakers | Ref. words | WER | CER | S | D | I |
|---|---|---|---|---|---|---|---|---|
| m | 249 | 2 | 2482 | 51.97% | 30.03% | 929 | 183 | 178 |
| f | 62 | 1 | 1163 | 20.38% | 4.48% | 189 | 24 | 24 |

## By utterance duration

| Group | Utts | Speakers | Ref. words | WER | CER | S | D | I |
|---|---|---|---|---|---|---|---|---|
| <3 s | 78 | 1 | 344 | 96.22% | 67.38% | 230 | 39 | 62 |
| 3-6 s | 123 | 3 | 977 | 67.86% | 45.81% | 465 | 100 | 98 |
| 6-10 s | 50 | 3 | 900 | 22.11% | 4.80% | 158 | 25 | 16 |
| >=10 s | 60 | 2 | 1424 | 23.46% | 4.51% | 265 | 43 | 26 |

## By native status

| Group | Utts | Speakers | Ref. words | WER | CER | S | D | I |
|---|---|---|---|---|---|---|---|---|
| unknown | 183 | 1 | 1122 | 84.94% | 58.90% | 661 | 132 | 160 |
| native | 128 | 2 | 2523 | 22.75% | 4.68% | 457 | 75 | 42 |

## By annotated events

| Group | Utts | Speakers | Ref. words | WER | CER | S | D | I |
|---|---|---|---|---|---|---|---|---|
| none | 183 | 1 | 1122 | 84.94% | 58.90% | 661 | 132 | 160 |
| unknown | 128 | 2 | 2523 | 22.75% | 4.68% | 457 | 75 | 42 |

## By topic

| Group | Utts | Speakers | Ref. words | WER | CER | S | D | I |
|---|---|---|---|---|---|---|---|---|
| T04 | 21 | 1 | 112 | 114.29% | 76.05% | 95 | 15 | 18 |
| T03 | 60 | 1 | 367 | 107.36% | 80.00% | 279 | 59 | 56 |
| T02 | 62 | 1 | 374 | 81.02% | 58.45% | 205 | 39 | 59 |
| T01 | 40 | 1 | 269 | 47.58% | 22.53% | 82 | 19 | 27 |
| Food | 24 | 2 | 480 | 27.92% | 5.21% | 106 | 12 | 16 |
| Hobby | 23 | 2 | 424 | 25.47% | 4.80% | 82 | 12 | 14 |
| Work_Education | 24 | 2 | 460 | 22.39% | 5.18% | 87 | 15 | 1 |
| Daily | 27 | 2 | 570 | 19.82% | 3.95% | 92 | 14 | 7 |
| Family | 30 | 2 | 589 | 19.69% | 4.46% | 90 | 22 | 4 |

## Caveats

- Groups with few utterances or a single speaker confound the grouping factor with speaker identity.
- Recording quality and environment labels are inconsistent across sources and were mapped to coarse categories.
