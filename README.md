# Pengenalan ucapan bahasa Sunda

Sistem Automatic Speech Recognition (ASR) untuk Tugas Besar Fase 2 IF4071 Pemrosesan Ucapan, Semester 1 2026/2027. Model utama mengadaptasi MMS-1B berbasis wav2vec 2.0 dengan CTC pada korpus bahasa Sunda K04 dan K08. Checkpoint epoch ke-21 mencapai **WER 26,87%** dan **CER 7,38%** pada 311 ujaran dari tiga penutur uji. [Metrik evaluasi akhir](experiments/error_analysis/results/mms-1b-refinement/analisis/model_utama/utama-test/metrics.json)

[![Demo MMS-1B yang menampilkan audio masukan, hasil transkripsi, dan metrik waktu](docs/figures/demo-mms-1b.gif)](docs/figures/demo-mms-1b-laporan.png)

*Animasi dari Gambar 14 pada laporan proyek. Ujaran berdurasi 4,23 detik diproses dalam 28,11 detik pada CPU lokal. [Laporan proyek](https://docs.google.com/document/d/17rcI_Lb61uS7I_zDiVx5s4ywd-jhllBJAuaDWSC_leM/edit?tab=t.1zac4nyu18tl#heading=h.g1zfhkxx8hdq)*

## Arsitektur

Audio diubah menjadi mono 16 kHz. Ekstraktor konvolusional MMS-1B menghasilkan fitur akustik untuk 48 blok Transformer. Kepala CTC memberi skor untuk 29 token pada setiap kerangka, lalu dekode greedy menghasilkan transkripsi. Pada pelatihan model utama, ekstraktor dibekukan dan 24 blok Transformer teratas diperbarui setelah satu epoch pelatihan kepala CTC. [Konfigurasi pelatihan](experiments/fine_tuning/results/mms-1b-refinement/training/run.json)

![Arsitektur MMS-1B dan CTC dengan alur ekstraksi fitur, Transformer, dekode greedy, dan fungsi loss pelatihan](docs/figures/arsitektur-mms-1b.png)

*Diagram arsitektur pada Gambar 2 laporan proyek. [Laporan proyek](https://docs.google.com/document/d/17rcI_Lb61uS7I_zDiVx5s4ywd-jhllBJAuaDWSC_leM/edit?tab=t.1zac4nyu18tl)*

## Notebook dan dataset

Eksperimen utama memakai notebook [Speech ASR 5.0](https://www.kaggle.com/code/rusminnurwadin/speech-asr-5-0/notebook). Salinan notebook dengan keluaran sel tersedia di [repo](notebooks/speech-asr%205.0.ipynb). Dua notebook pembanding tersedia di [ASR MMS-1B](https://www.kaggle.com/code/naylazahira9/asr-mms-1b) dan [Speech ASR 2.0](https://www.kaggle.com/code/rusminnurwadin/speech-asr-2-0).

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

Buka `http://127.0.0.1:7860`. Unggah berkas WAV, rekam dari mikrofon, atau pilih contoh data uji dari arsip model. Demo menampilkan transkripsi, durasi audio, waktu inferensi, dan *real-time factor* (RTF). Untuk memakai referensi uji yang telah dikoreksi, jalankan preprocessing dan gunakan `--manifest data/preprocessed/preprocessed_manifest.csv`.

## Data

Korpus sumber memuat 2.206 ujaran dari 21 penutur dengan total durasi 3,56 jam. Penutur pada ketiga set terpisah. Manifest, metadata, dan hasil kurasi tersedia di `data/`. [Inventaris korpus](docs/dataset_inventory.md) dan [statistik dataset](docs/dataset_statistics.md)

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

| Sistem pada 311 ujaran uji | WER | CER |
| --- | ---: | ---: |
| **MMS-1B, checkpoint utama** | **26,87%** | **7,38%** |
| MMS-1B-All dengan adaptor Sunda, zero-shot | 36,14% | 10,20% |
| MMS-300M hasil fine-tuning | 35,03% | 10,06% |
| MMS-1B-All dengan adaptor Sunda hasil fine-tuning | 24,49% | 6,51% |

Evaluasi akhir memakai prediksi tersimpan dan referensi uji yang telah diselaraskan kembali pada 157 ujaran K04:S08. Skor awal 39,40% WER dan 21,21% CER tercatat di arsip run Kaggle. [Koreksi referensi](data/curation/s08_realignment.csv), [ringkasan evaluasi akhir](experiments/error_analysis/results/mms-1b-refinement/ringkasan_evaluasi.md), dan [arsip run Kaggle](experiments/fine_tuning/results/mms-1b-refinement/README.md)

- **E1 sampai E5** mencakup perbandingan sistem, laju belajar, strategi ekstraktor, jumlah data latih, dan normalisasi transkripsi. [Ringkasan dan grafik evaluasi](experiments/error_analysis/results/mms-1b-refinement/). Laporan khusus [E2](experiments/fine_tuning/results/mms-1b-refinement/experiments/e2_laju_belajar.md) dan [E3](experiments/fine_tuning/results/mms-1b-refinement/experiments/e3_ekstraktor.md) menjelaskan rancangan dan keputusan seleksi.
- **E6** pada laporan mengukur latensi MMS-300M pada CUDA untuk seluruh 311 ujaran uji. [Laporan E6](experiments/fine_tuning/results/mms-1b-refinement/experiments/e6_efisiensi_inferensi.md) menjelaskan acuan laporan dan benchmark lokal pelengkap.
- **Reproduksi pelatihan** memakai konfigurasi serta checkpoint yang dipilih berdasarkan validasi. [Panduan MMS-1B](docs/mms_refinement.md) dan [riwayat pelatihan](experiments/fine_tuning/results/mms-1b-refinement/training/history.json)

Hitung ulang WER dan CER model utama dari prediksi tersimpan. Perintah berikut memakai manifest repositori dan dapat dijalankan tanpa bobot model atau GPU.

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

Pengujian otomatis memakai model kecil berbobot acak. Evaluasi proyek memakai satu pembagian data dengan tiga penutur uji, sehingga skor sensitif terhadap karakteristik penutur tersebut. Pengukuran latensi MMS-1B berlaku untuk konfigurasi perangkat dan ujaran yang diukur.

## Referensi

- Baevski dkk. (2020), *wav2vec 2.0: A Framework for Self-Supervised Learning of Speech Representations*. [NeurIPS](https://arxiv.org/abs/2006.11477)
- Graves dkk. (2006), *Connectionist Temporal Classification: Labelling Unsegmented Sequence Data with Recurrent Neural Networks*. [ICML](https://www.cs.toronto.edu/~graves/icml_2006.pdf)
- Pratap dkk. (2024), *Scaling Speech Technology to 1,000+ Languages*. [JMLR](https://www.jmlr.org/papers/v25/23-1318.html)
- Checkpoint pralatih dan revisinya tercatat di [`src/models/model_config.py`](src/models/model_config.py). [MMS-1B](https://huggingface.co/facebook/mms-1b), [MMS-1B-All](https://huggingface.co/facebook/mms-1b-all), dan [MMS-300M](https://huggingface.co/facebook/mms-300m)
- Versi pustaka lingkungan lokal tercantum pada [requirements.txt](requirements.txt). Versi pustaka run Kaggle tercatat pada [konfigurasi pelatihan](experiments/fine_tuning/results/mms-1b-refinement/training/run.json).
