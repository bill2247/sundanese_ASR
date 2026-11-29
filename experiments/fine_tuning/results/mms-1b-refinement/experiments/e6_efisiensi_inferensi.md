# E6 · Efisiensi inferensi

E6 pada laporan final mengukur latensi, *real-time factor* (RTF), dan throughput MMS-300M pada CUDA untuk 311 ujaran uji. Model utama tetap MMS-1B. Benchmark lokal yang tersimpan di repo menjadi artefak pelengkap karena perangkat dan protokolnya berbeda dari pengukuran pada laporan final.

| Artefak | Isi |
| --- | --- |
| Laporan final di luar repositori | Hasil MMS-300M pada CUDA, termasuk latensi dan RTF. |
| [Benchmark MMS-300M lokal](../../../../inference_efficiency/results/mms-300m/summary.md) | Pengukuran tambahan yang dapat diperiksa di repo. |
| [Benchmark MMS-1B-All lokal](../../../../inference_efficiency/results/mms-1b-all/summary.md) | Pembanding inferensi tambahan. |

Interpretasi E6 harus memakai angka pada laporan final sebagai hasil utama. Berkas lokal memperlihatkan biaya inferensi pada konfigurasi lain dan tidak mengubah metrik akurasi model utama.
