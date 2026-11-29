# Evaluation report: data-100

> Evaluasi ini menggunakan referensi uji terkoreksi. Protokol, skor pembanding, dan konteks penghitungan ulang tersedia pada [ringkasan evaluasi akhir](../../../ringkasan_evaluasi.md).

- Split: `test` (311 utterances, 3 speakers, 29.9 min)
- Predictions: `experiments/fine_tuning/results/mms-1b-refinement/experiments/data_quantity/data-100/test.json`
- Checkpoint: `100% data latih`
- Decoding: greedy CTC (argmax per frame, collapse repeats, drop blank)
- Normalization: `default` applied to reference and hypothesis

## Overall

| Metric | Rate | Errors | Ref. units | S | D | I |
|---|---|---|---|---|---|---|
| WER | 29.99% | 1084 | 3614 | 852 | 65 | 167 |
| CER | 7.94% | 1792 | 22579 | 535 | 631 | 626 |

Corpus rates are total errors divided by total reference units (not the mean of per-utterance rates).

Per-utterance WER: mean 39.27%, median 33.33%; 11 perfect, 20 at >=100%; 0 empty hypotheses.

## Examples

| Record | Speaker | Reference | Prediction | WER | CER |
|---|---|---|---|---|---|
| `K04:S08:S08_T02_001.wav` | K04:S08 | ari kagiatan sapo | ari kagiatan sapo | 0.00% | 0.00% |
| `K08:S05:S05_T04_003.wav` | K08:S05 | nu ngajadikeun betah téh sabab sok aya hal anyar nu bisa dipelajari mimiti mah loba nu teu kaharti tapi pas programna hasil jalan aya rasa puas sorangan | nu ngajadikeun betah téh sabab sok aya hal anyar nu bisa dipelajari mimiti mah loba nu teu kaharti tapi pas programna hasil jalan aya rasa puah sorangan | 3.70% | 0.66% |
| `K08:S06:S06_T02_013.wav` | K08:S06 | adik abdi ogé rajin sareng di bumi urang biasana silih bantosan lamun aya anu peryogi | adi abdi ogé rajin sareng di bumi urang biasana silih bantosan nlamun aya anu peroyogi | 20.00% | 3.53% |
| `K04:S08:S08_T03_001.wav` | K04:S08 | luang henteu béak ngan ukur pikeun | luang henteu berak ngan ukur pike | 33.33% | 11.76% |
| `K04:S08:S08_T04_005.wav` | K04:S08 | anu basajan tapi ngeunah salah sahiji | anu bejasan tapi ngenah salah sahiji kadah | 50.00% | 27.03% |
| `K04:S08:S08_T03_015.wav` | K04:S08 | ngeunaan pagawéanana jeung | n inaan palgaweana na jeung kaa | 166.67% | 38.46% |

Word alignments (S = substitution, D = deletion, I = insertion):

`K04:S08:S08_T02_001.wav`

```text
REF: ari kagiatan sapo
HYP: ari kagiatan sapo
```

`K08:S05:S05_T04_003.wav`

```text
REF: nu ngajadikeun betah téh sabab sok aya hal anyar nu bisa dipelajari mimiti mah loba nu teu kaharti tapi pas programna hasil jalan aya rasa puas sorangan
HYP: nu ngajadikeun betah téh sabab sok aya hal anyar nu bisa dipelajari mimiti mah loba nu teu kaharti tapi pas programna hasil jalan aya rasa puah sorangan
                                                                                                                                                S
```

`K08:S06:S06_T02_013.wav`

```text
REF: adik abdi ogé rajin sareng di bumi urang biasana silih bantosan lamun  aya anu peryogi 
HYP: adi  abdi ogé rajin sareng di bumi urang biasana silih bantosan nlamun aya anu peroyogi
     S                                                               S              S
```

`K04:S08:S08_T03_001.wav`

```text
REF: luang henteu béak  ngan ukur pikeun
HYP: luang henteu berak ngan ukur pike  
                  S               S
```

`K04:S08:S08_T04_005.wav`

```text
REF: anu basajan tapi ngeunah salah sahiji *    
HYP: anu bejasan tapi ngenah  salah sahiji kadah
         S            S                    I
```

`K04:S08:S08_T03_015.wav`

```text
REF: * ngeunaan pagawéanana *  jeung *  
HYP: n inaan    palgaweana  na jeung kaa
     I S        S           I        I
```

## Error types

| Error span type | Count |
|---|---|
| near_miss | 504 |
| other | 298 |
| segmentation | 77 |

`segmentation`: only word boundaries differ; `near_miss`: substitution within about one character per three; `other`: different word, deletion, or insertion.

## Most frequent word substitutions

| Reference | Prediction | Count |
|---|---|---|
| abdi | abi | 37 |
| manéh | anjeun | 12 |
| kadang | kadeng | 8 |
| ogé | oge | 7 |
| téh | teh | 5 |
| poé | poe | 4 |
| éta | eta | 4 |
| atuh | atu | 4 |
| tanggung | tang | 4 |
| bageur | bager | 4 |
| kunaon | naon | 4 |
| desain | disaén | 4 |
| rék | rek | 3 |
| ngeunah | ngenah | 3 |
| dibereskeun | dibéréskeun | 3 |

## Most often misrecognized reference words

(words occurring at least 3 times)

| Word | Occurrences | Errors (S+D) | Error rate | Train count |
|---|---|---|---|---|
| abdi | 137 | 49 | 35.77% | 487 |
| nu | 93 | 15 | 16.13% | 174 |
| kadang | 38 | 14 | 36.84% | 50 |
| manéh | 18 | 13 | 72.22% | 0 |
| ogé | 27 | 12 | 44.44% | 117 |
| keur | 27 | 10 | 37.04% | 84 |
| ka | 34 | 10 | 29.41% | 192 |
| sanggeus | 12 | 8 | 66.67% | 22 |
| tanggung | 7 | 7 | 100.00% | 3 |
| cimol | 11 | 7 | 63.64% | 0 |
| nyobaan | 17 | 7 | 41.18% | 17 |
| ti | 30 | 7 | 23.33% | 111 |
| téh | 42 | 7 | 16.67% | 307 |
| jeung | 86 | 7 | 8.14% | 197 |
| sederhana | 6 | 6 | 100.00% | 1 |

## Deleted and inserted words

| Deleted word | Count |
|---|---|
| nu | 8 |
| ka | 7 |
| keur | 4 |
| ibu | 2 |
| di | 2 |
| rupa | 2 |
| sok | 2 |
| ku | 2 |
| ti | 2 |
| tangga | 1 |

| Inserted word | Count |
|---|---|
| na | 30 |
| di | 13 |
| ka | 7 |
| a | 6 |
| sa | 6 |
| pang | 5 |
| ku | 4 |
| ci | 4 |
| keun | 3 |
| ter | 2 |

## Effect of word frequency in the training set

| Train frequency | Ref. tokens | Distinct words | Token error rate (S+D) |
|---|---|---|---|
| unseen in train (0) | 352 | 237 | 53.12% |
| rare (1-2) | 278 | 156 | 38.49% |
| uncommon (3-9) | 575 | 232 | 32.52% |
| common (>=10) | 2409 | 219 | 18.10% |

## Character confusions

| Reference char | Predicted char | Count |
|---|---|---|
| é | e | 98 |
| a | e | 35 |
| e | a | 20 |
| e | é | 16 |
| é | u | 14 |
| h | n | 12 |
| u | a | 11 |
| u | o | 9 |
| g | k | 8 |
| u | e | 7 |
| g | m | 7 |
| é | a | 7 |
| i | é | 7 |
| e | i | 6 |
| <space> | a | 6 |

## By speaker

| Group | Utts | Speakers | Ref. words | WER | CER | S | D | I |
|---|---|---|---|---|---|---|---|---|
| K04:S08 | 183 | 1 | 1091 | 47.66% | 15.45% | 394 | 22 | 104 |
| K08:S05 | 66 | 1 | 1360 | 23.09% | 4.63% | 253 | 28 | 33 |
| K08:S06 | 62 | 1 | 1163 | 21.50% | 4.61% | 205 | 15 | 30 |

## By source corpus

| Group | Utts | Speakers | Ref. words | WER | CER | S | D | I |
|---|---|---|---|---|---|---|---|---|
| K04 | 183 | 1 | 1091 | 47.66% | 15.45% | 394 | 22 | 104 |
| K08 | 128 | 2 | 2523 | 22.35% | 4.62% | 458 | 43 | 63 |

## By gender

| Group | Utts | Speakers | Ref. words | WER | CER | S | D | I |
|---|---|---|---|---|---|---|---|---|
| m | 249 | 2 | 2451 | 34.03% | 9.58% | 647 | 50 | 137 |
| f | 62 | 1 | 1163 | 21.50% | 4.61% | 205 | 15 | 30 |

## By utterance duration

| Group | Utts | Speakers | Ref. words | WER | CER | S | D | I |
|---|---|---|---|---|---|---|---|---|
| <3 s | 78 | 1 | 338 | 51.18% | 15.92% | 132 | 5 | 36 |
| 3-6 s | 123 | 3 | 952 | 41.07% | 13.31% | 295 | 23 | 73 |
| 6-10 s | 50 | 3 | 900 | 22.33% | 4.82% | 166 | 12 | 23 |
| >=10 s | 60 | 2 | 1424 | 22.40% | 4.37% | 259 | 25 | 35 |

## By native status

| Group | Utts | Speakers | Ref. words | WER | CER | S | D | I |
|---|---|---|---|---|---|---|---|---|
| unknown | 183 | 1 | 1091 | 47.66% | 15.45% | 394 | 22 | 104 |
| native | 128 | 2 | 2523 | 22.35% | 4.62% | 458 | 43 | 63 |

## By annotated events

| Group | Utts | Speakers | Ref. words | WER | CER | S | D | I |
|---|---|---|---|---|---|---|---|---|
| none | 183 | 1 | 1091 | 47.66% | 15.45% | 394 | 22 | 104 |
| unknown | 128 | 2 | 2523 | 22.35% | 4.62% | 458 | 43 | 63 |

## By topic

| Group | Utts | Speakers | Ref. words | WER | CER | S | D | I |
|---|---|---|---|---|---|---|---|---|
| T03 | 60 | 1 | 343 | 52.77% | 16.92% | 138 | 5 | 38 |
| T04 | 21 | 1 | 101 | 47.52% | 18.63% | 34 | 1 | 13 |
| T02 | 62 | 1 | 378 | 47.35% | 14.21% | 139 | 7 | 33 |
| T01 | 40 | 1 | 269 | 41.64% | 14.09% | 83 | 9 | 20 |
| Food | 24 | 2 | 480 | 27.08% | 4.78% | 97 | 10 | 23 |
| Work_Education | 24 | 2 | 460 | 22.39% | 5.18% | 90 | 6 | 7 |
| Daily | 27 | 2 | 570 | 21.93% | 4.38% | 99 | 10 | 16 |
| Family | 30 | 2 | 589 | 20.37% | 4.60% | 100 | 13 | 7 |
| Hobby | 23 | 2 | 424 | 20.28% | 4.18% | 72 | 4 | 10 |

## Caveats

- Groups with few utterances or a single speaker confound the grouping factor with speaker identity.
- Recording quality and environment labels are inconsistent across sources and were mapped to coarse categories.
