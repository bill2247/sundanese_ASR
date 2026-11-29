# Pelatihan dan evaluasi MMS-1B

Speech ASR 5.0 memilih **MMS-1B epoch ke-21** sebagai model akhir proyek. Checkpoint ini mencapai WER 38,82% dan CER 12,77% pada validasi. Evaluasi akhir pada 311 ujaran uji dengan referensi terkoreksi menghasilkan **WER 26,87% dan CER 7,38%**.

| Acuan utama | Isi |
| --- | --- |
| [Speech ASR 5.0](../../notebooks/speech-asr%205.0.ipynb) | Prapemrosesan, seleksi profil, riwayat pelatihan, dan pemilihan checkpoint MMS-1B. |
| [Evaluasi akhir](../../notebooks/asr_evaluasi_final_executed.ipynb) | WER dan CER pada referensi uji terkoreksi, analisis kesalahan, dan perbandingan eksperimen. |

## Konfigurasi Speech ASR 5.0

Model diinisialisasi dari `facebook/mms-1b`. Pelatihan penuh memakai 1.499 ujaran latih dan 354 ujaran validasi, dengan penutur terpisah antarsplit. Profil `head-short` melatih kepala CTC selama satu epoch dengan laju `1e-3`. Tahap berikutnya memakai laju `1e-4` untuk kepala CTC dan `3e-5` untuk 24 blok Transformer teratas. Ekstraktor konvolusional tetap beku. [Konfigurasi dan riwayat pelatihan](results/mms-1b-refinement/README.md)

Kosakata CTC memiliki 29 token dari set latih. Token kosong menggunakan `[PAD]` dengan ID 0. Dekode greedy memilih token dengan skor tertinggi per kerangka, menggabungkan pengulangan berurutan, lalu membuang token kosong.

### Hasil validasi E2 dan E3

| Eksperimen | Hasil pada konfigurasi yang diuji |
| --- | --- |
| [E2 · Laju belajar backbone](results/mms-1b-refinement/experiments/e2_laju_belajar.md) | Pada epoch ke-12, laju `3e-5` memberi WER validasi terendah, yaitu 50,13%, di antara tiga laju yang diuji. |
| [E3 · Ekstraktor konvolusional](results/mms-1b-refinement/experiments/e3_ekstraktor.md) | Pada epoch ke-8, WER validasi mencapai 52,39% untuk ekstraktor beku dan 51,47% untuk ekstraktor yang diperbarui. Profil pelatihan penuh dipilih lewat seleksi bertahap dan memakai ekstraktor beku. |

Checkpoint akhir dipilih berdasarkan metrik validasi dari pelatihan penuh. Ujaran uji dipakai untuk mengukur hasil setelah checkpoint ditetapkan. [Panduan seleksi bertahap](../../docs/mms_refinement.md) · [Ringkasan E1 sampai E6](../error_analysis/results/mms-1b-refinement/ringkasan_evaluasi.md)

## Menyiapkan pelatihan dan evaluasi

Gunakan [panduan Speech ASR 5.0](../../docs/mms_refinement.md) untuk menjalankan ulang pelatihan. Untuk menyiapkan audio, letakkan direktori `dataset_K04/` dan `dataset_K08/` di direktori utama repositori. Prapemrosesan menghasilkan WAV PCM 16-bit mono 16 kHz, manifest, dan kosakata CTC.

```sh
python -m src.preprocessing.preprocess_pipeline \\
  --data-root . \\
  --output-dir data/preprocessed \\
  --tokenizer-dir data/tokenizer
```

Skor uji terkoreksi bisa dihitung ulang dari prediksi tersimpan.

```sh
python -m src.evaluation.evaluate \\
  --predictions experiments/fine_tuning/results/mms-1b-refinement/training/test.json \\
  --output experiments/fine_tuning/runs/evaluasi-ulang
```

## Eksperimen tambahan

CLI menyediakan matriks untuk eksplorasi laju belajar, strategi ekstraktor, dan model lain, termasuk MMS-300M, wav2vec2-base, dan XLS-R. Opsi tersedia melalui `python -m experiments.fine_tuning.run --help`. Konfigurasi yang digunakan pada laporan proyek tercatat di Speech ASR 5.0.
