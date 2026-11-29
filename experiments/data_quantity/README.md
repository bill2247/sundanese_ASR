# Eksperimen tambahan jumlah data latih

Hasil E4 pada laporan proyek berasal dari MMS-1B dalam [Speech ASR 5.0](../../notebooks/speech-asr%205.0.ipynb). Pada epoch ke-8, WER uji terkoreksi mencapai 36,36%, 31,35%, dan 29,99% dengan 25%, 50%, dan 100% data latih. [Notebook evaluasi akhir](../../notebooks/asr_evaluasi_final_executed.ipynb) · [Laporan E4](../fine_tuning/results/mms-1b-refinement/experiments/e4_jumlah_data.md)

![Perbandingan WER dan CER menurut proporsi data pada eksperimen final MMS-1B](../error_analysis/results/mms-1b-refinement/grafik/jumlah-data-latih.png)

*Grafik E4 pada MMS-1B di ujung epoch ke-8.*

## Menyiapkan eksperimen MMS-300M

Eksperimen tambahan dengan MMS-300M menyiapkan subset 25%, 50%, dan 100% yang bertingkat dan deterministik. Pemilihan subset mempertimbangkan jumlah ujaran menurut penutur dan korpus. Set validasi dan uji sama pada ketiga kondisi.

Jalankan perintah dari direktori utama repositori.

```bash
python -m experiments.data_quantity.run
```

Runner menulis manifest `artifacts/train_025pct.csv`, `artifacts/train_050pct.csv`, dan `artifacts/train_100pct.csv`. Masing-masing memuat subset latih terpilih beserta set validasi dan uji lengkap. Pengaturan pelatihan, seed, dan hash pembagian tersimpan pada `artifacts/config.json`. Ringkasan dan grafik memakai skor dari run yang sudah menyelesaikan evaluasi.

## Menjalankan pelatihan

Pada Colab dengan GPU, [notebook Colab](data_quantity_colab.ipynb) membaca `preprocessed/` dan `tokenizer/` dari Google Drive. Notebook menyalin masukan ke ruang kerja Colab dan mengekspor hasil ke Google Drive dengan nama `data_quantity_artifacts_<waktu-run>`.

Untuk menjalankan di CPU lokal, gunakan [notebook CPU](data_quantity_local_cpu.ipynb) dari direktori utama repositori. Notebook memasang dependensi pada [requirements-fine-tuning.txt](../../requirements-fine-tuning.txt) dan menyimpan hasil ke `artifacts_local_cpu/`.

Untuk menjalankan pelatihan dan evaluasi dari terminal, gunakan Python 3.12.

```bash
bash experiments/data_quantity/run_experiment.sh
```

Skrip menggunakan `.venv/` dan mengunduh revisi `facebook/mms-300m` yang ditetapkan proyek apabila checkpoint belum tersedia. Gunakan `ALLOW_MODEL_DOWNLOAD=0` untuk menjalankan dengan checkpoint yang sudah tersedia di cache Hugging Face. Gunakan `PYTHON_BIN` atau `VENV_DIR` untuk mengganti executable Python atau direktori lingkungan virtual.

Opsi tambahan diteruskan ke `run.py`. Perintah berikut, misalnya, memakai CUDA dan tiga epoch untuk setiap kondisi.

```bash
bash experiments/data_quantity/run_experiment.sh --epochs 3 --device cuda
```

Samakan konfigurasi model, tokenizer, jadwal, dan seed pada ketiga kondisi. Log dan keluaran dari skrip tersimpan di `artifacts/runs/<condition>/`.

## Format audio masukan

Manifest prapemrosesan harus merujuk berkas WAV PCM 16-bit, mono, dengan laju sampel 16 kHz. Jika notebook melaporkan format yang berbeda, siapkan ulang audio dari manifest pembagian data.

```bash
python -m src.preprocessing.preprocess_pipeline \
  --stage audio --manifest data/splits/manifest.csv \
  --data-root . --output-dir data/preprocessed
```

Untuk Colab, salin audio hasil prapemrosesan ke `preprocessed/audio/` di folder data Google Drive yang digunakan notebook.
