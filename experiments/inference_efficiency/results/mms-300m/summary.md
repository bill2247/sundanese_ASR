# Pengukuran tambahan MMS-300M pada CPU

Pengukuran ini menggunakan checkpoint lokal dan protokol di bawah. Laporan E6 berfokus pada checkpoint akhir MMS-1B yang diukur pada tiga ujaran di CPU lokal. [Laporan E6](../../../fine_tuning/results/mms-1b-refinement/experiments/e6_efisiensi_inferensi.md)

Checkpoint `experiments/fine_tuning/runs/benchmark/mms-300m/best` pada AMD Ryzen 7 8840HS w/ Radeon 780M Graphics (cpu, 8 thread PyTorch, torch 2.7.1+cpu, Windows-10-10.0.26100-SP0). Setiap pengukuran memakai tiga kali pemanasan dan lima pengulangan. Waktu pemuatan model adalah 0.48 detik.

## Latensi dan RTF menurut durasi (ukuran batch 1)

| Kelompok | Ujaran | Rerata durasi (s) | Median latensi (s) | Median RTF | RTF rerata ± std | Throughput (s audio/s) | WER | CER |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| <3 s | 78 | 2.40 | 0.583 | 0.230 | 0.240 ± 0.046 | 4.2 | 110.1% | 193.3% |
| 3-6 s | 123 | 4.06 | 0.825 | 0.199 | 0.204 ± 0.036 | 5.0 | 101.5% | 180.5% |
| 6-10 s | 50 | 8.29 | 1.410 | 0.167 | 0.168 ± 0.005 | 6.0 | 100.1% | 141.3% |
| >=10 s | 60 | 11.55 | 1.920 | 0.167 | 0.167 ± 0.004 | 6.0 | 100.0% | 154.5% |
| Audio gabungan 30 s | 5 | 30.00 | 5.435 | 0.181 | 0.182 ± 0.002 | 5.5 | n/a | n/a |
| Audio gabungan 60 s | 5 | 60.00 | 12.687 | 0.211 | 0.206 ± 0.011 | 4.9 | n/a | n/a |
| Seluruh ujaran uji | 311 | 5.77 | 0.870 | 0.186 | 0.200 ± 0.043 | 5.4 | 101.4% | 161.8% |

WER dan CER dihitung dari prediksi sesi ini dengan normalisasi `default`. Audio gabungan dibuat untuk pengukuran waktu dan tidak mempunyai transkripsi referensi.

## Throughput menurut ukuran batch

| Ukuran batch | Ujaran | Total (s) | Ujaran/s | Throughput (s audio/s) | RTF |
| --- | --- | --- | --- | --- | --- |
| 1 | 40 | 36.01 ± 1.73 | 1.11 | 5.7 | 0.174 |
| 2 | 40 | 44.73 ± 0.73 | 0.89 | 4.6 | 0.217 |
| 4 | 40 | 53.96 ± 0.95 | 0.74 | 3.8 | 0.261 |
| 8 | 40 | 66.80 ± 1.42 | 0.60 | 3.1 | 0.324 |

![RTF berdasarkan durasi audio](rtf_vs_duration.png)

![Throughput berdasarkan ukuran batch](throughput_vs_batch_size.png)

[Data pengukuran](results.json)
