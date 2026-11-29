# E5 · Normalisasi transkripsi

E5 menilai beberapa aturan normalisasi pada prediksi model yang sama. Semua kondisi memakai 311 ujaran uji. Perubahan skor mencerminkan aturan penilaian, bukan pelatihan ulang model.

| Preset | WER | CER |
| --- | ---: | ---: |
| minimal | 57,41% | 24,57% |
| default | 39,40% | 21,21% |
| no_fillers | 39,40% | 21,21% |
| fold_accents | 38,24% | 20,81% |
| aggressive | 38,24% | 20,81% |

Hasil utama laporan memakai normalisasi baku setelah referensi uji diselaraskan kembali, sehingga skor final model utama menjadi WER 26,87% dan CER 7,38%. Preset `fold_accents` dipakai sebagai analisis sensitivitas dan menghapus perbedaan huruf beraksen.

## Artefak

- Data metrik E5: [`e5_normalization.json`](e5_normalization.json).
- Analisis per preset: [`analisis/e5/`](../../../../error_analysis/results/mms-1b-refinement/analisis/e5/).
