# Catatan percobaan E4 yang gagal

Dokumen ini mencatat satu percobaan Colab yang berhenti karena format audio tidak sesuai. Dokumen ini bukan hasil E4 final. Hasil E4 final tersedia pada [e4_data_quantity.json](../fine_tuning/results/mms-1b-refinement/experiments/e4_data_quantity.json) dan [laporan E4](../fine_tuning/results/mms-1b-refinement/experiments/e4_jumlah_data.md).

## Ringkasan

Eksperimen Colab pada 29 November 2026 **belum menghasilkan perbandingan WER/CER**. Kondisi 25% gagal saat memuat audio, sedangkan kondisi 50% dan 100% hanya menyiapkan subset dan belum menjalankan training maupun evaluasi. Karena itu, hasil ini belum dapat digunakan untuk menyimpulkan pengaruh jumlah data terhadap performa ASR.

## Konfigurasi dan cakupan

- Model: `facebook/mms-300m`, diunduh ke `/content/models/mms-300m`.
- Device pada `runs/25_/run.json`: `cuda`.
- Seed: 42; 5 epoch; batch size 2; gradient accumulation 4; learning rate `3e-5`; feature encoder frozen.
- Data training: 1.499 record; validation tetap 354 record; test tetap 311 record.
- Subset nested: 25% = 375, 50% = 750, 100% = 1.499 record.

| Kondisi | Train | Validation | Test | Status | WER | CER |
|---|---:|---:|---:|---|---:|---:|
| 25% | 375 | 354 | 311 | Gagal saat memuat audio | — | — |
| 50% | 750 | 354 | 311 | Hanya disiapkan | — | — |
| 100% | 1.499 | 354 | 311 | Hanya disiapkan | — | — |

## Analisis kegagalan

Log `logs/25pct.log` menunjukkan checkpoint berhasil dimuat dan head CTC baru berhasil diinisialisasi. Training kemudian berhenti pada:

```text
.../data/preprocessed/audio/K04/S03/S03_T03_040.wav:
expected a 16 kHz mono PCM16 WAV
```

Manifest memerlukan audio hasil preprocessing 16 kHz, mono, PCM 16-bit. Salinan data Drive yang diperiksa menempatkan file mentah di `data/preprocessed/audio/dataset_K04/audio/...`; contoh `S03_T03_040.WAV` masih berformat 48 kHz. Jadi folder bernama `preprocessed/audio` berisi audio sumber mentah atau hasil preprocessing yang keliru, bukan file audio pada format yang dijanjikan manifest.

Runner berhenti setelah kegagalan pertama. Status `prepared` pada 50% dan 100% berarti manifest subset berhasil dibuat, bukan bahwa modelnya telah dilatih. Peringatan CUDA/TensorFlow pada log bukan penyebab langsung; error fatal adalah format audio.

## Tindakan sebelum eksperimen diulang

1. Jalankan pipeline preprocessing audio dari root repository:

   ```bash
   .venv/bin/python -m src.preprocessing.preprocess_pipeline \
     --stage audio --manifest data/splits/manifest.csv \
     --data-root . --output-dir data/preprocessed
   ```

2. Unggah/replace `data/preprocessed/audio/` di Drive dengan hasil pipeline. Struktur yang diharapkan adalah `audio/K04/<speaker>/*.wav` dan `audio/K08/<speaker>/*.wav`, bukan `audio/dataset_K04/audio/...`.
3. Pastikan audio yang dirujuk manifest berupa PCM16 mono 16 kHz, lalu jalankan ulang notebook Colab terbaru dari awal. Preflight notebook telah ditambahkan untuk memeriksa format ini sebelum training.

## Sumber hasil

- Run ID: `artifacts_colab_20261129_050901`.
- `results.json`: status keseluruhan `failed`, kondisi gagal `25%`; nilai WER/CER seluruh kondisi masih `null`.
- Log kondisi pertama: `logs/25pct.log`.
- Manifest masukan memiliki SHA-256 `d7ad29f7d45c7e0911d4303e46a83d3b2f976db0f78d45ef1cabb946876170f0`.

