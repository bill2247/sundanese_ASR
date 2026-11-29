# Fine-tuning MMS-1B dengan seleksi bertahap

Pelatihan MMS-1B dan pemilihan checkpoint epoch ke-21 tercatat di [Speech ASR 5.0](../notebooks/speech-asr%205.0.ipynb). Hasil uji yang dipakai pada laporan berasal dari [notebook evaluasi akhir](../notebooks/asr_evaluasi_final_executed.ipynb).

Untuk mereproduksi pelatihan, Speech ASR 5.0 menerima `sundanese_asr_mms_refinement.zip` dan `dataset.zip` saat dijalankan di Kaggle. Pada lingkungan lokal, notebook dapat memakai salinan repositori dan direktori korpus yang ditentukan melalui `PROJECT_ROOT` dan `CORPUS_ROOT`. Aktifkan GPU dan sambungan internet untuk mengunduh checkpoint pralatih.

Mode `all` menjalankan seluruh tahap. Jika tersedia dua GPU CUDA yang setara, kandidat dijalankan secara paralel dan adaptasi Sunda memakai GPU kedua saat model utama dilatih. Pemilihan konfigurasi memakai data validasi. Skor uji dihitung setelah checkpoint ditetapkan. Hasil evaluasi akhir memakai prediksi tersimpan dan referensi yang telah dikoreksi. [Ringkasan evaluasi akhir](../experiments/error_analysis/results/mms-1b-refinement/ringkasan_evaluasi.md)

| Mode | Pekerjaan | Keluaran |
| --- | --- | --- |
| `screening` | Uji pembelajaran pada 32 ujaran dalam FP32 dan FP16. Periksa VRAM pada klip terpanjang dan jalankan sembilan profil hingga epoch 12. | `tuning/sanity.json`, `tuning/vram.json`, `tuning/screening.json`, dan tiga status yang dapat dilanjutkan. |
| `promotion` | Pasang keluaran `screening` melalui **Add Input**. Lanjutkan tiga kandidat tanpa mengulang epoch awal, hingga epoch 20. | `tuning/selection.json` dan `tuning/search_comparison.json`. |
| `training` | Pasang keluaran `promotion`. Latih konfigurasi terpilih pada split latih lengkap hingga 40 epoch. | `training/best`, `training/last.pt`, riwayat, dan `asr-model.zip` jika checkpoint lolos kriteria. |
| `sun_adapter` | Latih adaptor Sunda dan kepala CTC MMS-1B-All selama paling banyak 30 epoch. | Checkpoint terpisah di `sun-adapter/model/best` dan perbandingan validasi sebelum dan sesudah. |
| `all` | Jalankan satu pipeline dari uji pembelajaran hingga evaluasi dan ekspor. | Keluaran pelatihan, adaptor, evaluasi uji, dan analisis lima eksperimen. |

Gunakan `FULL_STOP_AFTER` jika pelatihan utama perlu dibagi. Pilih `PHASE = "training"` pada kedua sesi. Sesi lanjutan memerlukan keluaran `promotion` serta direktori `training` dari sesi sebelumnya. Isi `RESUME_INPUT` dengan direktori itu dan kosongkan `FULL_STOP_AFTER`. Konfigurasi, revisi, serta hash manifest diperiksa sebelum status digunakan kembali.

## Pemilihan konfigurasi

Sembilan profil meliputi semua tingkat yang tercantum pada notebook. Tiga laju belajar dibandingkan pada kedalaman 16 blok dengan parameter lain tetap. Beberapa profil tambahan mengubah lebih dari satu parameter agar ruang pencarian tetap terwakili dalam sembilan kandidat. Perbandingan tersebut mengukur kinerja kombinasi. Efek pembaruan ekstraktor diuji pada kondisi terpisah yang dipasangkan dengan kontrol beku pada epoch ke-8.

Uji pembelajaran memakai 32 ujaran latih dengan referensi yang sama pada kedua presisi. Kandidat tuning memakai 750 ujaran latih dan seluruh validasi. Setiap jadwal kandidat direncanakan untuk 20 epoch sejak awal. Sebelum mampu membentuk kata, kandidat dapat dipromosikan melalui CER dan loss validasi. Pemilihan akhir mensyaratkan bukti pembelajaran kata dan memakai WER, CER, lalu loss validasi.

Penghentian pada pelatihan penuh diperiksa setelah lima epoch adaptasi dan satu jendela tujuh epoch. Perbaikan bermakna ditetapkan sebesar 0,3 poin persentase untuk WER atau 0,5 poin persentase untuk CER. Overfitting dicatat bila loss latih terus menurun dan kesalahan validasi memburuk secara konsisten. Kegagalan pembelajaran memerlukan prediksi degeneratif selama satu jendela dan penurunan loss validasi kurang dari 1%. Riwayat serta status terakhir tetap disimpan untuk diagnosis.

Adaptor Sunda bawaan memiliki kosakata yang tidak mencakup seluruh karakter latih proyek. Karakter yang dibutuhkan ditambahkan pada akhir kosakata dan ID serta bobot keluaran lama dipertahankan. Inisialisasi dicatat dengan revisi model dan hash manifest. Validasi sebelum dan sesudah memakai audio, referensi, decoding greedy CTC, dan pembagian yang sama.

## Checkpoint dan evaluasi akhir

Pelatihan penuh memilih checkpoint epoch ke-21 dengan WER validasi 38,82% dan CER validasi 12,77%. Pelatihan berhenti pada epoch ke-22 sesuai kriteria konvergensi. Profil `head-short` melatih kepala CTC selama satu epoch awal dengan laju `1e-3`, lalu menyesuaikan kepala CTC dengan laju `1e-4` dan 24 blok Transformer teratas dengan laju `3e-5`. Ekstraktor konvolusional tetap beku. [Konfigurasi](../experiments/fine_tuning/results/mms-1b-refinement/training/run.json) · [Riwayat pelatihan](../experiments/fine_tuning/results/mms-1b-refinement/training/history.json) · [Ringkasan penghentian](../experiments/fine_tuning/results/mms-1b-refinement/training/training_summary.json)

![WER dan CER validasi dan subset latih selama 22 epoch](../experiments/fine_tuning/results/mms-1b-refinement/figures/riwayat-model.png)

*Riwayat galat model utama selama pelatihan penuh.*

Prediksi tersimpan menghasilkan WER 39,40% dan CER 21,21% pada referensi run awal. Setelah 157 referensi K04:S08 diselaraskan kembali, evaluasi pada 311 ujaran menghasilkan WER 26,87% dan CER 7,38% dengan normalisasi `default`. Penyelarasan hanya mencakup set uji. Metrik validasi dan pemilihan checkpoint mengikuti run awal. [Ringkasan evaluasi akhir](../experiments/error_analysis/results/mms-1b-refinement/ringkasan_evaluasi.md)

## Serah terima

Arsip `asr-model.zip` memuat checkpoint utama, konfigurasi, riwayat, metadata, dan audio uji olahan. Arsip `asr-report.zip` menyimpan evaluasi, grafik, dan ringkasan hasil. Berkas `experiments/indeks.json` mencatat kelengkapan setiap eksperimen. Simpan artefak `tuning` jika diperlukan untuk memeriksa riwayat lengkap per konfigurasi.
