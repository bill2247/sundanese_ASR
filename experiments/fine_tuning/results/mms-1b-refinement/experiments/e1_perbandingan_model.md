# E1 · Perbandingan model

E1 membandingkan model utama MMS-1B dengan model siap pakai, model MMS-300M, dan adaptasi MMS-1B-All pada 311 ujaran uji yang sama. Skor utama mengikuti evaluasi final dengan normalisasi baku dan referensi uji yang telah diselaraskan kembali. Artefak run Kaggle masih menyimpan skor awal sebelum penyelarasan referensi.

| Kondisi | WER | CER |
| --- | ---: | ---: |
| MMS-1B, model utama | **26,87%** | **7,38%** |
| MMS-1B-All, zero-shot | 36,14% | 10,20% |
| MMS-300M, fine-tuning | 35,03% | 10,06% |
| MMS-1B-All, adaptor Sunda fine-tuning | 24,49% | 6,51% |

Model utama adalah MMS-1B hasil fine-tuning pada korpus Sunda. MMS-300M dan MMS-1B-All diperlakukan sebagai pembanding. Adaptor Sunda menghasilkan skor terendah pada tabel ini, tetapi konfigurasi adaptasinya berbeda dari model utama dalam bobot awal, parameter yang dilatih, dan jadwal pelatihan.

## Artefak

- Ringkasan metrik dan analisis per kondisi: [`ringkasan_evaluasi.md`](../../../../error_analysis/results/mms-1b-refinement/ringkasan_evaluasi.md).
- Data perbandingan berpasangan: [`perbandingan_berpasangan.json`](perbandingan_berpasangan.json).
- Contoh prediksi dan kesalahan: [`contoh_uji.json`](../../../../error_analysis/results/mms-1b-refinement/contoh_uji.json).
