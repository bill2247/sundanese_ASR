# Evaluation report: e1_baseline

> Evaluasi ini menggunakan referensi uji terkoreksi. Protokol, skor pembanding, dan konteks penghitungan ulang tersedia pada [ringkasan evaluasi akhir](../../../ringkasan_evaluasi.md).

- Split: `test` (311 utterances, 3 speakers, 29.9 min)
- Predictions: `experiments/fine_tuning/results/mms-1b-refinement/experiments/e1_baseline/predictions/test.json`
- Checkpoint: `MMS-1B-All · zero-shot`
- Decoding: greedy CTC (argmax per frame, collapse repeats, drop blank)
- Normalization: `default` applied to reference and hypothesis

## Overall

| Metric | Rate | Errors | Ref. units | S | D | I |
|---|---|---|---|---|---|---|
| WER | 36.14% | 1306 | 3614 | 1061 | 168 | 77 |
| CER | 10.20% | 2302 | 22579 | 828 | 1131 | 343 |

Corpus rates are total errors divided by total reference units (not the mean of per-utterance rates).

Per-utterance WER: mean 45.52%, median 40.00%; 6 perfect, 23 at >=100%; 0 empty hypotheses.

## Examples

| Record | Speaker | Reference | Prediction | WER | CER |
|---|---|---|---|---|---|
| `K04:S08:S08_T01_001.wav` | K04:S08 | halo perkenalkeun nami abdi sabil | halo perkenalkeun nami abdi sabil | 0.00% | 0.00% |
| `K08:S06:S06_T01_010.wav` | K08:S06 | kadang abdi kedah ngabagi waktos sacara taliti supaya teu aya nu katunda sanaos matak capé sakedik sakedik upami aya kamajuan mah rasana leuwih tenang | kadang abdi kedah ngabagi waktos sacara taliti supaya teu aya nu katunda sanaos matak cape sakedik sakedik upami aya kamajuan mah rasana leuwih tenang | 4.17% | 0.67% |
| `K08:S06:S06_T02_005.wav` | K08:S06 | di antara anggota kulawarga saha nu paling caket sareng manéh kunaon | di antara anggota kulawarga saha nu paling caket sareng anjeun ku naon | 27.27% | 8.82% |
| `K04:S08:S08_T03_056.wav` | K04:S08 | smp abdi hayang tetep boga hubungan anu deukeut jeung manéhna | ismpe abdi hayang tetep boga humbungan anu dekeut jeung maneh | 40.00% | 11.48% |
| `K04:S08:S08_T03_021.wav` | K04:S08 | tangtu waé henteu sakabéh masalah | tangtu wae henteu sakabeh maca | 60.00% | 18.18% |
| `K04:S08:S08_T02_008.wav` | K04:S08 | supaya henteu | topayat tern teu bo | 200.00% | 69.23% |

Word alignments (S = substitution, D = deletion, I = insertion):

`K04:S08:S08_T01_001.wav`

```text
REF: halo perkenalkeun nami abdi sabil
HYP: halo perkenalkeun nami abdi sabil
```

`K08:S06:S06_T01_010.wav`

```text
REF: kadang abdi kedah ngabagi waktos sacara taliti supaya teu aya nu katunda sanaos matak capé sakedik sakedik upami aya kamajuan mah rasana leuwih tenang
HYP: kadang abdi kedah ngabagi waktos sacara taliti supaya teu aya nu katunda sanaos matak cape sakedik sakedik upami aya kamajuan mah rasana leuwih tenang
                                                                                           S
```

`K08:S06:S06_T02_005.wav`

```text
REF: di antara anggota kulawarga saha nu paling caket sareng manéh  *  kunaon
HYP: di antara anggota kulawarga saha nu paling caket sareng anjeun ku naon  
                                                             S      I  S
```

`K04:S08:S08_T03_056.wav`

```text
REF: smp   abdi hayang tetep boga hubungan  anu deukeut jeung manéhna
HYP: ismpe abdi hayang tetep boga humbungan anu dekeut  jeung maneh  
     S                            S             S             S
```

`K04:S08:S08_T03_021.wav`

```text
REF: tangtu waé henteu sakabéh masalah
HYP: tangtu wae henteu sakabeh maca   
            S          S       S
```

`K04:S08:S08_T02_008.wav`

```text
REF: supaya  *    henteu * 
HYP: topayat tern teu    bo
     S       I    S      I
```

## Error types

| Error span type | Count |
|---|---|
| near_miss | 697 |
| other | 341 |
| segmentation | 57 |

`segmentation`: only word boundaries differ; `near_miss`: substitution within about one character per three; `other`: different word, deletion, or insertion.

## Most frequent word substitutions

| Reference | Prediction | Count |
|---|---|---|
| téh | teh | 41 |
| ogé | oge | 19 |
| éta | eta | 18 |
| abdi | abi | 17 |
| manéh | anjeun | 12 |
| poé | poe | 11 |
| gawé | gawe | 11 |
| béda | beda | 10 |
| waé | wae | 9 |
| kuliah | kulia | 8 |
| abdi | apdi | 7 |
| keur | ker | 7 |
| manéh | maneh | 6 |
| gaduh | gadu | 6 |
| lamun | namun | 5 |

## Most often misrecognized reference words

(words occurring at least 3 times)

| Word | Occurrences | Errors (S+D) | Error rate | Train count |
|---|---|---|---|---|
| abdi | 137 | 46 | 33.58% | 487 |
| téh | 42 | 42 | 100.00% | 307 |
| ogé | 27 | 27 | 100.00% | 117 |
| kuliah | 34 | 21 | 61.76% | 85 |
| éta | 20 | 20 | 100.00% | 95 |
| manéh | 18 | 18 | 100.00% | 0 |
| keur | 27 | 16 | 59.26% | 84 |
| kadang | 38 | 15 | 39.47% | 50 |
| poé | 14 | 14 | 100.00% | 25 |
| waé | 14 | 14 | 100.00% | 17 |
| gawé | 13 | 13 | 100.00% | 3 |
| ka | 34 | 13 | 38.24% | 192 |
| kulawarga | 20 | 12 | 60.00% | 43 |
| béda | 11 | 11 | 100.00% | 16 |
| ngobrol | 16 | 11 | 68.75% | 47 |

## Deleted and inserted words

| Deleted word | Count |
|---|---|
| ka | 11 |
| di | 9 |
| mun | 6 |
| ti | 5 |
| abdi | 5 |
| kadang | 4 |
| jeung | 4 |
| keur | 4 |
| pas | 4 |
| nu | 4 |

| Inserted word | Count |
|---|---|
| ku | 7 |
| a | 5 |
| ka | 5 |
| ti | 2 |
| di | 2 |
| an | 2 |
| n | 2 |
| kula | 2 |
| eta | 2 |
| olah | 2 |

## Effect of word frequency in the training set

| Train frequency | Ref. tokens | Distinct words | Token error rate (S+D) |
|---|---|---|---|
| unseen in train (0) | 352 | 237 | 50.28% |
| rare (1-2) | 278 | 156 | 39.57% |
| uncommon (3-9) | 575 | 232 | 41.57% |
| common (>=10) | 2409 | 219 | 29.18% |

## Character confusions

| Reference char | Predicted char | Count |
|---|---|---|
| é | e | 322 |
| a | e | 51 |
| u | a | 19 |
| é | u | 17 |
| h | n | 15 |
| e | a | 14 |
| b | p | 13 |
| u | o | 12 |
| o | a | 11 |
| o | e | 8 |
| w | u | 7 |
| é | a | 7 |
| a | o | 7 |
| d | t | 7 |
| é | i | 6 |

## By speaker

| Group | Utts | Speakers | Ref. words | WER | CER | S | D | I |
|---|---|---|---|---|---|---|---|---|
| K04:S08 | 183 | 1 | 1091 | 53.44% | 19.84% | 438 | 98 | 47 |
| K08:S05 | 66 | 1 | 1360 | 30.22% | 6.18% | 347 | 50 | 14 |
| K08:S06 | 62 | 1 | 1163 | 26.83% | 5.68% | 276 | 20 | 16 |

## By source corpus

| Group | Utts | Speakers | Ref. words | WER | CER | S | D | I |
|---|---|---|---|---|---|---|---|---|
| K04 | 183 | 1 | 1091 | 53.44% | 19.84% | 438 | 98 | 47 |
| K08 | 128 | 2 | 2523 | 28.66% | 5.94% | 623 | 70 | 30 |

## By gender

| Group | Utts | Speakers | Ref. words | WER | CER | S | D | I |
|---|---|---|---|---|---|---|---|---|
| m | 249 | 2 | 2451 | 40.55% | 12.42% | 785 | 148 | 61 |
| f | 62 | 1 | 1163 | 26.83% | 5.68% | 276 | 20 | 16 |

## By utterance duration

| Group | Utts | Speakers | Ref. words | WER | CER | S | D | I |
|---|---|---|---|---|---|---|---|---|
| <3 s | 78 | 1 | 338 | 59.17% | 22.55% | 145 | 34 | 21 |
| 3-6 s | 123 | 3 | 952 | 46.22% | 16.22% | 341 | 69 | 30 |
| 6-10 s | 50 | 3 | 900 | 30.11% | 6.40% | 231 | 30 | 10 |
| >=10 s | 60 | 2 | 1424 | 27.74% | 5.57% | 344 | 35 | 16 |

## By native status

| Group | Utts | Speakers | Ref. words | WER | CER | S | D | I |
|---|---|---|---|---|---|---|---|---|
| unknown | 183 | 1 | 1091 | 53.44% | 19.84% | 438 | 98 | 47 |
| native | 128 | 2 | 2523 | 28.66% | 5.94% | 623 | 70 | 30 |

## By annotated events

| Group | Utts | Speakers | Ref. words | WER | CER | S | D | I |
|---|---|---|---|---|---|---|---|---|
| none | 183 | 1 | 1091 | 53.44% | 19.84% | 438 | 98 | 47 |
| unknown | 128 | 2 | 2523 | 28.66% | 5.94% | 623 | 70 | 30 |

## By topic

| Group | Utts | Speakers | Ref. words | WER | CER | S | D | I |
|---|---|---|---|---|---|---|---|---|
| T04 | 21 | 1 | 101 | 63.37% | 21.98% | 48 | 9 | 7 |
| T02 | 62 | 1 | 378 | 56.88% | 22.24% | 158 | 45 | 12 |
| T03 | 60 | 1 | 343 | 51.02% | 18.53% | 136 | 21 | 18 |
| T01 | 40 | 1 | 269 | 47.96% | 17.17% | 96 | 23 | 10 |
| Family | 30 | 2 | 589 | 30.39% | 6.66% | 148 | 21 | 10 |
| Hobby | 23 | 2 | 424 | 29.48% | 5.88% | 108 | 12 | 5 |
| Work_Education | 24 | 2 | 460 | 29.13% | 6.35% | 120 | 9 | 5 |
| Food | 24 | 2 | 480 | 28.12% | 5.34% | 117 | 12 | 6 |
| Daily | 27 | 2 | 570 | 26.32% | 5.40% | 130 | 16 | 4 |

## Caveats

- Groups with few utterances or a single speaker confound the grouping factor with speaker identity.
- Recording quality and environment labels are inconsistent across sources and were mapped to coarse categories.
