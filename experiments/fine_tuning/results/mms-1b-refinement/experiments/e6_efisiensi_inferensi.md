# E6 · Efisiensi inferensi MMS-300M pada CUDA

MMS-300M hasil fine-tuning mencatat **median latensi 0,071 detik** dan **median real-time factor (RTF) 0,017** pada 311 ujaran uji, dengan ukuran batch 1, pada GPU NVIDIA Tesla T4. E6 mengukur waktu inferensi MMS-300M. Evaluasi akurasi MMS-1B dibahas pada E1 dan ringkasan evaluasi akhir. [Data benchmark CUDA](../../../../inference_efficiency/results/mms-300m-cuda/results.json)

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

![Grafik sebar faktor waktu nyata terhadap durasi untuk ujaran uji dan audio gabungan](../../../../inference_efficiency/results/mms-300m-cuda/rtf_vs_duration.png)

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

![Throughput MMS-300M pada ukuran batch 1, 2, 4, dan 8 pada 40 ujaran yang sama](../../../../inference_efficiency/results/mms-300m-cuda/throughput_vs_batch_size.png)

*Gambar 2. Pada 40 ujaran ini, batch berukuran 1 memproses audio terbanyak per detik.*

Throughput turun ketika ukuran batch meningkat dari 1 ke 8. Ujaran dalam satu batch memiliki durasi berbeda dan padding menambah panjang input yang diproses. Pengaruh pengelompokan ujaran berdasarkan durasi belum diukur tersendiri.

## Pengukuran pelengkap

Repositori juga memuat benchmark lokal dengan perangkat, checkpoint, atau jumlah pengulangan yang berbeda. Skor transkripsi dalam artefak CPU berasal dari prediksi pada sesi benchmark masing-masing. [MMS-300M pada CPU](../../../../inference_efficiency/results/mms-300m/summary.md) · [MMS-1B-All pada CPU](../../../../inference_efficiency/results/mms-1b-all/summary.md) · [Tiga contoh MMS-1B pada CPU](../../../../inference_efficiency/results/mms-1b-cpu.json)
