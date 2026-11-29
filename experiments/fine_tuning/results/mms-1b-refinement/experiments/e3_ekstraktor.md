# E3 · Strategi ekstraktor konvolusional

E3 mengukur perubahan galat validasi ketika parameter ekstraktor konvolusional MMS-1B ikut diperbarui. Kedua kondisi memakai 750 ujaran latih, 354 ujaran validasi, kosakata yang sama, dan seed 42. Skor diambil pada epoch ke-8. Profil yang terpilih untuk pelatihan penuh memakai ekstraktor beku.

## Rancangan

| Komponen | Pengaturan |
| --- | --- |
| Bobot awal | `facebook/mms-1b` |
| Pembaruan Transformer | 16 blok teratas |
| Laju belajar backbone | `3e-5` |
| Kepala CTC | Dua epoch awal dengan laju `1e-3`, lalu `3e-4` saat fine-tuning |
| Akumulasi gradien | Empat langkah dengan ukuran batch 1 |
| Jadwal fine-tuning | Pemanasan 5%, lalu laju tetap |

## Hasil validasi

| Kondisi ekstraktor | Parameter ekstraktor yang dilatih | Loss validasi | WER | CER |
| --- | ---: | ---: | ---: | ---: |
| Beku | 0 | 0,8967 | 52,39% | 16,27% |
| Diperbarui | 4.210.176 | 0,9164 | **51,47%** | **15,72%** |

![Perbandingan laju belajar dan strategi ekstraktor. Panel kanan memuat hasil E3](../../../../error_analysis/results/mms-1b-refinement/grafik/laju-belajar-dan-ekstraktor.png)

*Gambar 1. Panel kanan membandingkan WER dan CER kondisi ekstraktor beku dan diperbarui.*

Pembaruan ekstraktor menurunkan WER sebesar 0,93 poin persentase dan CER sebesar 0,55 poin persentase berdasarkan nilai sebelum pembulatan. Loss validasi naik dari 0,8967 menjadi 0,9164. Temuan ini berlaku untuk konfigurasi 16 blok dan satu titik evaluasi pada epoch ke-8.

Model utama menggunakan ekstraktor beku karena seleksi bertahap memilih profil `head-short`, yang memakai 24 blok teratas dan satu epoch khusus kepala CTC. E3 memberikan hasil perbandingan terkontrol untuk ekstraktor, sedangkan seleksi profil menentukan konfigurasi pelatihan penuh. [Metrik E3](e2_e3.json) · [Seleksi profil](../tuning/selection.json) · [Konfigurasi model utama](../training/run.json)
