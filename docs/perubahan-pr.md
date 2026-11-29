# Riwayat dokumentasi dan artefak

Pelatihan Speech ASR 5.0, koreksi referensi, dan evaluasi akhir memiliki keluaran tersendiri. Tabel ini memetakan artefak yang diperlukan untuk menelusuri hasil.

| Artefak | Isi |
| --- | --- |
| [Notebook pelatihan Speech ASR 5.0](../notebooks/speech-asr%205.0.ipynb) | Persiapan data, seleksi profil, pelatihan MMS-1B, dan metrik dengan referensi pada saat run Kaggle. |
| [Arsip hasil pelatihan](../experiments/fine_tuning/results/mms-1b-refinement/README.md) | Konfigurasi, riwayat, prediksi uji, dan keluaran eksperimen. |
| [Daftar koreksi S08](../data/curation/s08_realignment.csv) | Penyelarasan 157 transkripsi dengan rekaman K04:S08. |
| [Notebook evaluasi ulang](../notebooks/asr_rescore_5_0_executed.ipynb) | Perbandingan sebelum dan sesudah koreksi pada prediksi yang sama. |
| [Notebook evaluasi akhir](../notebooks/asr_evaluasi_final_executed.ipynb) | Skor uji terkoreksi, analisis kesalahan, dan grafik E1 sampai E5. |
| [Ringkasan evaluasi dan indeks E1 sampai E6](../experiments/error_analysis/results/mms-1b-refinement/ringkasan_evaluasi.md) | Hasil terdokumentasi, tautan laporan, dan rincian interpretasi. |
| [Laporan E6](../experiments/fine_tuning/results/mms-1b-refinement/experiments/e6_efisiensi_inferensi.md) | Latensi dan RTF checkpoint akhir MMS-1B dalam pengukuran tiga ujaran pada CPU lokal. |
| [Pengukuran tambahan pada CUDA](../experiments/inference_efficiency/results/mms-300m-cuda/summary.md) | Data dan grafik efisiensi MMS-300M pada Tesla T4. |
