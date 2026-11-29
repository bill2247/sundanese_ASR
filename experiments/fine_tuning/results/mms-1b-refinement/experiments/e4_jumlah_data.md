# E4 · Jumlah data latih

E4 mengukur pengaruh jumlah data latih pada checkpoint epoch ke-8. Set validasi dan set uji tetap sama. Subset 25% merupakan bagian dari subset 50%, sedangkan kondisi 100% memakai seluruh 1.499 ujaran latih.

| Data latih | Jumlah ujaran | WER validasi | CER validasi | WER uji | CER uji |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 25% | 375 | 48,33% | 15,37% | 46,64% | 22,32% |
| 50% | 750 | 45,14% | 14,50% | 41,89% | 21,67% |
| 100% | 1.499 | 41,54% | 13,78% | 41,95% | 21,63% |

Penambahan data menurunkan WER dan CER validasi secara bertahap. Pada set uji, kondisi 50% memberikan WER terendah pada run ini. Perbandingan memakai jumlah epoch yang sama, sehingga jumlah pembaruan optimizer ikut berubah mengikuti jumlah ujaran.

## Artefak

- Data metrik E4: [`e4_data_quantity.json`](e4_data_quantity.json).
- Analisis per ujaran untuk setiap kondisi: [`analisis/e4/`](../../../../error_analysis/results/mms-1b-refinement/analisis/e4/).
