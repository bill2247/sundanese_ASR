# Analisis percobaan Colab MMS-300M

Percobaan mandiri dengan MMS-300M di Colab berhenti karena format audio masukan. Hasil final dengan MMS-1B tersedia pada [laporan E4](../fine_tuning/results/mms-1b-refinement/experiments/e4_jumlah_data.md).

Eksperimen Colab pada 29 November 2026 **belum menghasilkan perbandingan WER/CER**. Kondisi 25% gagal saat memuat audio, sedangkan kondisi 50% dan 100% hanya menyiapkan subset dan belum menjalankan pelatihan maupun evaluasi.

## Konfigurasi dan cakupan

- Model: `facebook/mms-300m`, diunduh ke `/content/models/mms-300m`.
- Perangkat pada `runs/25_/run.json`: `cuda`.
- Seed 42, lima epoch, ukuran batch 2, akumulasi gradien empat langkah, laju belajar `3e-5`, dan ekstraktor beku.
- Set latih berisi 1.499 ujaran. Set validasi dan uji masing-masing berisi 354 dan 311 ujaran.
- Subset 25%, 50%, dan 100% masing-masing berisi 375, 750, dan 1.499 ujaran.

| Kondisi | Latih | Validasi | Uji | Status | WER | CER |
|---|---:|---:|---:|---|---:|---:|
| 25% | 375 | 354 | 311 | Gagal saat memuat audio | Belum diukur | Belum diukur |
| 50% | 750 | 354 | 311 | Hanya disiapkan | Belum diukur | Belum diukur |
| 100% | 1.499 | 354 | 311 | Hanya disiapkan | Belum diukur | Belum diukur |

## Analisis kegagalan

Log `logs/25pct.log` menunjukkan checkpoint berhasil dimuat dan kepala CTC baru berhasil diinisialisasi. Pelatihan kemudian berhenti dengan pesan berikut.

```text
.../data/preprocessed/audio/K04/S03/S03_T03_040.wav:
expected a 16 kHz mono PCM16 WAV
```

Manifest memerlukan audio hasil preprocessing 16 kHz, mono, PCM 16-bit. Salinan data Drive yang diperiksa menempatkan file mentah di `data/preprocessed/audio/dataset_K04/audio/...`; contoh `S03_T03_040.WAV` masih berformat 48 kHz. Temuan ini menunjukkan bahwa salinan audio pada Drive perlu diperiksa terhadap format yang dirujuk manifest.

Runner berhenti setelah kegagalan pertama. Status `prepared` pada 50% dan 100% menandakan manifest subset selesai dibuat. Kesalahan fatal pada percobaan ini berasal dari format audio.

## Tindakan sebelum eksperimen diulang

1. Jalankan prapemrosesan audio dari direktori utama repositori.

   ```bash
   .venv/bin/python -m src.preprocessing.preprocess_pipeline \
     --stage audio --manifest data/splits/manifest.csv \
     --data-root . --output-dir data/preprocessed
   ```

2. Ganti `data/preprocessed/audio/` di Drive dengan hasil pipeline. Struktur yang diharapkan adalah `audio/K04/<speaker>/*.wav` dan `audio/K08/<speaker>/*.wav`.
3. Pastikan audio yang dirujuk manifest berupa PCM16 mono 16 kHz, lalu jalankan ulang notebook Colab terbaru dari awal. Notebook memeriksa format audio sebelum memulai pelatihan.

## Sumber hasil

- Run ID: `artifacts_colab_20261129_050901`.
- `results.json`: status keseluruhan `failed`, kondisi gagal `25%` dan nilai WER/CER seluruh kondisi masih `null`.
- Log kondisi pertama: `logs/25pct.log`.
- Manifest masukan memiliki SHA-256 `d7ad29f7d45c7e0911d4303e46a83d3b2f976db0f78d45ef1cabb946876170f0`.

