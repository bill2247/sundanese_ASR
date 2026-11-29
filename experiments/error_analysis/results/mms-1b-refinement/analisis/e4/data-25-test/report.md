# Evaluation report: data-25

> Evaluasi ini menggunakan referensi uji terkoreksi. Protokol, skor pembanding, dan konteks penghitungan ulang tersedia pada [ringkasan evaluasi akhir](../../../ringkasan_evaluasi.md).

- Split: `test` (311 utterances, 3 speakers, 29.9 min)
- Predictions: `experiments/fine_tuning/results/mms-1b-refinement/experiments/data_quantity/data-25/test.json`
- Checkpoint: `25% data latih`
- Decoding: greedy CTC (argmax per frame, collapse repeats, drop blank)
- Normalization: `default` applied to reference and hypothesis

## Overall

| Metric | Rate | Errors | Ref. units | S | D | I |
|---|---|---|---|---|---|---|
| WER | 36.36% | 1314 | 3614 | 1002 | 107 | 205 |
| CER | 9.01% | 2034 | 22579 | 534 | 665 | 835 |

Corpus rates are total errors divided by total reference units (not the mean of per-utterance rates).

Per-utterance WER: mean 46.65%, median 38.10%; 9 perfect, 35 at >=100%; 0 empty hypotheses.

## Examples

| Record | Speaker | Reference | Prediction | WER | CER |
|---|---|---|---|---|---|
| `K04:S08:S08_T01_004.wav` | K04:S08 | jurusan téknik informatika | jurusan téknik informatika | 0.00% | 0.00% |
| `K08:S05:S05_T05_003.wav` | K08:S05 | nu matak resep lain ukur hiburanana tapi aya tantangan jeung strategi kadang kudu mikir gancang jeung kompak jeung batur mah mun keur maén bareng | nu matak resep lain ukur hiburanana tapi aya tantangan jeung stratégi kadang kudu mikir gancang jeung kompak jeung batur mah mun keur maén bareng | 4.17% | 0.69% |
| `K04:S08:S08_T02_060.wav` | K04:S08 | informasi anyar dina internét | informasi anyar dina internét ut | 25.00% | 10.34% |
| `K08:S05:S05_T02_004.wav` | K08:S05 | bapa ogé bageur tapi cara némbongkeun perhatianna rada béda sok méré naséhat sangkan tanggung jawab jeung ulah gampang nyerah mun aya nu susah | bapal gé bageur tapi cara némbongkeun paratiana rada bédasok méréna séhat sangkan tangun jawap jeung ulah gampang nyerah mun aya nu susah | 39.13% | 7.75% |
| `K04:S08:S08_T04_016.wav` | K04:S08 | kudu mahal atawa méwah anu | kudu ma hal atawa méwah anu pen | 60.00% | 19.23% |
| `K04:S08:S08_T03_015.wav` | K04:S08 | ngeunaan pagawéanana jeung | n mina an palr gawéanana jeng kaa | 233.33% | 46.15% |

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

`K04:S08:S08_T02_060.wav`

```text
REF: informasi anyar dina internét * 
HYP: informasi anyar dina internét ut
                                   I
```

`K08:S05:S05_T02_004.wav`

```text
REF: bapa  ogé bageur tapi cara némbongkeun perhatianna rada béda    sok méré   naséhat sangkan tanggung jawab jeung ulah gampang nyerah mun aya nu susah
HYP: bapal gé  bageur tapi cara némbongkeun paratiana   rada bédasok *   méréna séhat   sangkan tangun   jawap jeung ulah gampang nyerah mun aya nu susah
     S     S                                S                S       D   S      S               S        S
```

`K04:S08:S08_T04_016.wav`

```text
REF: kudu *  mahal atawa méwah anu *  
HYP: kudu ma hal   atawa méwah anu pen
          I  S                     I
```

`K04:S08:S08_T03_015.wav`

```text
REF: * *    ngeunaan *    pagawéanana jeung *  
HYP: n mina an       palr gawéanana   jeng  kaa
     I I    S        I    S           S     I
```

## Error types

| Error span type | Count |
|---|---|
| near_miss | 539 |
| other | 343 |
| segmentation | 118 |

`segmentation`: only word boundaries differ; `near_miss`: substitution within about one character per three; `other`: different word, deletion, or insertion.

## Most frequent word substitutions

| Reference | Prediction | Count |
|---|---|---|
| manéh | anjeun | 12 |
| jeung | jeng | 9 |
| kuliah | kulia | 8 |
| abdi | abbdi | 6 |
| tugas | tuga | 5 |
| tuluy | tului | 5 |
| jawab | jawap | 5 |
| ngobrol | ngobro | 4 |
| ahir | sahir | 4 |
| gaduh | gadu | 4 |
| lamun | namun | 3 |
| barang | bareng | 3 |
| imah | mah | 3 |
| éta | eta | 3 |
| nepi | nepika | 3 |

## Most often misrecognized reference words

(words occurring at least 3 times)

| Word | Occurrences | Errors (S+D) | Error rate | Train count |
|---|---|---|---|---|
| ka | 34 | 25 | 73.53% | 44 |
| abdi | 137 | 25 | 18.25% | 119 |
| jeung | 86 | 19 | 22.09% | 42 |
| kuliah | 34 | 15 | 44.12% | 20 |
| nu | 93 | 15 | 16.13% | 41 |
| ngobrol | 16 | 14 | 87.50% | 8 |
| ti | 30 | 13 | 43.33% | 23 |
| manéh | 18 | 12 | 66.67% | 0 |
| di | 36 | 11 | 30.56% | 66 |
| keur | 27 | 10 | 37.04% | 16 |
| lamun | 32 | 10 | 31.25% | 9 |
| jadwal | 9 | 9 | 100.00% | 1 |
| kulawarga | 20 | 9 | 45.00% | 8 |
| teu | 20 | 9 | 45.00% | 24 |
| kadang | 38 | 9 | 23.68% | 16 |

## Deleted and inserted words

| Deleted word | Count |
|---|---|
| ka | 21 |
| nu | 7 |
| ti | 6 |
| teu | 4 |
| di | 4 |
| abdi | 3 |
| pas | 3 |
| mun | 3 |
| ibu | 2 |
| tangga | 2 |

| Inserted word | Count |
|---|---|
| di | 29 |
| na | 16 |
| a | 11 |
| pang | 7 |
| ka | 6 |
| nga | 5 |
| n | 5 |
| sa | 5 |
| i | 4 |
| ku | 4 |

## Effect of word frequency in the training set

| Train frequency | Ref. tokens | Distinct words | Token error rate (S+D) |
|---|---|---|---|
| unseen in train (0) | 651 | 387 | 52.23% |
| rare (1-2) | 632 | 236 | 38.61% |
| uncommon (3-9) | 813 | 156 | 30.14% |
| common (>=10) | 1518 | 65 | 18.45% |

## Character confusions

| Reference char | Predicted char | Count |
|---|---|---|
| a | e | 28 |
| e | é | 27 |
| e | a | 23 |
| é | e | 20 |
| u | a | 15 |
| é | u | 13 |
| h | n | 13 |
| o | a | 12 |
| a | <space> | 12 |
| y | i | 12 |
| a | u | 9 |
| u | o | 9 |
| b | p | 9 |
| g | k | 8 |
| u | e | 8 |

## By speaker

| Group | Utts | Speakers | Ref. words | WER | CER | S | D | I |
|---|---|---|---|---|---|---|---|---|
| K04:S08 | 183 | 1 | 1091 | 54.63% | 16.93% | 433 | 27 | 136 |
| K08:S05 | 66 | 1 | 1360 | 30.81% | 5.92% | 336 | 51 | 32 |
| K08:S06 | 62 | 1 | 1163 | 25.71% | 5.07% | 233 | 29 | 37 |

## By source corpus

| Group | Utts | Speakers | Ref. words | WER | CER | S | D | I |
|---|---|---|---|---|---|---|---|---|
| K04 | 183 | 1 | 1091 | 54.63% | 16.93% | 433 | 27 | 136 |
| K08 | 128 | 2 | 2523 | 28.46% | 5.51% | 569 | 80 | 69 |

## By gender

| Group | Utts | Speakers | Ref. words | WER | CER | S | D | I |
|---|---|---|---|---|---|---|---|---|
| m | 249 | 2 | 2451 | 41.41% | 10.95% | 769 | 78 | 168 |
| f | 62 | 1 | 1163 | 25.71% | 5.07% | 233 | 29 | 37 |

## By utterance duration

| Group | Utts | Speakers | Ref. words | WER | CER | S | D | I |
|---|---|---|---|---|---|---|---|---|
| <3 s | 78 | 1 | 338 | 61.24% | 18.46% | 148 | 9 | 50 |
| 3-6 s | 123 | 3 | 952 | 46.11% | 14.13% | 323 | 28 | 88 |
| 6-10 s | 50 | 3 | 900 | 26.78% | 5.35% | 189 | 32 | 20 |
| >=10 s | 60 | 2 | 1424 | 29.99% | 5.60% | 342 | 38 | 47 |

## By native status

| Group | Utts | Speakers | Ref. words | WER | CER | S | D | I |
|---|---|---|---|---|---|---|---|---|
| unknown | 183 | 1 | 1091 | 54.63% | 16.93% | 433 | 27 | 136 |
| native | 128 | 2 | 2523 | 28.46% | 5.51% | 569 | 80 | 69 |

## By annotated events

| Group | Utts | Speakers | Ref. words | WER | CER | S | D | I |
|---|---|---|---|---|---|---|---|---|
| none | 183 | 1 | 1091 | 54.63% | 16.93% | 433 | 27 | 136 |
| unknown | 128 | 2 | 2523 | 28.46% | 5.51% | 569 | 80 | 69 |

## By topic

| Group | Utts | Speakers | Ref. words | WER | CER | S | D | I |
|---|---|---|---|---|---|---|---|---|
| T04 | 21 | 1 | 101 | 67.33% | 20.92% | 46 | 0 | 22 |
| T03 | 60 | 1 | 343 | 60.93% | 18.94% | 148 | 9 | 52 |
| T02 | 62 | 1 | 378 | 51.59% | 15.98% | 149 | 10 | 36 |
| T01 | 40 | 1 | 269 | 46.10% | 14.09% | 90 | 8 | 26 |
| Food | 24 | 2 | 480 | 32.50% | 5.44% | 116 | 19 | 21 |
| Work_Education | 24 | 2 | 460 | 29.35% | 6.42% | 110 | 13 | 12 |
| Daily | 27 | 2 | 570 | 27.89% | 5.15% | 128 | 18 | 13 |
| Family | 30 | 2 | 589 | 26.49% | 5.39% | 128 | 17 | 11 |
| Hobby | 23 | 2 | 424 | 26.42% | 5.27% | 87 | 13 | 12 |

## Caveats

- Groups with few utterances or a single speaker confound the grouping factor with speaker identity.
- Recording quality and environment labels are inconsistent across sources and were mapped to coarse categories.
