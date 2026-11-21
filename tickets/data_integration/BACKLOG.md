# Product Backlog — Data Integration

Fokus: integrasi dataset, validasi, split berbasis speaker, dan analisis data. K04 dan K08 tersedia dengan format berbeda; inventarisasi mencatat skema aktual dan pemetaan sumber tanpa mengasumsikan skema K04 berlaku untuk K08.

## PBI-DI-01 — Inventarisasi dan pemetaan sumber data

**Prioritas:** P0 · **Target pipeline:** 21/11/2026 · **Status:** Selesai

**Implementasi:** `src/data/inventory_sources.py` menghasilkan `docs/dataset_inventory.md`. Jalankan ulang setelah sumber data berubah atau ditambahkan dengan `python -m src.data.inventory_sources`.

Catat sumber, struktur folder, format metadata/transkrip, identitas speaker, format audio, dan jumlah rekaman K04, K08, serta data tambahan yang tersedia. Ulangi inventarisasi saat sumber berubah atau bertambah.

**Kriteria penerimaan**
- Tersedia dokumentasi format aktual setiap sumber, termasuk contoh nama kolom dan pola nama audio.
- Perbedaan K04/K08 ditangani melalui pemetaan/adapter sumber ke skema kanonis; format sumber tidak diubah secara diam-diam.
- Sumber berkas, lisensi/atribusi yang tersedia, dan rekaman yang tidak dapat dipetakan dicatat.

## PBI-DI-02 — Gabungkan metadata ke skema kanonis

**Prioritas:** P0 · **Target pipeline:** 21/11/2026 · **Status:** Selesai · **Berkas:** `src/data/merge_datasets.py`, `src/data/normalize_metadata.py`

**Implementasi:** menghasilkan `data/processed/canonical_manifest.csv` dan `data/processed/merge_report.json`. Jalankan ulang setelah dataset berubah dengan `python -m src.data.merge_datasets`.

Satukan metadata dataset Sundanese yang tersedia (K04, K08, serta data tambahan yang disepakati) ke tabel kanonis yang menghubungkan path audio, transkrip mentah, speaker, dan asal data.

**Kriteria penerimaan**
- Setiap baris memiliki path audio, transkrip, speaker ID, dan source ID yang terlacak.
- ID speaker dinormalisasi tanpa menggabungkan identitas lintas sumber kecuali ada bukti pemetaan yang terdokumentasi.
- Baris duplikat, field wajib kosong, dan sumber yang gagal dipetakan dilaporkan.
- Proses dapat dijalankan ulang dengan hasil deterministik.

## PBI-DI-03 — Validasi audio, transkrip, dan duplikasi

**Prioritas:** P0 · **Target pipeline:** 21/11/2026 · **Berkas:** `src/data/validate_dataset.py`

Validasi keberadaan dan keterbacaan audio, kecocokan pasangan transkrip-audio, metadata penting, serta duplikasi berkas/record.

**Kriteria penerimaan**
- Laporan validasi mencakup rekaman valid/tidak valid beserta alasan dan identitas record.
- Properti audio (sample rate, kanal, bit depth bila dapat dibaca, durasi) dilaporkan; persyaratan akhir 16 kHz, mono, 16-bit ditangani pipeline preprocessing bila diperlukan.
- Duplikasi persis dan potensi duplikasi lintas sumber ditandai agar tidak bocor antar split.
- Record bermasalah tidak dibuang tanpa jejak.

## PBI-DI-04 — Speaker-independent train/validation/test split

**Prioritas:** P0 · **Target pipeline:** 21/11/2026 · **Status:** Selesai · **Berkas:** `src/data/split_dataset.py`

**Implementasi:** menghasilkan manifest per split, fitur pitch/durasi per speaker, dan `data/splits/split_report.json`. Jalankan ulang dengan seed/config default melalui `python -m src.data.split_dataset`.

Buat split reproducible dengan speaker testing tidak muncul pada training, serta dokumentasikan strategi dan keterbatasan ukuran korpus.

**Kriteria penerimaan**
- pastikan pembagian dataset berdasarkan distribusi pitch dan distribusi panjang audio
- Seed dan konfigurasi split tersimpan dan menghasilkan split yang sama saat diulang.
- Tidak ada speaker atau duplikat audio yang melintasi split.
- Jumlah record, speaker, dan distribusi sumber per split dilaporkan; keterbatasan distribusi ditandai.
- Manifest split dapat dikonsumsi preprocessing, training, dan evaluasi.

## PBI-DI-05 — Statistik dan deskripsi dataset

**Prioritas:** P1 · **Target laporan:** 25/11/2026 · **Status:** Selesai · **Berkas:** `src/data/dataset_statistics.py`

**Implementasi:** menghasilkan `docs/dataset_statistics.md`, `data/processed/dataset_statistics.json`, dan `data/processed/speaker_statistics.csv`. Jalankan ulang dengan `python -m src.data.dataset_statistics`.

Hasilkan statistik dataset dan ringkasan sumber untuk laporan.

**Kriteria penerimaan**
- Statistik meliputi jumlah ujaran/speaker, durasi, distribusi panjang transkrip, dan distribusi sumber/split.
- Statistik memperlihatkan jumlah record yang dikeluarkan beserta alasannya.
- Output tabel/berkas dapat direproduksi dan dipakai untuk bagian deskripsi dataset.

## PBI-DI-06 — Eksperimen E4: jumlah data training

**Prioritas:** P1 · **Target eksperimen & laporan:** 25/11/2026 · **Direktori:** `experiments/data_quantity/`

Bandingkan training dengan 25%, 50%, dan 100% data training; validation dan test tetap sama. Subset harus dipilih secara reproducible dan sedapat mungkin menjaga keterwakilan speaker/sumber.

**Kriteria penerimaan**
- Konfigurasi, seed, ukuran subset, dan manifest tiap kondisi dicatat.
- Model dan parameter selain jumlah data dijaga tetap.
- Hasil WER/CER pada validation/test dilaporkan dengan kondisi yang dapat dibandingkan.
- Analisis membahas perubahan performa dan keterbatasan interpretasi.

