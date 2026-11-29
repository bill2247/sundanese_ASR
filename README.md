# Pengenalan ucapan bahasa Sunda

Sistem pengenalan ucapan otomatis (ASR) ini mengadaptasi MMS-1B berbasis wav2vec 2.0 dengan *Connectionist Temporal Classification* (CTC) pada korpus bahasa Sunda K04 dan K08. Checkpoint epoch ke-21 mencapai **WER 26,87%** dan **CER 7,38%** pada 311 ujaran dari tiga penutur uji dengan referensi terkoreksi. WER dan CER masing-masing mengukur tingkat kesalahan kata dan karakter. [Notebook evaluasi akhir](notebooks/asr_evaluasi_final_executed.ipynb)

[![Demo MMS-1B yang menampilkan audio masukan, hasil transkripsi, dan metrik waktu](docs/figures/demo-mms-1b.gif)](docs/figures/demo-mms-1b-laporan.png)

*Contoh antarmuka inferensi dengan keluaran transkripsi dan metrik waktu.*

## Arsitektur

Audio diubah menjadi mono 16 kHz. Ekstraktor konvolusional MMS-1B menghasilkan fitur akustik untuk 48 blok Transformer. Kepala CTC memberi skor untuk 29 token pada setiap kerangka, lalu dekode greedy menghasilkan transkripsi. Pada pelatihan model utama, ekstraktor dibekukan dan 24 blok Transformer teratas diperbarui setelah satu epoch pelatihan kepala CTC. [Konfigurasi pelatihan](experiments/fine_tuning/results/mms-1b-refinement/training/run.json)

![Arsitektur MMS-1B dan CTC dengan alur ekstraksi fitur, Transformer, dekode greedy, dan fungsi loss pelatihan](docs/figures/arsitektur-mms-1b.png)

*Alur pemrosesan audio, ekstraksi fitur, Transformer, dan dekode CTC.*

## Notebook utama dan dataset

| Acuan utama | Isi |
| --- | --- |
| [Speech ASR 5.0](notebooks/speech-asr%205.0.ipynb) | Prapemrosesan, seleksi konfigurasi, pelatihan, dan pemilihan checkpoint MMS-1B epoch ke-21. [Versi Kaggle](https://www.kaggle.com/code/rusminnurwadin/speech-asr-5-0/notebook) |
| [Evaluasi akhir](notebooks/asr_evaluasi_final_executed.ipynb) | Skor pada referensi terkoreksi, analisis kesalahan, grafik E1 sampai E5, dan contoh ujaran. |

[Notebook penghitungan ulang](notebooks/asr_rescore_5_0_executed.ipynb) melengkapi evaluasi akhir dengan perbandingan skor sebelum dan sesudah koreksi referensi.

Dataset K04 dan K08 tersedia di [Google Drive](https://drive.google.com/file/d/1oW_2kR1rMIltoDMmbys3-8f0W2HJRr-C/view?usp=sharing). Lampiran dataset pada notebook Kaggle dapat memerlukan izin akses.

## Menjalankan demo

Siapkan Python 3.11 sampai 3.13. Jalankan perintah dari direktori utama repositori.

```sh
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

Pada Windows PowerShell, aktifkan lingkungan dengan `.venv\Scripts\Activate.ps1`. Untuk GPU NVIDIA, ikuti petunjuk instalasi PyTorch dan pilih paket CUDA yang cocok dengan perangkat. [Instalasi PyTorch](https://pytorch.org/get-started/locally/)

Unduh `asr-model.zip` dari [output Speech ASR 5.0](https://www.kaggle.com/code/rusminnurwadin/speech-asr-5-0/output), lalu ekstrak ke `experiments/fine_tuning/runs/`. Arsip memuat bobot checkpoint dan audio uji olahan.

```sh
python -m src.demo.app \
  --checkpoint experiments/fine_tuning/runs/asr-model/best \
  --manifest experiments/fine_tuning/runs/asr-model/data/test.csv \
  --device auto
```

Buka `http://127.0.0.1:7860`. Unggah berkas WAV, rekam dari mikrofon, atau pilih contoh data uji dari arsip model. Demo menampilkan transkripsi, durasi audio, waktu inferensi, dan *real-time factor* (RTF). Arsip model mengikuti referensi run Kaggle. Untuk menampilkan referensi terkoreksi bersama audio, jalankan prapemrosesan dari manifest proyek dan gunakan `--manifest data/preprocessed/preprocessed_manifest.csv`.

## Data

Korpus sumber memuat 2.206 ujaran dari 21 penutur dengan total durasi 3,56 jam. Setelah kurasi, tersisa 2.164 ujaran. Set latih, validasi, dan uji memiliki penutur yang terpisah. [Inventaris korpus](docs/dataset_inventory.md) · [Statistik korpus sebelum kurasi](docs/dataset_statistics.md) · [Ringkasan prapemrosesan](data/preprocessed/preprocessing_summary.json)

| Set | Ujaran setelah kurasi | Penutur |
| --- | ---: | ---: |
| Latih | 1.499 | 14 |
| Validasi | 354 | 4 |
| Uji | 311 | 3 |

Korpus WAV dan anotasi sumber K04 serta K08 disediakan terpisah. Gunakan [dataset Google Drive](https://drive.google.com/file/d/1oW_2kR1rMIltoDMmbys3-8f0W2HJRr-C/view?usp=sharing) atau [masukan notebook Speech ASR 5.0](https://www.kaggle.com/code/rusminnurwadin/speech-asr-5-0/data).

Untuk menjalankan preprocessing, letakkan `dataset_K04/` dan `dataset_K08/` di direktori utama repositori. Gunakan manifest yang disertakan untuk mempertahankan koreksi pasangan audio dan transkripsi uji.

```sh
python -m src.preprocessing.preprocess_pipeline
```

## Hasil eksperimen

Evaluasi akhir menghitung WER dan CER dari prediksi tersimpan dengan mencocokkan setiap ID rekaman ke referensi uji. Skor uji di bawah memakai referensi terkoreksi, termasuk 157 transkripsi K04:S08 yang diselaraskan kembali. [Ringkasan evaluasi akhir](experiments/error_analysis/results/mms-1b-refinement/ringkasan_evaluasi.md) · [Riwayat koreksi referensi](experiments/error_analysis/results/mms-1b-refinement/ringkasan_evaluasi.md#koreksi-referensi-uji)

![WER dan CER MMS-1B menurut korpus serta distribusi operasi penyuntingan kata](experiments/error_analysis/results/mms-1b-refinement/grafik/05-evaluasi-uji.png)

*Evaluasi checkpoint akhir MMS-1B pada referensi terkoreksi dengan normalisasi `default`.*

| Eksperimen | Temuan |
| --- | --- |
| [E1 · Perbandingan sistem](experiments/fine_tuning/results/mms-1b-refinement/experiments/e1_perbandingan_model.md) | Checkpoint akhir MMS-1B memperoleh WER 26,87% dan CER 7,38%. Laporan E1 menyajikan ketiga sistem pembanding pada referensi uji yang sama. |
| [E2 · Laju belajar](experiments/fine_tuning/results/mms-1b-refinement/experiments/e2_laju_belajar.md) | Laju backbone `3e-5` menghasilkan WER validasi terendah pada epoch ke-12, yaitu 50,13%. |
| [E3 · Ekstraktor konvolusional](experiments/fine_tuning/results/mms-1b-refinement/experiments/e3_ekstraktor.md) | Pembaruan ekstraktor menurunkan WER validasi dari 52,39% menjadi 51,47% pada epoch ke-8. Profil terpilih untuk pelatihan penuh memakai ekstraktor beku. |
| [E4 · Jumlah data latih](experiments/fine_tuning/results/mms-1b-refinement/experiments/e4_jumlah_data.md) | WER uji terkoreksi pada epoch ke-8 turun dari 36,36% dengan 25% data menjadi 29,99% dengan 100% data. |
| [E5 · Normalisasi transkripsi](experiments/fine_tuning/results/mms-1b-refinement/experiments/e5_normalisasi_transkripsi.md) | Preset `default` menghasilkan WER 26,87%. Penghapusan diakritik mengubah skor menjadi 24,79% pada prediksi yang sama. |
| [E6 · Efisiensi inferensi](experiments/fine_tuning/results/mms-1b-refinement/experiments/e6_efisiensi_inferensi.md) | Checkpoint akhir MMS-1B mencatat median latensi 27,72 sampai 29,92 detik per ujaran pada tiga contoh uji di CPU lokal. |

Hitung ulang WER dan CER model utama dari prediksi tersimpan. Perintah berikut memakai manifest terkoreksi di repositori dan dapat dijalankan tanpa bobot model atau GPU. Pipeline pelatihan tersedia pada [panduan Speech ASR 5.0](docs/mms_refinement.md).

```sh
python -m src.evaluation.evaluate \
  --predictions experiments/fine_tuning/results/mms-1b-refinement/training/test.json \
  --output experiments/fine_tuning/runs/evaluasi-ulang
```

## Struktur repositori

| Direktori | Isi |
| --- | --- |
| `src/data/`, `src/preprocessing/`, `src/tokenizer/` | Integrasi korpus, pemrosesan audio dan transkripsi, serta kosakata CTC |
| `src/models/`, `src/training/` | Konfigurasi wav2vec 2.0, pelatihan, dan ekspor checkpoint |
| `src/evaluation/`, `src/inference/`, `src/demo/` | Evaluasi, inferensi, dan antarmuka Gradio |
| `experiments/` | Kode eksperimen, hasil evaluasi, riwayat pelatihan, dan pengukuran inferensi |
| `data/`, `docs/`, `tests/` | Manifest dan metadata, dokumentasi, serta pengujian |

## Pengujian dan batasan

```sh
python -m tests.run
```

Pengujian otomatis memakai model kecil berbobot acak. Evaluasi proyek memakai satu pembagian data dengan tiga penutur uji, sehingga skor sensitif terhadap karakteristik penutur tersebut. Setiap pengukuran latensi berlaku untuk checkpoint, perangkat, dan masukan yang diuji.

## Referensi

- Baevski dkk. (2020), *wav2vec 2.0: A Framework for Self-Supervised Learning of Speech Representations*. [NeurIPS](https://arxiv.org/abs/2006.11477)
- Graves dkk. (2006), *Connectionist Temporal Classification: Labelling Unsegmented Sequence Data with Recurrent Neural Networks*. [ICML](https://www.cs.toronto.edu/~graves/icml_2006.pdf)
- Pratap dkk. (2024), *Scaling Speech Technology to 1,000+ Languages*. [JMLR](https://www.jmlr.org/papers/v25/23-1318.html)
- Checkpoint pralatih dan revisinya tercatat di [`src/models/model_config.py`](src/models/model_config.py). [MMS-1B](https://huggingface.co/facebook/mms-1b), [MMS-1B-All](https://huggingface.co/facebook/mms-1b-all), dan [MMS-300M](https://huggingface.co/facebook/mms-300m)
- Versi pustaka lingkungan lokal tercantum pada [requirements.txt](requirements.txt). Versi pustaka run Kaggle tercatat pada [konfigurasi pelatihan](experiments/fine_tuning/results/mms-1b-refinement/training/run.json).
