# Arsip pelatihan Speech ASR 5.0

Arsip ini mendokumentasikan pelatihan MMS-1B epoch ke-21 dari run Kaggle versi 7. Skor uji pada referensi terkoreksi adalah **WER 26,87% dan CER 7,38%**. [Notebook pelatihan Speech ASR 5.0](../../../../notebooks/speech-asr%205.0.ipynb) · [Notebook evaluasi akhir](../../../../notebooks/asr_evaluasi_final_executed.ipynb)

Berkas arsip mengikuti struktur `asr-output/mms-1b-refinement/` dan memuat metrik uji dengan referensi saat pelatihan. [Output Kaggle](https://www.kaggle.com/code/rusminnurwadin/speech-asr-5-0/output)

| Keluaran | Berkas |
| --- | --- |
| Run model utama | [Konfigurasi](training/run.json), [riwayat per epoch](training/history.json), [ringkasan pelatihan](training/training_summary.json) |
| Uji model utama sebelum koreksi referensi | [Prediksi](training/test.json), [metrik](analysis/training-test/metrics.json), [laporan analisis kesalahan](analysis/training-test/report.md) |
| Eksperimen | [Indeks artefak run Kaggle untuk E1 sampai E5](experiments/indeks.json), [ringkasan proyek untuk E1 sampai E6](ringkasan_hasil.md) |
| Pemilihan konfigurasi | [Direktori tuning](tuning/), [keputusan pemilihan](tuning/selection.json) |
| Adaptasi dengan adaptor Sunda | [Perbandingan sebelum dan sesudah adaptasi](sun-adapter/comparison.json), [konfigurasi](sun-adapter/model/run.json), [riwayat](sun-adapter/model/history.json) |
| Grafik | [Riwayat pelatihan model utama](figures/riwayat-model.png), [grafik evaluasi akhir](../../../error_analysis/results/mms-1b-refinement/grafik/) |

Pada referensi awal, run Kaggle mencatat WER 39,40% dan CER 21,21% pada 311 ujaran. Evaluasi akhir menghitung skor dari prediksi yang sama dengan referensi yang diselaraskan kembali. [Metrik awal](analysis/training-test/metrics.json) · [Grafik sebelum koreksi](figures/) · [Ringkasan evaluasi akhir](../../../error_analysis/results/mms-1b-refinement/ringkasan_evaluasi.md)

## Berkas di Kaggle

- `asr-model.zip` memuat checkpoint MMS-1B dan audio uji olahan. Bobot model utama dan adaptor Sunda juga tersedia sebagai `model.safetensors` dan `last.pt` di direktori masing-masing. [Output Kaggle](https://www.kaggle.com/code/rusminnurwadin/speech-asr-5-0/output)
- `asr-report.zip` menghimpun laporan, grafik, dan metrik yang dapat dibaca langsung di direktori ini. Arsip aslinya juga memuat CSV subset latih `data-25-refinement.csv` dan `data-50-refinement.csv`, yang berisi transkrip korpus. [Output Kaggle](https://www.kaggle.com/code/rusminnurwadin/speech-asr-5-0/output)
- Korpus sumber K04 dan K08 tercatat sebagai masukan notebook. Akses ke lampiran korpus memerlukan izin pemilik. [Input Kaggle](https://www.kaggle.com/code/rusminnurwadin/speech-asr-5-0/data)
