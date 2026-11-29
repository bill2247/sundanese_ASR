# Ringkasan eksperimen Speech ASR 5.0

Checkpoint utama MMS-1B dipilih pada epoch ke-21. Pada 311 ujaran uji, arsip Kaggle mencatat WER 39,40% dan CER 21,21%. Evaluasi ulang dengan referensi terkoreksi menghasilkan **WER 26,87% dan CER 7,38%** dari prediksi yang sama. Skor terkoreksi berasal dari 757 substitusi, 55 penghapusan, dan 159 penyisipan kata. [Hasil awal](analysis/training-test/metrics.json) · [Evaluasi akhir](../../../error_analysis/results/mms-1b-refinement/ringkasan_evaluasi.md)

![Galat transkripsi per korpus dan jumlah operasi penyuntingan kata](../../../error_analysis/results/mms-1b-refinement/grafik/05-evaluasi-uji.png)

*Perbandingan galat K04 dan K08 pada referensi terkoreksi. Set uji K04 diwakili satu penutur dan K08 diwakili dua penutur.*

| Eksperimen | Hasil dan sumber |
| --- | --- |
| [E1 · Perbandingan sistem](experiments/e1_perbandingan_model.md) | Pada referensi terkoreksi, model utama mencapai WER 26,87% dan MMS-1B-All dengan adaptor Sunda hasil fine-tuning mencapai 24,49%. |
| [E2 · Laju belajar](experiments/e2_laju_belajar.md) | WER validasi pada epoch ke-12 berkisar antara 50,13% dan 56,30%. Laju `3e-5` menghasilkan WER terendah. |
| [E3 · Ekstraktor konvolusional](experiments/e3_ekstraktor.md) | Pada epoch ke-8, pembaruan ekstraktor menurunkan WER validasi sebesar 0,93 poin persentase. Profil pelatihan penuh memakai ekstraktor beku. |
| [E4 · Jumlah data latih](experiments/e4_jumlah_data.md) | Dari 25% ke 100% data latih, WER uji terkoreksi turun 6,36 poin persentase dan CER turun 1,07 poin persentase pada epoch ke-8. |
| [E5 · Normalisasi transkripsi](experiments/e5_normalisasi_transkripsi.md) | Aturan penilaian yang berbeda menghasilkan rentang 23,16 poin persentase pada WER dan 4,67 pada CER. |
| [E6 · Efisiensi inferensi](experiments/e6_efisiensi_inferensi.md) | Checkpoint MMS-1B epoch ke-21 diukur pada CPU lokal. Median latensi berada pada rentang 27,72 sampai 29,92 detik untuk tiga ujaran. |

Analisis berpasangan, laporan per ujaran, dan grafik dalam arsip Kaggle mencatat hasil dengan versi referensi pada saat run. Rincian evaluasi akhir tersedia dalam [arsip skor terkoreksi](../../../error_analysis/results/mms-1b-refinement/). Perbandingan dibatasi satu pembagian data menurut penutur dan satu seed per konfigurasi.
