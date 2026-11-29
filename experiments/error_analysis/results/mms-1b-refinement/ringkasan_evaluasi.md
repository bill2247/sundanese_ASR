# Evaluasi akhir pengenalan ucapan bahasa Sunda

Checkpoint MMS-1B epoch ke-21 menghasilkan **WER 26,87% dan CER 7,38%** pada 311 ujaran dari tiga penutur uji K04 dan K08. Semua skor utama pada halaman ini memakai referensi uji yang telah dikoreksi dan normalisasi `default`. [Notebook evaluasi akhir](../../../../notebooks/asr_evaluasi_final_executed.ipynb) · [Metrik model utama](analisis/model_utama/utama-test/metrics.json)

## Koreksi referensi uji

Sebanyak 157 transkripsi K04:S08 diselaraskan kembali dengan rekaman yang sesuai. Penghitungan ulang memasangkan prediksi tersimpan dengan referensi berdasarkan ID rekaman. Hasil awal dan hasil terkoreksi memakai keluaran dari checkpoint yang sama. [Daftar koreksi](../../../../data/curation/s08_realignment.csv) · [Notebook penghitungan ulang](../../../../notebooks/asr_rescore_5_0_executed.ipynb)

| Referensi uji | WER | CER | Substitusi kata | Penghapusan kata | Penyisipan kata |
| --- | ---: | ---: | ---: | ---: | ---: |
| Sebelum koreksi | 39,40% | 21,21% | 1.033 | 165 | 238 |
| Setelah koreksi | **26,87%** | **7,38%** | **757** | **55** | **159** |

![WER dan CER model utama sebelum dan sesudah koreksi referensi uji](grafik/koreksi-referensi-uji.png)

*Gambar 1. Koreksi referensi menurunkan WER sebesar 12,53 poin persentase dan CER sebesar 13,83 poin persentase pada prediksi yang sama.*

## Distribusi kesalahan

WER dan CER dihitung dari total operasi substitusi, penghapusan, dan penyisipan, dibagi jumlah kata atau karakter referensi. WER model utama berasal dari 971 operasi pada 3.614 kata. CER berasal dari 1.667 operasi pada 22.579 karakter. Penyisipan dapat membuat WER suatu ujaran melampaui 100%.

| Bagian uji | Ujaran | Kata referensi | WER | CER |
| --- | ---: | ---: | ---: | ---: |
| K04:S08 | 183 | 1.091 | 45,46% | 15,10% |
| K08:S05 | 66 | 1.360 | 18,82% | 3,83% |
| K08:S06 | 62 | 1.163 | 18,83% | 4,14% |
| K08, gabungan | 128 | 2.523 | 18,83% | 3,98% |

| Durasi | Ujaran | WER | CER |
| --- | ---: | ---: | ---: |
| Kurang dari 3 detik | 78 | 48,22% | 15,69% |
| 3 sampai kurang dari 6 detik | 123 | 38,87% | 12,86% |
| 6 sampai kurang dari 10 detik | 50 | 19,33% | 4,25% |
| 10 detik atau lebih | 60 | 18,54% | 3,68% |

Pola durasi berlaku untuk komposisi set uji ini. K04 hanya diwakili S08, sehingga perbedaan antarkorpus juga mencakup perbedaan penutur dan kondisi rekaman. Pada pengelompokan menurut frekuensi, tingkat substitusi dan penghapusan mencapai 53,12% untuk kata yang tidak muncul pada set latih dan 14,36% untuk kata yang muncul sedikitnya sepuluh kali. [Analisis kesalahan](analisis/model_utama/utama-test/error_analysis.json)

![WER dan CER per korpus serta jumlah substitusi, penghapusan, dan penyisipan kata](grafik/05-evaluasi-uji.png)

*Gambar 2. Evaluasi checkpoint utama pada 311 ujaran uji.*

| Contoh uji | Referensi terkoreksi | Prediksi | WER |
| --- | --- | --- | ---: |
| K04:S08, sekitar median korpus | jeung rasana ngeunah lamun dihijikeun jeung bumbu | itanggang jeung rasana ngeunahh lamun dihijikeun jeung pempu | 42,86% |
| K04:S08, WER tertinggi | supaya henteu | p aya ngenteu bu | 200,00% |

Contoh K08 dan ID rekaman tersedia dalam [keluaran notebook evaluasi](../../../../notebooks/asr_evaluasi_final_executed.ipynb) dan [data contoh uji](contoh_uji.json).

## Hasil eksperimen

| Eksperimen | Protokol dan hasil utama |
| --- | --- |
| [E1 · Perbandingan sistem](../../../fine_tuning/results/mms-1b-refinement/experiments/e1_perbandingan_model.md) | Empat sistem dinilai pada 311 ujaran. MMS-1B utama mencapai 26,87% WER dan 7,38% CER. MMS-1B-All dengan adaptor Sunda hasil adaptasi mencapai 24,49% dan 6,51%. |
| [E2 · Laju belajar](../../../fine_tuning/results/mms-1b-refinement/experiments/e2_laju_belajar.md) | Pada validasi epoch ke-12, laju backbone `3e-5` memberi WER terendah, 50,13%. |
| [E3 · Ekstraktor konvolusional](../../../fine_tuning/results/mms-1b-refinement/experiments/e3_ekstraktor.md) | Pada validasi epoch ke-8, pembaruan ekstraktor menurunkan WER dari 52,39% menjadi 51,47%. Model utama memakai ekstraktor beku sesuai hasil seleksi profil pelatihan. |
| [E4 · Jumlah data latih](../../../fine_tuning/results/mms-1b-refinement/experiments/e4_jumlah_data.md) | Pada epoch ke-8, WER uji terkoreksi mencapai 36,36%, 31,35%, dan 29,99% pada 25%, 50%, dan 100% data latih. |
| [E5 · Normalisasi transkripsi](../../../fine_tuning/results/mms-1b-refinement/experiments/e5_normalisasi_transkripsi.md) | Pada prediksi yang sama, WER terkoreksi berkisar antara 24,79% dan 47,95% menurut aturan penilaian. Skor utama menggunakan `default` dengan WER 26,87%. |
| [E6 · Efisiensi inferensi](../../../fine_tuning/results/mms-1b-refinement/experiments/e6_efisiensi_inferensi.md) | Checkpoint MMS-1B epoch ke-21 mencatat median latensi 27,72 sampai 29,92 detik per ujaran pada tiga contoh uji di CPU lokal. |

Pada pemeriksaan tambahan dengan checkpoint utama yang sama, audio yang hanya dikonversi ke mono 16 kHz menghasilkan WER 27,06% dan CER 7,41%. Prapemrosesan proyek menghasilkan WER 26,87% dan CER 7,38%. [Grafik prapemrosesan audio](grafik/normalisasi-audio.png) · [Metrik pembanding](analisis/tambahan/normalisasi_audio-test/metrics.json)

## Artefak dan reproduksi

- [Notebook evaluasi akhir](../../../../notebooks/asr_evaluasi_final_executed.ipynb) memuat skor terkoreksi, grafik, dan contoh ujaran. [Notebook penghitungan ulang](../../../../notebooks/asr_rescore_5_0_executed.ipynb) juga memuat tabel perbandingan sebelum dan sesudah koreksi. Sel audio dapat dihasilkan kembali dengan menyediakan arsip korpus saat menjalankan notebook.
- [Hasil evaluasi JSON](hasil_evaluasi.json) memuat skor E1 sampai E5. [Direktori analisis](analisis/) memuat laporan terperinci, metrik, dan data per ujaran. [Direktori grafik](grafik/) memuat gambar PNG dan SVG.
- [Panduan reproduksi](../../../../README.md#hasil-eksperimen) memuat perintah untuk menghitung ulang metrik dari prediksi dan manifest di repositori.
