# Statistik Dataset Sundanese ASR

Laporan ini dihasilkan secara deterministik oleh `src/data/dataset_statistics.py`.
Jalankan ulang setelah manifest berubah:

```bash
python -m src.data.dataset_statistics
```

## Ringkasan keseluruhan

| Ukuran | Hasil |
| --- | --- |
| Ujaran | 2206 |
| Speaker source-scoped | 21 |
| Total durasi | 12,826.05 detik (3.56 jam) |
| Median durasi ujaran | 5.39 detik |
| P90 durasi ujaran | 10.77 detik |
| Median panjang transkrip | 9 kata; 58 karakter |
| Pitch F0 terestimasi | 2156 ujaran (97.7%) |
| Median estimasi pitch | 146.42 Hz |

## Distribusi menurut sumber

| Sumber | Ujaran | Speaker | Durasi total (detik) | Median durasi (detik) | Median kata | Coverage pitch |
| --- | --- | --- | --- | --- | --- | --- |
| K04 | 1456 | 11 | 5,836.84 | 4.20 | 7 | 97.1% |
| K08 | 750 | 10 | 6,989.20 | 9.15 | 17 | 98.9% |

## Distribusi menurut split

| Split | Ujaran | Speaker | Durasi total (detik) | Median durasi (detik) | Median kata | Median pitch (Hz) | Coverage pitch |
| --- | --- | --- | --- | --- | --- | --- | --- |
| test | 311 | 3 | 1,793.52 | 4.23 | 8 | 150.70 | 99.0% |
| train | 1536 | 14 | 8,784.63 | 5.49 | 9 | 147.47 | 97.7% |
| validation | 359 | 4 | 2,247.90 | 5.39 | 10 | 137.67 | 96.7% |

## Distribusi sumber di tiap split

| Sumber | Split | Ujaran | Speaker | Durasi total (detik) |
| --- | --- | --- | --- | --- |
| K04 | test | 183 | 1 | 592.64 |
| K04 | train | 1044 | 8 | 4,197.59 |
| K04 | validation | 229 | 2 | 1,046.61 |
| K08 | test | 128 | 2 | 1,200.88 |
| K08 | train | 492 | 6 | 4,587.04 |
| K08 | validation | 130 | 2 | 1,201.28 |

## Panjang transkrip

Panjang dihitung setelah whitespace di tepi dibuang; kata dipisahkan berdasarkan whitespace dan karakter dihitung sebagai code point Unicode.

| Kelompok | Ujaran | Rerata kata | P50 kata | P90 kata | Rerata karakter | P50 karakter | P90 karakter |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Semua data | 2206 | 10.5 | 9 | 20 | 65.2 | 58 | 128 |
| K04 | 1456 | 7.0 | 7 | 12 | 43.4 | 41 | 75 |
| K08 | 750 | 17.1 | 17 | 24 | 107.4 | 105 | 153 |

## Keterlacakan dan data yang dikeluarkan

| Kategori | Jumlah |
| --- | --- |
| Baris annotation tidak terpetakan | 0 |
| Baris annotation dengan nama file kosong | 0 |
| Baris metadata tanpa annotation yang cocok | 0 |
| Audio tanpa record manifest | 0 |
| Kunci annotation duplikat | 0 |
| Kunci metadata duplikat | 0 |
| Nama berkas audio duplikat | 0 |
| Record kanonis dengan field wajib kosong | 0 |
| Sumber gagal dipetakan | 0 |
| Referensi annotation yang dipetakan ulang | 14 |
| Error pembacaan fitur audio | 0 |

## Strategi split dan keterbatasan

Split memakai seed `42` dan rasio target train 70.0%, validation 15.0%, test 15.0%. Speaker diperlakukan sebagai unit utuh; rasio jumlah ujaran aktual dapat berbeda dari rasio target karena jumlah speaker terbatas.
Pitch adalah estimasi F0 kasar dari beberapa frame audio untuk memeriksa/menyeimbangkan distribusi, bukan analisis fonetik. Durasi diambil dari header WAV pada proses split.

## Input dan reproduksibilitas

- Canonical manifest: `data/processed/canonical_manifest.csv` (SHA-256 `df6a9344edf778880d18a7369d85d8ebd90a3f396bca8ac2dc733c51861ad461`).
- Split manifest: `data/splits/manifest.csv` (SHA-256 `4b37a50e8af2b02ab1fcca8592d821f2ff86546e1e3eeeab8802f863d10ea7f0`).
- Merge report: `data/processed/merge_report.json`.
- Split report: `data/splits/split_report.json`.
- Kesesuaian hash manifest kanonis dengan input split: sesuai.
