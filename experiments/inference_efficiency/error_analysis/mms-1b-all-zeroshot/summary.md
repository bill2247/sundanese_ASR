# Error analysis inference

Checkpoint `experiments/fine_tuning/runs/benchmark/mms-1b-all-sun/best`, normalisasi `default`, decoding greedy CTC (argmax per frame, collapse repeats, drop blank).

## Audio panjang

Ujaran test digabung dengan jeda 0.3 detik. WER gabungan dibandingkan dengan WER ujaran yang sama bila ditranskripsi satu per satu.

| Target | Sampel | Rerata durasi (s) | Ujaran | WER gabungan | WER per ujaran | CER gabungan | CER per ujaran |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 30 s | 5 | 33.6 | 29 | 37.7% | 34.3% | 12.1% | 10.4% |
| 60 s | 5 | 64.9 | 50 | 38.7% | 28.0% | 11.2% | 7.1% |

Contoh dengan selisih WER terbesar (60 s #0), 300 karakter pertama:

```text
REF   : sanajan ayeuna geus leuwih sibuk kaulinan tetep jadi cara abdi reureuh asal waktuna teu ngaganggu tanggung jawab nu ngajadikeun betah téh sabab sok aya hal anyar nu bisa dipelajari mimiti mah loba nu teu kaharti tapi pas programna hasil jalan aya rasa puas sorangan abdi mah hayang bisa leuwih sering
LONG  : sanajan ayeuna geus lewih sibuk kaulinan tetep jadi cara abdi reureuh asal waktuna teu ngaganggu tangging jawab nu ngajadikeun betah teh sabab sok aya hal anyar nu bisa diplajari mimiti mah loba nu teu kaharti tapi pas programna hasil jalan aya rasa pua sorangan abdi mah ayang bisa leuwih sering nyi
SINGLE: sanajan ayeuna geus leuwih sibuk kaulinan tetep jadi cara abdi reureuh asal waktuna teu ngaganggu tanjawab nu ngajadikeun betah teh sabab sok aya hal anyar nu bisa diplajari mimiti mah loba nu teu kaharti tapi pas programna hasil jalan aya rasa pua sorangan abdi mah hayang bisa leuwih sering nyiepke
```

## Konsistensi jalur inference

| Kondisi | Ujaran | Teks identik dengan baseline | WER | CER |
| --- | --- | --- | --- | --- |
| preprocessed audio, batch size 1 | - | - | 34.9% | 10.6% |
| preprocessed audio, batch size 8 | 40 | 40 | 34.9% | 10.6% |
| raw audio with full preprocessing, batch size 1 | 40 | 38 | 34.7% | 10.6% |
