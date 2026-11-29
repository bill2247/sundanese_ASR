# Hasil E6: efisiensi inference

Checkpoint `experiments/fine_tuning/runs/benchmark/mms-300m/best` pada AMD Ryzen 7 8840HS w/ Radeon 780M Graphics (cpu, 8 thread PyTorch, torch 2.7.1+cpu, Windows-10-10.0.26100-SP0). Warm-up 3 kali, 5 pengulangan per pengukuran. Waktu memuat model: 0.48 detik.

## Latensi dan RTF per durasi (batch size 1)

| Kelompok | Ujaran | Rerata durasi (s) | Median latensi (s) | Median RTF | RTF rerata ± std | Throughput (s audio/s) | WER | CER |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| <3 s | 78 | 2.40 | 0.583 | 0.230 | 0.240 ± 0.046 | 4.2 | 110.1% | 193.3% |
| 3-6 s | 123 | 4.06 | 0.825 | 0.199 | 0.204 ± 0.036 | 5.0 | 101.5% | 180.5% |
| 6-10 s | 50 | 8.29 | 1.410 | 0.167 | 0.168 ± 0.005 | 6.0 | 100.1% | 141.3% |
| >=10 s | 60 | 11.55 | 1.920 | 0.167 | 0.167 ± 0.004 | 6.0 | 100.0% | 154.5% |
| synthetic 30 s | 5 | 30.00 | 5.435 | 0.181 | 0.182 ± 0.002 | 5.5 | n/a | n/a |
| synthetic 60 s | 5 | 60.00 | 12.687 | 0.211 | 0.206 ± 0.011 | 4.9 | n/a | n/a |
| all real | 311 | 5.77 | 0.870 | 0.186 | 0.200 ± 0.043 | 5.4 | 101.4% | 161.8% |

WER dan CER dihitung dari transkripsi yang dihasilkan saat pengukuran, dengan normalisasi `default` seperti `src.evaluation.evaluate`. Audio sintetis dipotong di tengah ujaran sehingga tidak memiliki referensi.

## Throughput per batch size

| Batch size | Ujaran | Total (s) | Ujaran/s | Throughput (s audio/s) | RTF |
| --- | --- | --- | --- | --- | --- |
| 1 | 40 | 36.01 ± 1.73 | 1.11 | 5.7 | 0.174 |
| 2 | 40 | 44.73 ± 0.73 | 0.89 | 4.6 | 0.217 |
| 4 | 40 | 53.96 ± 0.95 | 0.74 | 3.8 | 0.261 |
| 8 | 40 | 66.80 ± 1.42 | 0.60 | 3.1 | 0.324 |
