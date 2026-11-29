# E2 · Laju belajar backbone

Eksperimen E2 mengukur pengaruh laju belajar backbone terhadap kinerja validasi MMS-1B. Tiga kondisi diuji dengan arsitektur, kosakata, pembagian data, seed, dan strategi pelatihan yang sama.

## Rancangan

| Komponen | Pengaturan |
| --- | --- |
| Set penilaian | Validation |
| Epoch pembanding | 12 |
| Blok Transformer yang diperbarui | 16 blok teratas |
| Ekstraktor konvolusional | Beku |
| Laju belajar kepala CTC | `3e-4` |
| Laju belajar backbone | `1e-5`, `3e-5`, `1e-4` |
| Akumulasi gradien | 4 langkah |
| Jadwal | *Warmup* 5% dan laju tetap |
| Bobot awal | `facebook/mms-1b` |

## Hasil validasi

| Laju belajar backbone | Loss validasi | WER | CER |
| ---: | ---: | ---: | ---: |
| `1e-5` | 0,9345 | 56,30% | 16,76% |
| `3e-5` | 1,1100 | **50,13%** | 15,60% |
| `1e-4` | 1,0821 | 50,31% | **15,23%** |

Nilai loss pada tabel adalah loss mentah dari artefak `e2_e3.json`. Persentase dipakai pada WER dan CER. Kondisi `3e-5` menghasilkan WER terendah. Kondisi `1e-4` menghasilkan CER terendah dengan selisih WER 0,18 poin persentase dari kondisi `3e-5`.

## Keputusan

Laju `3e-5` dipakai pada pelatihan model utama karena memberikan WER validasi terendah pada perbandingan E2. Kepala CTC pada pelatihan utama menggunakan laju `1e-4` sesuai konfigurasi final. E2 menjadi dasar pemilihan laju backbone, sedangkan pemilihan checkpoint akhir tetap dilakukan melalui validasi pada pelatihan penuh.

## Artefak

- Data mentah E2 dan metrik per kondisi: [`e2_e3.json`](e2_e3.json).
- Ringkasan angka E2 pada hasil evaluasi: [`ringkasan_evaluasi.md`](../../../../error_analysis/results/mms-1b-refinement/ringkasan_evaluasi.md).
- Konfigurasi pelatihan utama: [`training/run.json`](../training/run.json).
