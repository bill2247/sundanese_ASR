# Evaluation report: normalisasi_audio

> Evaluasi ini menggunakan referensi uji terkoreksi. Protokol, skor pembanding, dan konteks penghitungan ulang tersedia pada [ringkasan evaluasi akhir](../../../ringkasan_evaluasi.md).

- Split: `test` (311 utterances, 3 speakers, 29.9 min)
- Predictions: `experiments/fine_tuning/results/mms-1b-refinement/experiments/normalisasi_audio/predictions/test.json`
- Checkpoint: `Audio mono 16 kHz`
- Decoding: greedy CTC (argmax per frame, collapse repeats, drop blank)
- Normalization: `default` applied to reference and hypothesis

## Overall

| Metric | Rate | Errors | Ref. units | S | D | I |
|---|---|---|---|---|---|---|
| WER | 27.06% | 978 | 3614 | 761 | 57 | 160 |
| CER | 7.41% | 1672 | 22579 | 490 | 558 | 624 |

Corpus rates are total errors divided by total reference units (not the mean of per-utterance rates).

Per-utterance WER: mean 36.78%, median 28.57%; 16 perfect, 16 at >=100%; 0 empty hypotheses.

## Examples

| Record | Speaker | Reference | Prediction | WER | CER |
|---|---|---|---|---|---|
| `K04:S08:S08_T01_002.wav` | K04:S08 | umur abdi ayeuna dua puluh taun | umur abdi ayeuna dua puluh taun | 0.00% | 0.00% |
| `K08:S05:S05_T04_003.wav` | K08:S05 | nu ngajadikeun betah téh sabab sok aya hal anyar nu bisa dipelajari mimiti mah loba nu teu kaharti tapi pas programna hasil jalan aya rasa puas sorangan | nu ngajadikeun betah téh sabab sok aya hal anyar nu bisa dipelajari mimiti mah loba nu teu kaharti tapi pas programna hasil jalan aya rasa puah sorangan | 3.70% | 0.66% |
| `K08:S05:S05_T03_008.wav` | K08:S05 | aya teu kadaharan nu sok ngingetkeun kana waktu budak cing caritakeun | aya teu kadaharannu sok ngingetkeun kana waktu budak cing caritakeun | 18.18% | 1.45% |
| `K08:S05:S05_T02_004.wav` | K08:S05 | bapa ogé bageur tapi cara némbongkeun perhatianna rada béda sok méré naséhat sangkan tanggung jawab jeung ulah gampang nyerah mun aya nu susah | bapal ogé bager tapi cara némbongkeun ppaharahatihanna rada béda sok méré na séhat sangkan tangung jawap jeung ulah gampang nyerah mun aya nu susah | 30.43% | 7.75% |
| `K04:S08:S08_T03_014.wav` | K04:S08 | deui ka bandung ari bapa mah kadang nyaritakeun | ik dieu ka bandung ari bapa mah kanu nyaritake | 50.00% | 21.28% |
| `K04:S08:S08_T02_008.wav` | K04:S08 | supaya henteu | p aya ngenteu bu | 200.00% | 61.54% |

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

`K08:S05:S05_T03_008.wav`

```text
REF: aya teu kadaharan   nu sok ngingetkeun kana waktu budak cing caritakeun
HYP: aya teu kadaharannu *  sok ngingetkeun kana waktu budak cing caritakeun
             S           D
```

`K08:S05:S05_T02_004.wav`

```text
REF: bapa  ogé bageur tapi cara némbongkeun perhatianna      rada béda sok méré *  naséhat sangkan tanggung jawab jeung ulah gampang nyerah mun aya nu susah
HYP: bapal ogé bager  tapi cara némbongkeun ppaharahatihanna rada béda sok méré na séhat   sangkan tangung  jawap jeung ulah gampang nyerah mun aya nu susah
     S         S                            S                                   I  S               S        S
```

`K04:S08:S08_T03_014.wav`

```text
REF: *  deui ka bandung ari bapa mah kadang nyaritakeun
HYP: ik dieu ka bandung ari bapa mah kanu   nyaritake  
     I  S                            S      S
```

`K04:S08:S08_T02_008.wav`

```text
REF: * supaya henteu  * 
HYP: p aya    ngenteu bu
     I S      S       I
```

## Error types

| Error span type | Count |
|---|---|
| near_miss | 451 |
| other | 277 |
| segmentation | 67 |

`segmentation`: only word boundaries differ; `near_miss`: substitution within about one character per three; `other`: different word, deletion, or insertion.

## Most frequent word substitutions

| Reference | Prediction | Count |
|---|---|---|
| manéh | anjeun | 12 |
| ogé | oge | 7 |
| jadwal | jadwa | 5 |
| imah | mah | 4 |
| téh | teh | 4 |
| poé | poe | 4 |
| éta | eta | 4 |
| barang | bareng | 4 |
| bageur | bager | 4 |
| karédok | karedok | 4 |
| kuliah | kulia | 3 |
| téknologi | teknologi | 3 |
| abdi | abbdi | 3 |
| lamun | namun | 3 |
| kadang | kadeng | 3 |

## Most often misrecognized reference words

(words occurring at least 3 times)

| Word | Occurrences | Errors (S+D) | Error rate | Train count |
|---|---|---|---|---|
| abdi | 137 | 15 | 10.95% | 487 |
| manéh | 18 | 12 | 66.67% | 0 |
| cimol | 11 | 11 | 100.00% | 0 |
| ka | 34 | 11 | 32.35% | 192 |
| ogé | 27 | 10 | 37.04% | 117 |
| kadang | 38 | 9 | 23.68% | 50 |
| nu | 93 | 9 | 9.68% | 174 |
| jadwal | 9 | 8 | 88.89% | 5 |
| tanggung | 7 | 7 | 100.00% | 3 |
| sanggeus | 12 | 7 | 58.33% | 22 |
| kulawarga | 20 | 7 | 35.00% | 43 |
| keur | 27 | 7 | 25.93% | 84 |
| lamun | 32 | 7 | 21.88% | 32 |
| kuliah | 34 | 7 | 20.59% | 85 |
| poé | 14 | 6 | 42.86% | 25 |

## Deleted and inserted words

| Deleted word | Count |
|---|---|
| ka | 9 |
| ku | 5 |
| nu | 4 |
| keur | 2 |
| di | 2 |
| mun | 2 |
| bapa | 1 |
| rumah | 1 |
| téh | 1 |
| i | 1 |

| Inserted word | Count |
|---|---|
| di | 12 |
| na | 12 |
| ka | 10 |
| ci | 6 |
| i | 5 |
| a | 4 |
| ku | 4 |
| ti | 3 |
| bu | 3 |
| ng | 2 |

## Effect of word frequency in the training set

| Train frequency | Ref. tokens | Distinct words | Token error rate (S+D) |
|---|---|---|---|
| unseen in train (0) | 352 | 237 | 53.41% |
| rare (1-2) | 278 | 156 | 40.65% |
| uncommon (3-9) | 575 | 232 | 29.04% |
| common (>=10) | 2409 | 219 | 14.53% |

## Character confusions

| Reference char | Predicted char | Count |
|---|---|---|
| é | e | 100 |
| a | e | 27 |
| e | a | 15 |
| é | u | 15 |
| e | é | 14 |
| h | n | 12 |
| u | a | 11 |
| b | p | 11 |
| o | u | 9 |
| é | a | 8 |
| a | u | 8 |
| a | o | 8 |
| g | k | 6 |
| i | e | 5 |
| d | t | 5 |

## By speaker

| Group | Utts | Speakers | Ref. words | WER | CER | S | D | I |
|---|---|---|---|---|---|---|---|---|
| K04:S08 | 183 | 1 | 1091 | 45.92% | 15.16% | 377 | 19 | 105 |
| K08:S06 | 62 | 1 | 1163 | 18.92% | 4.15% | 179 | 13 | 28 |
| K08:S05 | 66 | 1 | 1360 | 18.90% | 3.83% | 205 | 25 | 27 |

## By source corpus

| Group | Utts | Speakers | Ref. words | WER | CER | S | D | I |
|---|---|---|---|---|---|---|---|---|
| K04 | 183 | 1 | 1091 | 45.92% | 15.16% | 377 | 19 | 105 |
| K08 | 128 | 2 | 2523 | 18.91% | 3.98% | 384 | 38 | 55 |

## By gender

| Group | Utts | Speakers | Ref. words | WER | CER | S | D | I |
|---|---|---|---|---|---|---|---|---|
| m | 249 | 2 | 2451 | 30.93% | 9.01% | 582 | 44 | 132 |
| f | 62 | 1 | 1163 | 18.92% | 4.15% | 179 | 13 | 28 |

## By utterance duration

| Group | Utts | Speakers | Ref. words | WER | CER | S | D | I |
|---|---|---|---|---|---|---|---|---|
| <3 s | 78 | 1 | 338 | 48.22% | 15.69% | 121 | 7 | 35 |
| 3-6 s | 123 | 3 | 952 | 39.39% | 12.92% | 285 | 16 | 74 |
| 6-10 s | 50 | 3 | 900 | 19.33% | 4.24% | 140 | 18 | 16 |
| >=10 s | 60 | 2 | 1424 | 18.68% | 3.70% | 215 | 16 | 35 |

## By native status

| Group | Utts | Speakers | Ref. words | WER | CER | S | D | I |
|---|---|---|---|---|---|---|---|---|
| unknown | 183 | 1 | 1091 | 45.92% | 15.16% | 377 | 19 | 105 |
| native | 128 | 2 | 2523 | 18.91% | 3.98% | 384 | 38 | 55 |

## By annotated events

| Group | Utts | Speakers | Ref. words | WER | CER | S | D | I |
|---|---|---|---|---|---|---|---|---|
| none | 183 | 1 | 1091 | 45.92% | 15.16% | 377 | 19 | 105 |
| unknown | 128 | 2 | 2523 | 18.91% | 3.98% | 384 | 38 | 55 |

## By topic

| Group | Utts | Speakers | Ref. words | WER | CER | S | D | I |
|---|---|---|---|---|---|---|---|---|
| T03 | 60 | 1 | 343 | 48.69% | 16.23% | 127 | 7 | 33 |
| T04 | 21 | 1 | 101 | 48.51% | 18.02% | 35 | 0 | 14 |
| T02 | 62 | 1 | 378 | 44.97% | 14.17% | 134 | 2 | 34 |
| T01 | 40 | 1 | 269 | 42.75% | 14.09% | 81 | 10 | 24 |
| Food | 24 | 2 | 480 | 25.42% | 4.48% | 90 | 12 | 20 |
| Hobby | 23 | 2 | 424 | 19.81% | 4.03% | 66 | 6 | 12 |
| Work_Education | 24 | 2 | 460 | 18.04% | 4.55% | 74 | 6 | 3 |
| Family | 30 | 2 | 589 | 16.64% | 3.75% | 80 | 9 | 9 |
| Daily | 27 | 2 | 570 | 15.79% | 3.29% | 74 | 5 | 11 |

## Caveats

- Groups with few utterances or a single speaker confound the grouping factor with speaker identity.
- Recording quality and environment labels are inconsistent across sources and were mapped to coarse categories.
