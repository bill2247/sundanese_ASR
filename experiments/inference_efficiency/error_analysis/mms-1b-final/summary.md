# Analisis tambahan jalur inferensi MMS-1B hasil fine-tuning

Checkpoint `experiments/fine_tuning/runs/kaggle-mms-1b/best`, normalisasi `default`, dan dekode greedy CTC. Halaman ini mencatat uji audio gabungan dan konsistensi jalur inferensi pada subset 40 ujaran. [Evaluasi akhir pada 311 ujaran](../../../error_analysis/results/mms-1b-refinement/ringkasan_evaluasi.md)

## Audio panjang

Ujaran uji digabung dengan jeda 0,3 detik. WER dan CER audio gabungan dibandingkan dengan skor untuk ujaran yang sama apabila ditranskripsikan satu per satu.

| Target | Sampel | Rerata durasi (s) | Ujaran | WER gabungan | WER per ujaran | CER gabungan | CER per ujaran |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 30 s | 5 | 33.6 | 29 | 31.8% | 28.4% | 7.1% | 6.9% |
| 60 s | 5 | 64.9 | 50 | 23.6% | 20.0% | 5.0% | 4.7% |

Contoh dengan selisih WER terbesar (30 s #4), 300 karakter pertama:

```text
REF   : imah jeung loba kenangan ti mangsa pikeun abdi kulawarga henteu kudu salawasna ayeuna abdi kuliah di teknik informatika bari gawé ogé dina widang nu sarua ti mimiti nyobaan ngulik komputer jeung ngoding karasana cukup cocok sanajan ayeuna abdi kuliah di bandung nu paling matak bungah téh mun hasil d
LONG  : imah jeung goga kenangan ti mangsakpikeun abdi kaluwarga enteu kuduh salawanayeuna abdi kuliha di teknik informatika bari gowe ogé dina widang nu sarua ti mimiti nyobaan ngulih komputer jeung ngoding karasana cukup cocokuna sanajaun ayeuna abdi kuliadi bandunnu paling matak bungah téh mun hasil disa
SINGLE: i mah jeung loba kenangan ti mangsek na pikeun abdi kaluwargas henteu kuduh salawan ayeuna abdi kuliha di teknik informatika bari gowé ogé dina widang nu sarua ti mimiti nyobaan ngulih komputer jeung ngoding karasana cukup cocok ena sanajean ayeuna abdi kulia di bandu nu paling matak bungah téh mun 
```

## Konsistensi jalur inferensi

| Kondisi | Ujaran | Teks identik dengan kondisi acuan | WER | CER |
| --- | --- | --- | --- | --- |
| Audio hasil prapemrosesan, ukuran batch 1 | 40 | - | 28.5% | 7.4% |
| Audio hasil prapemrosesan, ukuran batch 8 | 40 | 40 | 28.5% | 7.4% |
| Audio sumber dengan prapemrosesan lengkap, ukuran batch 1 | 40 | 40 | 28.5% | 7.4% |

[Data analisis](results.json)
