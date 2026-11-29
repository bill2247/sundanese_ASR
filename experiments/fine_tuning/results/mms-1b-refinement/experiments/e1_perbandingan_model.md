# E1 · Perbandingan sistem pengenalan ucapan

E1 membandingkan checkpoint akhir MMS-1B dengan tiga sistem pada 311 ujaran uji dari korpus K04 dan K08. Evaluator memasangkan prediksi dan referensi terkoreksi berdasarkan ID rekaman, menerapkan normalisasi `default`, lalu menghitung tingkat kesalahan kata (WER) dan karakter (CER). Setiap sistem menggunakan konfigurasi pelatihannya sendiri.

| Sistem | WER | CER |
| --- | ---: | ---: |
| **MMS-1B, model akhir proyek (epoch ke-21)** | **26,87%** | **7,38%** |
| MMS-1B-All dengan adaptor Sunda bawaan, zero-shot | 36,14% | 10,20% |
| MMS-300M hasil fine-tuning | 35,03% | 10,06% |
| MMS-1B-All dengan adaptor Sunda hasil fine-tuning | 24,49% | 6,51% |

![Perbandingan WER dan CER empat sistem pada referensi uji terkoreksi](../../../../error_analysis/results/mms-1b-refinement/grafik/07-perbandingan-model.png)

*Gambar 1. Warna menandai checkpoint MMS-1B yang digunakan pada laporan proyek. Sistem pembanding ditampilkan dalam abu-abu.*

Model utama memakai checkpoint epoch ke-21 yang dipilih melalui validasi. WER-nya 9,27 poin persentase lebih rendah daripada sistem zero-shot dengan adaptor Sunda bawaan. MMS-1B-All yang diadaptasi lebih lanjut menghasilkan skor terendah pada tabel ini. Hasil tersebut membandingkan sistem secara keseluruhan. Bobot awal, bagian model yang dilatih, dan anggaran pelatihan berbeda antarsistem.

Prediksi model utama dan sistem zero-shot berasal dari evaluasi Speech ASR 5.0. Skor MMS-300M dan MMS-1B-All yang diadaptasi berasal dari prediksi pembanding yang telah dinilai pada versi manifest terkoreksi yang sama. Notebook evaluasi memeriksa SHA-256 manifest sebelum memuat kedua skor pembanding tersebut. [Notebook evaluasi akhir](../../../../../notebooks/asr_evaluasi_final_executed.ipynb) · [Skor terkoreksi E1](../../../../error_analysis/results/mms-1b-refinement/hasil_evaluasi.json)

Analisis berpasangan dari arsip Speech ASR 5.0 memuat hasil awal yang memakai referensi sebelum koreksi. Gunakan laporan evaluasi akhir untuk skor utama dan analisis menurut korpus, penutur, serta durasi. [Analisis berpasangan awal](perbandingan_berpasangan.json) · [Ringkasan evaluasi akhir](../../../../error_analysis/results/mms-1b-refinement/ringkasan_evaluasi.md)
