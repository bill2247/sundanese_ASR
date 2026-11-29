# Analisis tambahan jalur inferensi MMS-1B-All dengan adaptor Sunda bawaan

Checkpoint `experiments/fine_tuning/runs/benchmark/mms-1b-all-sun/best`, normalisasi `default`, dan dekode greedy CTC. Halaman ini mencatat uji audio gabungan dan konsistensi jalur inferensi pada subset 40 ujaran. [Evaluasi akhir pada 311 ujaran](../../../error_analysis/results/mms-1b-refinement/ringkasan_evaluasi.md)

## Audio panjang

Ujaran uji digabung dengan jeda 0,3 detik. WER dan CER audio gabungan dibandingkan dengan skor untuk ujaran yang sama apabila ditranskripsikan satu per satu.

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

## Konsistensi jalur inferensi

| Kondisi | Ujaran | Teks identik dengan kondisi acuan | WER | CER |
| --- | --- | --- | --- | --- |
| Audio hasil prapemrosesan, ukuran batch 1 | 40 | - | 34.9% | 10.6% |
| Audio hasil prapemrosesan, ukuran batch 8 | 40 | 40 | 34.9% | 10.6% |
| Audio sumber dengan prapemrosesan lengkap, ukuran batch 1 | 40 | 38 | 34.7% | 10.6% |

[Data analisis](results.json)
