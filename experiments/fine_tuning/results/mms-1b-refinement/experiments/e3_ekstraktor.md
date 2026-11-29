# E3 · Strategi ekstraktor konvolusional

Eksperimen E3 membandingkan dua kondisi pembaruan ekstraktor konvolusional MMS-1B. Semua faktor lain dipertahankan agar perbedaan WER dan CER dapat dibaca sebagai hasil dari status ekstraktor pada konfigurasi uji.

## Rancangan

| Komponen | Pengaturan |
| --- | --- |
| Set penilaian | Validation |
| Epoch pembanding | 8 |
| Blok Transformer yang diperbarui | 16 blok teratas |
| Laju belajar backbone | `3e-5` |
| Laju belajar kepala CTC | `3e-4` |
| Akumulasi gradien | 4 langkah |
| Jadwal | *Warmup* 5% dan laju tetap |
| Bobot awal | `facebook/mms-1b` |

## Hasil validasi

| Kondisi ekstraktor | Parameter ekstraktor yang dilatih | Loss validasi | WER | CER |
| --- | ---: | ---: | ---: | ---: |
| Beku | 0 | 0,8967 | 52,39% | 16,27% |
| Diperbarui | 4.210.176 | 0,9164 | **51,47%** | **15,72%** |

Nilai loss pada tabel adalah loss mentah dari artefak `e2_e3.json`. Memperbarui ekstraktor menurunkan WER sebesar 0,93 poin persentase dan CER sebesar 0,55 poin persentase pada konfigurasi E3.

## Keputusan

Ekstraktor beku dipertahankan pada konfigurasi model utama. Keputusan ini mengikuti seleksi bertahap pada notebook Speech ASR 5.0, bukan hanya perbandingan E3 pada satu titik epoch. E3 tetap dilaporkan sebagai eksperimen terkontrol karena kondisi ekstraktor yang diperbarui memberikan skor validasi sedikit lebih rendah pada epoch ke-8.

## Artefak

- Data mentah E3 dan metrik per kondisi: [`e2_e3.json`](e2_e3.json).
- Ringkasan angka E3 pada hasil evaluasi: [`ringkasan_evaluasi.md`](../../../../error_analysis/results/mms-1b-refinement/ringkasan_evaluasi.md).
- Konfigurasi pelatihan utama: [`training/run.json`](../training/run.json).
