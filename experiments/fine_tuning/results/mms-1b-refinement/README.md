# Speech ASR 5.0 · MMS-1B

Arsip ini berasal dari run Kaggle versi 7 (versi yang dipublikasikan). Susunan berkas mengikuti `asr-output/mms-1b-refinement/`. [Output Kaggle](https://www.kaggle.com/code/rusminnurwadin/speech-asr-5-0/output)

Notebook utama adalah [Speech ASR 5.0](https://www.kaggle.com/code/rusminnurwadin/speech-asr-5-0/notebook). Notebook pembanding adalah [ASR MMS-1B](https://www.kaggle.com/code/naylazahira9/asr-mms-1b) dan [Speech ASR 2.0](https://www.kaggle.com/code/rusminnurwadin/speech-asr-2-0). Dataset K04 dan K08 tersedia di [Google Drive](https://drive.google.com/file/d/1oW_2kR1rMIltoDMmbys3-8f0W2HJRr-C/view?usp=sharing).

| Keluaran | Berkas |
| --- | --- |
| Notebook dengan output sel | [speech-asr 5.0.ipynb](../../../../notebooks/speech-asr%205.0.ipynb) |
| Run model utama | [Konfigurasi](training/run.json), [riwayat per epoch](training/history.json), [ringkasan pelatihan](training/training_summary.json) |
| Uji model utama | [Prediksi](training/test.json), [metrik](analysis/training-test/metrics.json), [laporan analisis kesalahan](analysis/training-test/report.md) |
| Eksperimen E1 sampai E5 | [Indeks eksperimen](experiments/indeks.json), [ringkasan hasil](ringkasan_hasil.md) |
| Pemilihan konfigurasi | [Direktori tuning](tuning/), [keputusan pemilihan](tuning/selection.json) |
| Adaptasi dengan adaptor Sunda | [Perbandingan sebelum dan sesudah adaptasi](sun-adapter/comparison.json), [konfigurasi](sun-adapter/model/run.json), [riwayat](sun-adapter/model/history.json) |
| Grafik | [Direktori grafik (PNG dan SVG)](figures/) |

Checkpoint yang dipilih berasal dari epoch 21. Run Kaggle mencatat WER 39,40% dan CER 21,21% pada 311 ujaran. Evaluasi akhir memakai prediksi yang sama dengan referensi uji yang telah diselaraskan kembali dan menghasilkan WER 26,87% serta CER 7,38%. [Metrik awal](analysis/training-test/metrics.json) dan [evaluasi akhir](../../../error_analysis/results/mms-1b-refinement/ringkasan_evaluasi.md)

## Berkas di Kaggle

- `asr-model.zip` memuat checkpoint MMS-1B dan audio uji olahan. Bobot model utama dan adaptor Sunda juga tersedia sebagai `model.safetensors` dan `last.pt` di direktori masing-masing. [Output Kaggle](https://www.kaggle.com/code/rusminnurwadin/speech-asr-5-0/output)
- `asr-report.zip` menghimpun laporan, grafik, dan metrik yang dapat dibaca langsung di direktori ini. Arsip aslinya juga memuat CSV subset latih `data-25-refinement.csv` dan `data-50-refinement.csv`, yang berisi transkrip korpus. [Output Kaggle](https://www.kaggle.com/code/rusminnurwadin/speech-asr-5-0/output)
- Korpus sumber K04 dan K08 tercatat sebagai masukan notebook. Akses ke lampiran korpus memerlukan izin pemilik. [Input Kaggle](https://www.kaggle.com/code/rusminnurwadin/speech-asr-5-0/data)
