# Pengukuran tambahan MMS-300M pada CUDA

Benchmark ini mendokumentasikan MMS-300M hasil fine-tuning pada GPU NVIDIA Tesla T4. Pada 311 ujaran uji dengan ukuran batch 1, median latensi mencapai 0,071 detik dan median RTF 0,017. E6 pada laporan proyek membahas checkpoint akhir MMS-1B pada CPU lokal. [Data benchmark CUDA](results.json) · [Laporan E6](../../../fine_tuning/results/mms-1b-refinement/experiments/e6_efisiensi_inferensi.md)

## Protokol

Pengukuran memakai rekaman sumber pada set uji K04 dan K08. Waktu yang diukur mencakup prapemrosesan sinyal, komputasi model, dan dekode greedy CTC. Pembacaan berkas dikecualikan dari pengukuran latensi. Waktu pemuatan model dicatat terpisah sebesar 0,66 detik. Lingkungan menggunakan PyTorch `2.11.0+cu130` dengan dua utas CPU. Setiap pengukuran memakai tiga kali pemanasan dan lima pengulangan.

RTF adalah waktu pemrosesan dibagi durasi audio. RTF di bawah satu berarti pemrosesan selesai sebelum durasi audio terlampaui pada perangkat yang diuji. Throughput mengukur banyaknya detik audio yang diproses per detik komputasi.

## Latensi dan RTF menurut durasi

| Kelompok audio | Ujaran atau sampel | Rerata durasi (detik) | Median latensi (detik) | Median RTF |
| --- | ---: | ---: | ---: | ---: |
| Kurang dari 3 detik | 78 | 2,40 | 0,042 | 0,019 |
| 3 sampai kurang dari 6 detik | 123 | 4,06 | 0,069 | 0,017 |
| 6 sampai kurang dari 10 detik | 50 | 8,29 | 0,141 | 0,016 |
| 10 detik atau lebih | 60 | 11,55 | 0,167 | 0,015 |
| **Seluruh ujaran uji** | **311** | **5,77** | **0,071** | **0,017** |
| Audio gabungan 30 detik | 5 | 30,00 | 0,476 | 0,016 |
| Audio gabungan 60 detik | 5 | 60,00 | 1,131 | 0,019 |

![Grafik sebar faktor waktu nyata terhadap durasi untuk ujaran uji dan audio gabungan](rtf_vs_duration.png)

*Gambar 1. Titik audio gabungan 30 dan 60 detik berada di luar rentang durasi ujaran uji.*

Ujaran yang lebih panjang dalam set uji membutuhkan waktu lebih lama, tetapi waktu komputasi per detik audio menurun pada median kelompok. Audio gabungan 30 dan 60 detik dipakai untuk mengukur waktu pemrosesan sinyal yang lebih panjang.

## Throughput menurut ukuran batch

Setiap kondisi memproses 40 ujaran yang sama dengan total durasi 206,44 detik.

| Ukuran batch | Median waktu total (detik) | Ujaran per detik | Detik audio per detik komputasi | RTF |
| ---: | ---: | ---: | ---: | ---: |
| 1 | 3,52 | 11,38 | **58,7** | 0,017 |
| 2 | 4,12 | 9,71 | 50,1 | 0,020 |
| 4 | 4,23 | 9,45 | 48,8 | 0,021 |
| 8 | 4,82 | 8,30 | 42,8 | 0,023 |

![Throughput MMS-300M pada ukuran batch 1, 2, 4, dan 8 pada 40 ujaran yang sama](throughput_vs_batch_size.png)

*Gambar 2. Pada 40 ujaran ini, batch berukuran 1 memproses audio terbanyak per detik.*

Throughput turun ketika ukuran batch meningkat dari 1 ke 8. Ujaran dalam satu batch memiliki durasi berbeda dan padding menambah panjang input yang diproses. Pengaruh pengelompokan ujaran berdasarkan durasi belum diukur tersendiri.
