# Analisis sensitivitas normalisasi · fold_accents

> Preset `fold_accents` diterapkan pada prediksi dan referensi uji terkoreksi. Skor utama MMS-1B memakai preset `default`. [Laporan checkpoint akhir](../../../model_utama/utama-test/report.md)

- Split: `test` (311 utterances, 3 speakers, 29.9 min)
- Predictions: `experiments/fine_tuning/results/mms-1b-refinement/training/test.json`
- Checkpoint: `fold_accents`
- Decoding: greedy CTC (argmax per frame, collapse repeats, drop blank)
- Normalization: `fold_accents` applied to reference and hypothesis

## Overall

| Metric | Rate | Errors | Ref. units | S | D | I |
|---|---|---|---|---|---|---|
| WER | 24.79% | 896 | 3614 | 682 | 55 | 159 |
| CER | 6.79% | 1532 | 22579 | 350 | 556 | 626 |

Corpus rates are total errors divided by total reference units (not the mean of per-utterance rates).

Per-utterance WER: mean 33.26%, median 25.00%; 25 perfect, 14 at >=100%; 0 empty hypotheses.

## Examples

| Record | Speaker | Reference | Prediction | WER | CER |
|---|---|---|---|---|---|
| `K04:S08:S08_T01_002.wav` | K04:S08 | umur abdi ayeuna dua puluh taun | umur abdi ayeuna dua puluh taun | 0.00% | 0.00% |
| `K08:S05:S05_T04_003.wav` | K08:S05 | nu ngajadikeun betah teh sabab sok aya hal anyar nu bisa dipelajari mimiti mah loba nu teu kaharti tapi pas programna hasil jalan aya rasa puas sorangan | nu ngajadikeun betah teh sabab sok aya hal anyar nu bisa dipelajari mimiti mah loba nu teu kaharti tapi pas programna hasil jalan aya rasa puah sorangan | 3.70% | 0.66% |
| `K08:S05:S05_T02_009.wav` | K08:S05 | nu paling inget mah nya waktu liburan ka luar negeri bareng kulawarga rasana beda pisan jeung poe biasa sabab urang bisa jalan jalan bari teu kaburu ku jadwal masing masing | nu paling inget mah nya waktu liburan kaluar negri bareng kulawarga rasana beda pisan jeung kopoe biasa sabab urang bisa jalan jalan bari teu kaburu ku jaduwal masing masing | 16.67% | 2.91% |
| `K08:S05:S05_T03_011.wav` | K08:S05 | jajanan sunda mah loba pisan pilihana ti cibay nepi ka cimol unggal nyobaan deui sok aya wae nu ngingetkeun ka jaman baheula | jajanan sunda mah loba pisan pilihanana ti ci bae nepi ka ci mo unggal nyobahan deui sok aya wae nu ngingetkeun ka jaman baheula | 27.27% | 5.65% |
| `K04:S08:S08_T01_011.wav` | K04:S08 | sedengkeun ib indung abdi asalna ti banyumas jawa | sedengkeun itu indung abdi asalna tiga nyumas ja | 50.00% | 14.29% |
| `K04:S08:S08_T02_008.wav` | K04:S08 | supaya henteu | p aya ngenteu bu | 200.00% | 61.54% |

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

`K08:S05:S05_T02_009.wav`

```text
REF: nu paling inget mah nya waktu liburan ka luar   negeri bareng kulawarga rasana beda pisan jeung poe   biasa sabab urang bisa jalan jalan bari teu kaburu ku jadwal  masing masing
HYP: nu paling inget mah nya waktu liburan *  kaluar negri  bareng kulawarga rasana beda pisan jeung kopoe biasa sabab urang bisa jalan jalan bari teu kaburu ku jaduwal masing masing
                                           D  S      S                                               S                                                           S
```

`K08:S05:S05_T03_011.wav`

```text
REF: jajanan sunda mah loba pisan pilihana   ti *  cibay nepi ka *  cimol unggal nyobaan  deui sok aya wae nu ngingetkeun ka jaman baheula
HYP: jajanan sunda mah loba pisan pilihanana ti ci bae   nepi ka ci mo    unggal nyobahan deui sok aya wae nu ngingetkeun ka jaman baheula
                                  S             I  S             I  S            S
```

`K04:S08:S08_T01_011.wav`

```text
REF: sedengkeun ib  indung abdi asalna ti   banyumas jawa
HYP: sedengkeun itu indung abdi asalna tiga nyumas   ja  
                S                      S    S        S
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
| near_miss | 391 |
| other | 264 |
| segmentation | 69 |

`segmentation`: only word boundaries differ; `near_miss`: substitution within about one character per three; `other`: different word, deletion, or insertion.

## Most frequent word substitutions

| Reference | Prediction | Count |
|---|---|---|
| maneh | anjeun | 12 |
| imah | mah | 4 |
| barang | bareng | 4 |
| jadwal | jadwa | 4 |
| bageur | bager | 4 |
| kuliah | kulia | 3 |
| abdi | abbdi | 3 |
| lamun | namun | 3 |
| kadang | kadeng | 3 |
| atuh | atu | 3 |
| kunaon | naon | 3 |
| tanggung | tang | 3 |
| cimol | ci | 3 |
| nu | anu | 3 |
| akhir | ahir | 3 |

## Most often misrecognized reference words

(words occurring at least 3 times)

| Word | Occurrences | Errors (S+D) | Error rate | Train count |
|---|---|---|---|---|
| abdi | 137 | 15 | 10.95% | 487 |
| maneh | 18 | 12 | 66.67% | 0 |
| cimol | 11 | 11 | 100.00% | 0 |
| ka | 34 | 11 | 32.35% | 192 |
| kadang | 38 | 9 | 23.68% | 50 |
| nu | 93 | 9 | 9.68% | 174 |
| jadwal | 9 | 8 | 88.89% | 5 |
| tanggung | 7 | 7 | 100.00% | 3 |
| sanggeus | 12 | 7 | 58.33% | 22 |
| kulawarga | 20 | 7 | 35.00% | 43 |
| keur | 27 | 7 | 25.93% | 84 |
| lamun | 32 | 7 | 21.88% | 32 |
| kuliah | 34 | 7 | 20.59% | 85 |
| desain | 5 | 5 | 100.00% | 1 |
| sederhana | 6 | 5 | 83.33% | 1 |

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
| teh | 1 |
| i | 1 |

| Inserted word | Count |
|---|---|
| di | 12 |
| na | 12 |
| ka | 10 |
| ci | 6 |
| i | 4 |
| a | 4 |
| ku | 4 |
| ti | 3 |
| bu | 3 |
| ng | 2 |

## Effect of word frequency in the training set

| Train frequency | Ref. tokens | Distinct words | Token error rate (S+D) |
|---|---|---|---|
| unseen in train (0) | 343 | 229 | 48.98% |
| rare (1-2) | 276 | 155 | 36.59% |
| uncommon (3-9) | 580 | 234 | 25.86% |
| common (>=10) | 2415 | 221 | 13.17% |

## Character confusions

| Reference char | Predicted char | Count |
|---|---|---|
| a | e | 26 |
| e | a | 23 |
| h | n | 13 |
| u | a | 11 |
| b | p | 11 |
| o | u | 9 |
| a | u | 9 |
| a | o | 8 |
| g | k | 6 |
| i | e | 6 |
| w | u | 5 |
| n | <space> | 5 |
| l | n | 4 |
| l | r | 4 |
| h | k | 4 |

## By speaker

| Group | Utts | Speakers | Ref. words | WER | CER | S | D | I |
|---|---|---|---|---|---|---|---|---|
| K04:S08 | 183 | 1 | 1091 | 40.15% | 13.72% | 317 | 18 | 103 |
| K08:S05 | 66 | 1 | 1360 | 18.46% | 3.71% | 200 | 24 | 27 |
| K08:S06 | 62 | 1 | 1163 | 17.80% | 3.75% | 165 | 13 | 29 |

## By source corpus

| Group | Utts | Speakers | Ref. words | WER | CER | S | D | I |
|---|---|---|---|---|---|---|---|---|
| K04 | 183 | 1 | 1091 | 40.15% | 13.72% | 317 | 18 | 103 |
| K08 | 128 | 2 | 2523 | 18.15% | 3.73% | 365 | 37 | 56 |

## By gender

| Group | Utts | Speakers | Ref. words | WER | CER | S | D | I |
|---|---|---|---|---|---|---|---|---|
| m | 249 | 2 | 2451 | 28.11% | 8.28% | 517 | 42 | 130 |
| f | 62 | 1 | 1163 | 17.80% | 3.75% | 165 | 13 | 29 |

## By utterance duration

| Group | Utts | Speakers | Ref. words | WER | CER | S | D | I |
|---|---|---|---|---|---|---|---|---|
| <3 s | 78 | 1 | 338 | 43.79% | 14.23% | 106 | 7 | 35 |
| 3-6 s | 123 | 3 | 952 | 34.35% | 11.65% | 240 | 15 | 72 |
| 6-10 s | 50 | 3 | 900 | 18.56% | 3.99% | 133 | 18 | 16 |
| >=10 s | 60 | 2 | 1424 | 17.84% | 3.49% | 203 | 15 | 36 |

## By native status

| Group | Utts | Speakers | Ref. words | WER | CER | S | D | I |
|---|---|---|---|---|---|---|---|---|
| unknown | 183 | 1 | 1091 | 40.15% | 13.72% | 317 | 18 | 103 |
| native | 128 | 2 | 2523 | 18.15% | 3.73% | 365 | 37 | 56 |

## By annotated events

| Group | Utts | Speakers | Ref. words | WER | CER | S | D | I |
|---|---|---|---|---|---|---|---|---|
| none | 183 | 1 | 1091 | 40.15% | 13.72% | 317 | 18 | 103 |
| unknown | 128 | 2 | 2523 | 18.15% | 3.73% | 365 | 37 | 56 |

## By topic

| Group | Utts | Speakers | Ref. words | WER | CER | S | D | I |
|---|---|---|---|---|---|---|---|---|
| T04 | 21 | 1 | 101 | 45.54% | 17.56% | 32 | 0 | 14 |
| T03 | 60 | 1 | 343 | 43.73% | 14.53% | 110 | 7 | 33 |
| T01 | 40 | 1 | 269 | 38.29% | 13.12% | 72 | 9 | 22 |
| T02 | 62 | 1 | 378 | 36.77% | 12.36% | 103 | 2 | 34 |
| Food | 24 | 2 | 480 | 23.96% | 4.15% | 82 | 12 | 21 |
| Hobby | 23 | 2 | 424 | 18.87% | 3.72% | 63 | 5 | 12 |
| Work_Education | 24 | 2 | 460 | 17.39% | 4.21% | 71 | 6 | 3 |
| Family | 30 | 2 | 589 | 16.64% | 3.65% | 80 | 9 | 9 |
| Daily | 27 | 2 | 570 | 14.91% | 3.06% | 69 | 5 | 11 |

## Caveats

- Groups with few utterances or a single speaker confound the grouping factor with speaker identity.
- Recording quality and environment labels are inconsistent across sources and were mapped to coarse categories.
