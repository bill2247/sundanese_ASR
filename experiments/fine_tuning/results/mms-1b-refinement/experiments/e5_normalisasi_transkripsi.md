# E5 · Normalisasi transkripsi

E5 menilai prediksi checkpoint utama pada 311 ujaran uji. Untuk setiap preset, evaluator menerapkan aturan yang sama pada prediksi dan transkripsi referensi terkoreksi. Variasi WER dan CER mencerminkan aturan penilaian atas keluaran model yang sama.

| Preset | Aturan utama | WER uji terkoreksi | CER uji terkoreksi |
| --- | --- | ---: | ---: |
| `minimal` | Pertahankan kapitalisasi, tag, dan tanda baca | 47,95% | 11,45% |
| `default` | Kecilkan huruf, tangani tag dan tanda baca, serta ubah `ê` menjadi `e`. Pertahankan `é` | **26,87%** | **7,38%** |
| `no_fillers` | Terapkan `default` dan hapus kata pengisi yang terdaftar | 26,87% | 7,38% |
| `fold_accents` | Hapus diakritik, termasuk pada `é` dan `ê` | 24,79% | 6,79% |
| `aggressive` | Hapus diakritik dan kata pengisi yang terdaftar | 24,79% | 6,79% |

![WER dan CER terkoreksi pada lima preset normalisasi transkripsi](../../../../error_analysis/results/mms-1b-refinement/grafik/09-normalisasi-teks.png)

*Gambar 1. Perbandingan aturan normalisasi pada prediksi yang sama.*

Rentang skor mencapai 23,16 poin persentase untuk WER dan 4,67 untuk CER berdasarkan nilai sebelum pembulatan. Mengabaikan diakritik menurunkan WER sebesar 2,08 poin persentase dibandingkan `default`. Penghapusan kata pengisi memberi skor yang sama pada pasangan preset dengan perlakuan diakritik yang identik. Hasil utama menggunakan `default` agar penilaian tetap memperhitungkan perbedaan `é` dan `e`.

Lima skor terkoreksi tercatat di [notebook evaluasi akhir](../../../../../notebooks/asr_evaluasi_final_executed.ipynb). Skor sebelum koreksi tersedia dalam [arsip E5](e5_normalization.json) dan [notebook penghitungan ulang](../../../../../notebooks/asr_rescore_5_0_executed.ipynb). Aturan setiap preset didefinisikan dalam [modul normalisasi](../../../../../src/tokenizer/normalize_transcript.py).

Laporan per preset tersedia dalam [direktori analisis E5](../../../../error_analysis/results/mms-1b-refinement/analisis/e5/). Hasil `default` tersedia pada [laporan model utama](../../../../error_analysis/results/mms-1b-refinement/analisis/model_utama/utama-test/report.md).
