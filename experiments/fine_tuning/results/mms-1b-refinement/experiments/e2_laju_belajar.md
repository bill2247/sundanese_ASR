# E2 · Laju belajar backbone

E2 membandingkan tiga laju belajar backbone MMS-1B pada epoch ke-12. Pelatihan memakai 750 ujaran latih, 354 ujaran validasi, dan seed 42 pada setiap kondisi. Kosakata CTC dan pembagian data juga sama. Koreksi referensi hanya diterapkan pada set uji, sehingga skor validasi E2 berasal dari run asli.

## Rancangan

| Komponen | Pengaturan |
| --- | --- |
| Bobot awal | `facebook/mms-1b` |
| Pembaruan Transformer | 16 blok teratas |
| Ekstraktor konvolusional | Beku |
| Kepala CTC | Dua epoch awal dengan laju `1e-3`, lalu `3e-4` saat fine-tuning |
| Laju belajar backbone | `1e-5`, `3e-5`, `1e-4` |
| Akumulasi gradien | Empat langkah dengan ukuran batch 1 |
| Jadwal fine-tuning | Pemanasan 5%, lalu laju tetap |

## Hasil validasi

| Laju belajar backbone | Loss validasi | WER | CER |
| ---: | ---: | ---: | ---: |
| `1e-5` | 0,9345 | 56,30% | 16,76% |
| `3e-5` | 1,1100 | **50,13%** | 15,60% |
| `1e-4` | 1,0821 | 50,31% | **15,23%** |

![WER dan CER validasi untuk tiga laju backbone pada epoch ke-12 dan dua strategi ekstraktor pada epoch ke-8](../../../../error_analysis/results/mms-1b-refinement/grafik/laju-belajar-dan-ekstraktor.png)

*Gambar 1. Panel kiri menampilkan hasil E2. Panel kanan menampilkan perbandingan E3 pada epoch ke-8.*

Laju `3e-5` menghasilkan WER terendah. Laju `1e-4` menghasilkan CER terendah, dengan WER 0,18 poin persentase lebih tinggi. Perbedaan urutan berdasarkan WER, CER, dan loss menunjukkan bahwa ketiga ukuran memberi informasi berbeda pada titik validasi ini.

Model utama juga memakai laju backbone `3e-5` melalui profil `head-short` yang terpilih dalam seleksi bertahap. Profil tersebut memperbarui 24 blok teratas, melatih kepala CTC selama satu epoch awal, dan memakai laju kepala CTC `1e-4` saat fine-tuning. Checkpoint akhir dipilih melalui validasi pelatihan penuh. [Metrik E2](e2_e3.json) · [Seleksi profil](../tuning/selection.json) · [Konfigurasi model utama](../training/run.json)
