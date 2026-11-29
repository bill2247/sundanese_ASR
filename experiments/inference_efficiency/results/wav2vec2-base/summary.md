# Pengukuran tambahan wav2vec2-base pada CPU

Pengukuran ini menggunakan checkpoint lokal dan protokol di bawah. Laporan E6 berfokus pada checkpoint akhir MMS-1B yang diukur pada tiga ujaran di CPU lokal. [Laporan E6](../../../fine_tuning/results/mms-1b-refinement/experiments/e6_efisiensi_inferensi.md)

Checkpoint `experiments/fine_tuning/runs/full/smoke/best` pada perangkat lokal dengan CPU dan 8 thread PyTorch. Setiap pengukuran memakai tiga kali pemanasan dan lima pengulangan. Waktu pemuatan model adalah 0,04 detik.

## Latensi dan RTF menurut durasi (ukuran batch 1)

| Kelompok | Ujaran | Rerata durasi (s) | Median latensi (s) | Median RTF | RTF rerata ± std | Throughput (s audio/s) |
| --- | --- | --- | --- | --- | --- | --- |
| <3 s | 78 | 2.40 | 0.193 | 0.078 | 0.079 ± 0.006 | 12.7 |
| 3-6 s | 123 | 4.06 | 0.285 | 0.073 | 0.074 ± 0.006 | 13.5 |
| 6-10 s | 50 | 8.29 | 0.586 | 0.069 | 0.074 ± 0.012 | 13.5 |
| >=10 s | 60 | 11.55 | 0.820 | 0.070 | 0.072 ± 0.005 | 14.0 |
| Audio gabungan 30 s | 5 | 30.00 | 2.479 | 0.083 | 0.084 ± 0.008 | 11.9 |
| Audio gabungan 60 s | 5 | 60.00 | 5.442 | 0.091 | 0.091 ± 0.002 | 11.0 |
| Seluruh ujaran uji | 311 | 5.77 | 0.308 | 0.073 | 0.075 ± 0.008 | 13.6 |

## Throughput menurut ukuran batch

| Ukuran batch | Ujaran | Total (s) | Ujaran/s | Throughput (s audio/s) | RTF |
| --- | --- | --- | --- | --- | --- |
| 1 | 40 | 17.96 ± 1.47 | 2.23 | 11.5 | 0.087 |
| 2 | 40 | 20.21 ± 0.71 | 1.98 | 10.2 | 0.098 |
| 4 | 40 | 22.03 ± 0.59 | 1.82 | 9.4 | 0.107 |
| 8 | 40 | 25.37 ± 2.66 | 1.58 | 8.1 | 0.123 |

## Pengaruh bobot checkpoint

| Checkpoint | Ujaran | Total (s) | RTF |
| --- | --- | --- | --- |
| `experiments/fine_tuning/runs/full/smoke/best` | 20 | 4.25 | 0.067 |
| `experiments/fine_tuning/runs/overfit/best` | 20 | 4.21 | 0.066 |

![RTF berdasarkan durasi audio](rtf_vs_duration.png)

![Throughput berdasarkan ukuran batch](throughput_vs_batch_size.png)

[Data pengukuran](results.json)
