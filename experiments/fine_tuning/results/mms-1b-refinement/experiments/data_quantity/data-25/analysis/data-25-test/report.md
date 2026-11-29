# Evaluation report: data-25

> Arsip Speech ASR 5.0 menggunakan referensi uji sebelum koreksi. Lihat [evaluasi pada referensi terkoreksi](../../../../../../../../error_analysis/results/mms-1b-refinement/analisis/e4/data-25-test/report.md) untuk skor akhir pada kondisi yang sama.

- Split: `test` (311 utterances, 3 speakers, 29.9 min)
- Predictions: `/kaggle/working/asr-output/mms-1b-refinement/experiments/data_quantity/data-25/test.json`
- Checkpoint: `facebook/mms-1b · 25% data latih`
- Decoding: greedy CTC (argmax per frame, collapse repeats, drop blank)
- Normalization: `default` applied to reference and hypothesis

## Overall

| Metric | Rate | Errors | Ref. units | S | D | I |
|---|---|---|---|---|---|---|
| WER | 46.64% | 1700 | 3645 | 1241 | 196 | 263 |
| CER | 22.32% | 5093 | 22820 | 2564 | 1300 | 1229 |

Corpus rates are total errors divided by total reference units (not the mean of per-utterance rates).

Per-utterance WER: mean 66.62%, median 53.57%; 3 perfect, 111 at >=100%; 0 empty hypotheses.

## Examples

| Record | Speaker | Reference | Prediction | WER | CER |
|---|---|---|---|---|---|
| `K04:S08:S08_T01_004.wav` | K04:S08 | jurusan téknik informatika | jurusan téknik informatika | 0.00% | 0.00% |
| `K08:S05:S05_T05_003.wav` | K08:S05 | nu matak resep lain ukur hiburanana tapi aya tantangan jeung strategi kadang kudu mikir gancang jeung kompak jeung batur mah mun keur maén bareng | nu matak resep lain ukur hiburanana tapi aya tantangan jeung stratégi kadang kudu mikir gancang jeung kompak jeung batur mah mun keur maén bareng | 4.17% | 0.69% |
| `K04:S08:S08_T02_019.wav` | K04:S08 | lamun keur kuliah abdi ngadéngékeun katerangan dosén | kosong lamun keur kuliah abdi ngadéngékeun katerangan | 28.57% | 25.00% |
| `K04:S08:S08_T02_012.wav` | K04:S08 | kadang kadang abdi tuang endog kulub atawa kadaharan anu gampang disiapkeun | aya waktu kadang kadang abdi tuang endok kulup atawa kadaharan anu gampang di ssia | 54.55% | 25.33% |
| `K04:S08:S08_T03_016.wav` | K04:S08 | abdi ngarasa yén kulawarga téh | bon abdi ngala | 100.00% | 76.67% |
| `K04:S08:S08_T03_025.wav` | K04:S08 | tina pagawéanana | i damnal janten pada eukang | 250.00% | 118.75% |

Word alignments (S = substitution, D = deletion, I = insertion):

`K04:S08:S08_T01_004.wav`

```text
REF: jurusan téknik informatika
HYP: jurusan téknik informatika
```

`K08:S05:S05_T05_003.wav`

```text
REF: nu matak resep lain ukur hiburanana tapi aya tantangan jeung strategi kadang kudu mikir gancang jeung kompak jeung batur mah mun keur maén bareng
HYP: nu matak resep lain ukur hiburanana tapi aya tantangan jeung stratégi kadang kudu mikir gancang jeung kompak jeung batur mah mun keur maén bareng
                                                                  S
```

`K04:S08:S08_T02_019.wav`

```text
REF: *      lamun keur kuliah abdi ngadéngékeun katerangan dosén
HYP: kosong lamun keur kuliah abdi ngadéngékeun katerangan *    
     I                                                     D
```

`K04:S08:S08_T02_012.wav`

```text
REF: *   *     kadang kadang abdi tuang endog kulub atawa kadaharan anu gampang *  disiapkeun
HYP: aya waktu kadang kadang abdi tuang endok kulup atawa kadaharan anu gampang di ssia      
     I   I                              S     S                                 I  S
```

`K04:S08:S08_T03_016.wav`

```text
REF: abdi ngarasa yén kulawarga téh
HYP: bon  abdi    *   ngala     *  
     S    S       D   S         D
```

`K04:S08:S08_T03_025.wav`

```text
REF: * tina   *      pagawéanana *     
HYP: i damnal janten pada        eukang
     I S      I      S           I
```

## Error types

| Error span type | Count |
|---|---|
| near_miss | 397 |
| other | 382 |
| segmentation | 103 |

`segmentation`: only word boundaries differ; `near_miss`: substitution within about one character per three; `other`: different word, deletion, or insertion.

## Most frequent word substitutions

| Reference | Prediction | Count |
|---|---|---|
| manéh | anjeun | 12 |
| jeung | jeng | 7 |
| kuliah | kulia | 5 |
| jawab | jawap | 5 |
| ngobrol | ngobro | 4 |
| tugas | tuga | 4 |
| ahir | sahir | 4 |
| tuluy | tului | 4 |
| gaduh | gadu | 4 |
| abdi | abbdi | 3 |
| barang | bareng | 3 |
| kelas | keulas | 3 |
| dibereskeun | béréskeun | 3 |
| nyobaan | nyoban | 3 |
| panghéséna | héséna | 3 |

## Most often misrecognized reference words

(words occurring at least 3 times)

| Word | Occurrences | Errors (S+D) | Error rate | Train count |
|---|---|---|---|---|
| abdi | 139 | 44 | 31.65% | 119 |
| jeung | 90 | 35 | 38.89% | 42 |
| ka | 34 | 27 | 79.41% | 44 |
| kuliah | 33 | 18 | 54.55% | 20 |
| kadang | 39 | 17 | 43.59% | 16 |
| anu | 44 | 17 | 38.64% | 48 |
| keur | 28 | 16 | 57.14% | 16 |
| lamun | 33 | 16 | 48.48% | 9 |
| nu | 93 | 16 | 17.20% | 41 |
| ti | 30 | 15 | 50.00% | 23 |
| ngobrol | 16 | 14 | 87.50% | 8 |
| di | 36 | 14 | 38.89% | 66 |
| aya | 65 | 13 | 20.00% | 59 |
| henteu | 17 | 12 | 70.59% | 2 |
| manéh | 18 | 12 | 66.67% | 0 |

## Deleted and inserted words

| Deleted word | Count |
|---|---|
| ka | 20 |
| abdi | 8 |
| nu | 7 |
| ti | 5 |
| keur | 5 |
| kadang | 5 |
| di | 5 |
| isuk | 4 |
| kuliah | 4 |
| lamun | 4 |

| Inserted word | Count |
|---|---|
| di | 29 |
| ka | 6 |
| ku | 6 |
| pang | 5 |
| na | 4 |
| abdi | 4 |
| kuliah | 4 |
| keur | 4 |
| jeung | 4 |
| nga | 3 |

## Effect of word frequency in the training set

| Train frequency | Ref. tokens | Distinct words | Token error rate (S+D) |
|---|---|---|---|
| unseen in train (0) | 656 | 389 | 56.86% |
| rare (1-2) | 638 | 233 | 46.08% |
| uncommon (3-9) | 818 | 155 | 39.24% |
| common (>=10) | 1533 | 64 | 29.29% |

## Character confusions

| Reference char | Predicted char | Count |
|---|---|---|
| u | a | 63 |
| a | u | 52 |
| e | a | 48 |
| a | <space> | 48 |
| a | e | 45 |
| <space> | a | 37 |
| n | a | 30 |
| a | i | 29 |
| i | a | 28 |
| e | é | 27 |
| a | n | 25 |
| e | <space> | 22 |
| a | k | 20 |
| u | <space> | 19 |
| h | n | 19 |

## By speaker

| Group | Utts | Speakers | Ref. words | WER | CER | S | D | I |
|---|---|---|---|---|---|---|---|---|
| K04:S08 | 183 | 1 | 1122 | 87.52% | 59.12% | 672 | 116 | 194 |
| K08:S05 | 66 | 1 | 1360 | 30.81% | 5.92% | 336 | 51 | 32 |
| K08:S06 | 62 | 1 | 1163 | 25.71% | 5.07% | 233 | 29 | 37 |

## By source corpus

| Group | Utts | Speakers | Ref. words | WER | CER | S | D | I |
|---|---|---|---|---|---|---|---|---|
| K04 | 183 | 1 | 1122 | 87.52% | 59.12% | 672 | 116 | 194 |
| K08 | 128 | 2 | 2523 | 28.46% | 5.51% | 569 | 80 | 69 |

## By gender

| Group | Utts | Speakers | Ref. words | WER | CER | S | D | I |
|---|---|---|---|---|---|---|---|---|
| m | 249 | 2 | 2482 | 56.45% | 30.70% | 1008 | 167 | 226 |
| f | 62 | 1 | 1163 | 25.71% | 5.07% | 233 | 29 | 37 |

## By utterance duration

| Group | Utts | Speakers | Ref. words | WER | CER | S | D | I |
|---|---|---|---|---|---|---|---|---|
| <3 s | 78 | 1 | 344 | 99.42% | 67.99% | 227 | 40 | 75 |
| 3-6 s | 123 | 3 | 977 | 70.62% | 45.90% | 483 | 86 | 121 |
| 6-10 s | 50 | 3 | 900 | 26.78% | 5.35% | 189 | 32 | 20 |
| >=10 s | 60 | 2 | 1424 | 29.99% | 5.60% | 342 | 38 | 47 |

## By native status

| Group | Utts | Speakers | Ref. words | WER | CER | S | D | I |
|---|---|---|---|---|---|---|---|---|
| unknown | 183 | 1 | 1122 | 87.52% | 59.12% | 672 | 116 | 194 |
| native | 128 | 2 | 2523 | 28.46% | 5.51% | 569 | 80 | 69 |

## By annotated events

| Group | Utts | Speakers | Ref. words | WER | CER | S | D | I |
|---|---|---|---|---|---|---|---|---|
| none | 183 | 1 | 1122 | 87.52% | 59.12% | 672 | 116 | 194 |
| unknown | 128 | 2 | 2523 | 28.46% | 5.51% | 569 | 80 | 69 |

## By topic

| Group | Utts | Speakers | Ref. words | WER | CER | S | D | I |
|---|---|---|---|---|---|---|---|---|
| T04 | 21 | 1 | 112 | 115.18% | 77.14% | 100 | 9 | 20 |
| T03 | 60 | 1 | 367 | 109.81% | 80.64% | 292 | 46 | 65 |
| T02 | 62 | 1 | 374 | 83.42% | 58.41% | 194 | 44 | 74 |
| T01 | 40 | 1 | 269 | 51.30% | 22.17% | 86 | 17 | 35 |
| Food | 24 | 2 | 480 | 32.50% | 5.44% | 116 | 19 | 21 |
| Work_Education | 24 | 2 | 460 | 29.35% | 6.42% | 110 | 13 | 12 |
| Daily | 27 | 2 | 570 | 27.89% | 5.15% | 128 | 18 | 13 |
| Family | 30 | 2 | 589 | 26.49% | 5.39% | 128 | 17 | 11 |
| Hobby | 23 | 2 | 424 | 26.42% | 5.27% | 87 | 13 | 12 |

## Caveats

- Groups with few utterances or a single speaker confound the grouping factor with speaker identity.
- Recording quality and environment labels are inconsistent across sources and were mapped to coarse categories.
