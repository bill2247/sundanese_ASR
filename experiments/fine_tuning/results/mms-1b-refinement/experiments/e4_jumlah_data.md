# E4 · Jumlah data latih

E4 membandingkan MMS-1B pada 25%, 50%, dan 100% set latih menggunakan konfigurasi model utama dan checkpoint pada epoch ke-8. Subset 375 ujaran merupakan bagian dari subset 750 ujaran. Kondisi 100% memakai seluruh 1.499 ujaran. Ketiganya memakai 354 ujaran validasi dan 311 ujaran uji yang sama.

| Data latih | Ujaran | WER validasi | CER validasi | WER uji terkoreksi | CER uji terkoreksi |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 25% | 375 | 48,33% | 15,37% | 36,36% | 9,01% |
| 50% | 750 | 45,14% | 14,50% | 31,35% | 8,35% |
| 100% | 1.499 | **41,54%** | **13,78%** | **29,99%** | **7,94%** |

![WER dan CER validasi serta uji menurut persentase data latih pada epoch ke-8](../../../../error_analysis/results/mms-1b-refinement/grafik/jumlah-data-latih.png)

*Gambar 1. Kurva uji memakai referensi terkoreksi. Kurva validasi memakai skor yang dicatat saat pelatihan.*

WER dan CER turun secara bertahap pada validasi dan uji. Dari 25% ke 100%, WER uji berkurang 6,36 poin persentase dan CER uji berkurang 1,07 poin persentase berdasarkan skor sebelum pembulatan. Dengan jumlah epoch dan akumulasi gradien yang sama, jumlah percobaan pembaruan optimizer per epoch ikut bertambah, dari 94 menjadi 188 lalu 375. Hasil ini menggambarkan gabungan jumlah data dan langkah optimisasi pada anggaran delapan epoch.

Pada referensi terkoreksi, kondisi 100% memiliki WER dan CER uji terendah di E4, yaitu 29,99% dan 7,94% pada epoch ke-8. Evaluasi model akhir menggunakan checkpoint epoch ke-21 dengan WER 26,87% dan CER 7,38%. [Notebook evaluasi akhir](../../../../../notebooks/asr_evaluasi_final_executed.ipynb)

- [Skor validasi dan arsip uji sebelum koreksi](e4_data_quantity.json)
- [Analisis uji terkoreksi per subset](../../../../error_analysis/results/mms-1b-refinement/analisis/e4/)
- [Notebook perbandingan referensi lama dan terkoreksi](../../../../../notebooks/asr_rescore_5_0_executed.ipynb)
