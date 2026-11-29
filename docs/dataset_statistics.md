# Statistik korpus bahasa Sunda sebelum kurasi

Tabel ini mendokumentasikan 2.206 ujaran korpus K04 dan K08 sebelum kurasi, berdasarkan snapshot manifest pada commit `419b725`. Jumlah 1.536 ujaran latih dan 359 ujaran validasi berasal dari pembagian awal. Setelah kurasi, Speech ASR 5.0 memakai 1.499 ujaran latih, 354 ujaran validasi, dan 311 ujaran uji. [Hasil prapemrosesan](../data/preprocessed/preprocessing_summary.json)

![Distribusi data korpus untuk set latih, validasi, dan uji](../experiments/fine_tuning/results/mms-1b-refinement/figures/01-korpus.png)

*Distribusi data yang digunakan Speech ASR 5.0 setelah kurasi. Tabel berikut mendokumentasikan korpus sumber sebelum kurasi.*

Perintah berikut menghitung statistik dari versi manifest yang tersedia.

```bash
python -m src.data.dataset_statistics
```

## Ringkasan keseluruhan

| Ukuran | Hasil |
| --- | --- |
| Ujaran | 2.206 |
| Penutur dengan ID per sumber | 21 |
| Total durasi | 12.826,05 detik (3,56 jam) |
| Median durasi ujaran | 5,39 detik |
| P90 durasi ujaran | 10,77 detik |
| Median panjang transkrip | 9 kata dan 58 karakter |
| Ujaran dengan estimasi F0 | 2.156 ujaran (97,7%) |
| Median estimasi F0 | 146,42 Hz |

## Distribusi menurut sumber

| Sumber | Ujaran | Penutur | Durasi total (detik) | Median durasi (detik) | Median kata | Cakupan F0 |
| --- | --- | --- | --- | --- | --- | --- |
| K04 | 1.456 | 11 | 5.836,84 | 4,20 | 7 | 97,1% |
| K08 | 750 | 10 | 6.989,20 | 9,15 | 17 | 98,9% |

## Distribusi menurut pembagian data

| Split | Ujaran | Penutur | Durasi total (detik) | Median durasi (detik) | Median kata | Median F0 (Hz) | Cakupan F0 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| test | 311 | 3 | 1.793,52 | 4,23 | 8 | 150,70 | 99,0% |
| train | 1.536 | 14 | 8.784,63 | 5,49 | 9 | 147,47 | 97,7% |
| validation | 359 | 4 | 2.247,90 | 5,39 | 10 | 137,67 | 96,7% |

## Distribusi korpus pada setiap set

| Sumber | Split | Ujaran | Penutur | Durasi total (detik) |
| --- | --- | --- | --- | --- |
| K04 | test | 183 | 1 | 592,64 |
| K04 | train | 1.044 | 8 | 4.197,59 |
| K04 | validation | 229 | 2 | 1.046,61 |
| K08 | test | 128 | 2 | 1.200,88 |
| K08 | train | 492 | 6 | 4.587,04 |
| K08 | validation | 130 | 2 | 1.201,28 |

## Panjang transkrip

Panjang dihitung setelah spasi di awal dan akhir dibuang. Pemisah spasi membatasi kata dan setiap titik kode Unicode dihitung sebagai satu karakter.

| Kelompok | Ujaran | Rerata kata | P50 kata | P90 kata | Rerata karakter | P50 karakter | P90 karakter |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Semua data | 2.206 | 10,5 | 9 | 20 | 65,2 | 58 | 128 |
| K04 | 1.456 | 7,0 | 7 | 12 | 43,4 | 41 | 75 |
| K08 | 750 | 17,1 | 17 | 24 | 107,4 | 105 | 153 |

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
| Kesalahan pembacaan fitur audio | 0 |

## Strategi pembagian data dan keterbatasan

Pembagian memakai seed `42` dengan target 70% latih, 15% validasi, dan 15% uji. Seluruh ujaran seorang penutur masuk ke set yang sama. Jumlah penutur yang terbatas membuat proporsi ujaran aktual dapat berbeda dari target.
Estimasi frekuensi dasar (F0) dari beberapa kerangka audio digunakan untuk memeriksa distribusi. Durasi diambil dari header WAV.

## Sumber snapshot statistik

- Manifest kanonis: `data/processed/canonical_manifest.csv` (SHA-256 `df6a9344edf778880d18a7369d85d8ebd90a3f396bca8ac2dc733c51861ad461`).
- Manifest pembagian data: `data/splits/manifest.csv` (SHA-256 `4b37a50e8af2b02ab1fcca8592d821f2ff86546e1e3eeeab8802f863d10ea7f0`).
- Laporan penggabungan: `data/processed/merge_report.json`.
- Laporan pembagian data: `data/splits/split_report.json`.
- Hash manifest kanonis cocok dengan masukan pembagian pada snapshot tersebut.
