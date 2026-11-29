# Pengukuran tambahan MMS-1B-All dengan adaptor Sunda pada CPU

Pengukuran ini menggunakan checkpoint lokal dan protokol di bawah. Laporan E6 berfokus pada checkpoint akhir MMS-1B yang diukur pada tiga ujaran di CPU lokal. [Laporan E6](../../../fine_tuning/results/mms-1b-refinement/experiments/e6_efisiensi_inferensi.md)

Checkpoint `experiments/fine_tuning/runs/benchmark/mms-1b-all-sun/best` pada AMD Ryzen 7 8840HS w/ Radeon 780M Graphics (cpu, 8 thread PyTorch, torch 2.7.1+cpu, Windows-10-10.0.26100-SP0). Setiap pengukuran memakai tiga kali pemanasan dan satu pengulangan. Waktu pemuatan model adalah 0.56 detik.

## Latensi dan RTF menurut durasi (ukuran batch 1)

| Kelompok | Ujaran | Rerata durasi (s) | Median latensi (s) | Median RTF | RTF rerata ± std | Throughput (s audio/s) | WER | CER |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| <3 s | 78 | 2.40 | 1.071 | 0.434 | 0.446 ± 0.040 | 2.3 | 59.2% | 22.4% |
| 3-6 s | 123 | 4.06 | 1.584 | 0.399 | 0.404 ± 0.021 | 2.5 | 46.1% | 16.1% |
| 6-10 s | 50 | 8.29 | 3.291 | 0.389 | 0.392 ± 0.012 | 2.6 | 30.0% | 6.4% |
| >=10 s | 60 | 11.55 | 4.426 | 0.390 | 0.390 ± 0.011 | 2.6 | 27.7% | 5.6% |
| Audio gabungan 30 s | 3 | 30.00 | 12.185 | 0.406 | 0.408 ± 0.005 | 2.5 | n/a | n/a |
| Audio gabungan 60 s | 3 | 60.00 | 26.270 | 0.438 | 0.440 ± 0.005 | 2.3 | n/a | n/a |
| Seluruh ujaran uji | 311 | 5.77 | 1.700 | 0.400 | 0.410 ± 0.033 | 2.5 | 36.1% | 10.1% |

WER dan CER dihitung dari prediksi sesi ini dengan normalisasi `default`. Audio gabungan dibuat untuk pengukuran waktu dan tidak mempunyai transkripsi referensi.

## Throughput menurut ukuran batch

| Ukuran batch | Ujaran | Total (s) | Ujaran/s | Throughput (s audio/s) | RTF |
| --- | --- | --- | --- | --- | --- |
| 1 | 20 | 42.38 ± 0.00 | 0.47 | 2.5 | 0.393 |
| 2 | 20 | 51.15 ± 0.00 | 0.39 | 2.1 | 0.474 |
| 4 | 20 | 58.07 ± 0.00 | 0.34 | 1.9 | 0.538 |

![RTF berdasarkan durasi audio](rtf_vs_duration.png)

![Throughput berdasarkan ukuran batch](throughput_vs_batch_size.png)

[Data pengukuran](results.json)
