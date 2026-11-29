# Sundanese ASR

Sistem pengenalan ucapan (Automatic Speech Recognition) bahasa Sunda untuk Tugas Besar Fase 2 IF4071 Pemrosesan Ucapan, Semester 1 2026/2027. Pipeline menyesuaikan model wav2vec 2.0 dengan CTC pada korpus Fase 1 kelompok K04 dan K08. Model awal bawaan adalah `facebook/mms-300m`.

Repository ini mencakup seluruh pipeline: integrasi dataset, preprocessing audio dan transkrip, tokenizer CTC, fine-tuning, evaluasi WER/CER dan error analysis, inference, demo web, serta benchmark efisiensi inference.

## Status

| Bagian                                                         | Status                                             |
| -------------------------------------------------------------- | -------------------------------------------------- |
| Integrasi dataset, split speaker-independent, statistik        | Selesai                                            |
| Preprocessing audio, normalisasi transkrip, tokenizer          | Selesai                                            |
| Pipeline fine-tuning, E2 (learning rate), E3 (feature encoder) | Pipeline selesai; eksperimen baru pada skala pilot |
| Evaluasi WER/CER dan error analysis                            | Selesai                                            |
| Inference, demo, E6 (efisiensi inference)                      | Selesai                                            |
| E4 (jumlah data training), E5 (normalisasi transkrip)          | Belum tersedia di repository                       |
| Checkpoint final                                               | MMS-1B fine-tuned, tersedia di Kaggle (lihat [Hasil](#hasil)) |

## Pembagian tugas

| Fokus                           | Penanggung jawab       | Kode utama                                                         | Dokumentasi                                                                                                              |
| ------------------------------- | ---------------------- | ------------------------------------------------------------------ | ------------------------------------------------------------------------------------------------------------------------ |
| Data integration, E4            | Sabilul Huda           | `src/data/`                                                        | [docs/dataset_inventory.md](docs/dataset_inventory.md), [docs/dataset_statistics.md](docs/dataset_statistics.md)         |
| Preprocessing dan tokenizer, E5 | Ranashahira Reztaputri | `src/preprocessing/`, `src/tokenizer/`                             | `data/preprocessed/*.json`, `data/tokenizer/vocabulary_report.json`                                                      |
| Model dan fine-tuning, E2, E3   | Muh. Rusmin Nurwadin   | `src/models/`, `src/training/`, `experiments/fine_tuning/`         | [experiments/fine_tuning/README.md](experiments/fine_tuning/README.md)                                                   |
| Evaluasi dan error analysis     | Nayla Zahira           | `src/evaluation/`, `experiments/error_analysis/`                   | Laporan hasil pada `experiments/error_analysis/results/`                                                                 |
| Inference, integrasi, E6        | Mayla Yaffa            | `src/inference/`, `src/demo/`, `experiments/inference_efficiency/` | Hasil E6 per model pada [experiments/inference_efficiency/results/](experiments/inference_efficiency/results/) |

Rincian tugas tercantum pada [pembagian_tugas.md](pembagian_tugas.md), backlog per fokus pada [tickets/](tickets/), dan spesifikasi tugas pada [spesifikasi.md](spesifikasi.md).

## Alur pipeline

```text
dataset_K04/, dataset_K08/          audio WAV, annotation, dan metadata mentah
        │  src.data.merge_datasets, src.data.split_dataset
        ▼
data/processed/canonical_manifest.csv, data/splits/manifest.csv
        │  src.preprocessing.preprocess_pipeline
        ▼
data/preprocessed/audio/ (16 kHz mono PCM16), preprocessed_manifest.csv, data/tokenizer/
        │  src.training.train, experiments.fine_tuning.run
        ▼
experiments/fine_tuning/runs/<run>/best/   checkpoint, feature extractor, tokenizer
        │                                   │
        │  src.training.train --test        │  src.inference, src.demo
        ▼                                   ▼
test.json → src.evaluation.evaluate      transkripsi, demo web, benchmark E6
```

## Instalasi

Proyek membutuhkan **Python 3.11–3.13**. Python 3.14 belum didukung karena `torch==2.7.1` dan `scipy==1.15.3` belum menyediakan wheel untuk versi tersebut, sehingga instalasi gagal saat mengompilasi scipy.

```sh
python3.11 -m venv .venv
source .venv/bin/activate          # Windows PowerShell: .venv\Scripts\activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

`requirements.txt` memuat seluruh dependensi proyek: pipeline data, training, evaluasi, inference, `matplotlib` untuk grafik benchmark, dan `gradio` untuk demo. `requirements-fine-tuning.txt` hanya memuat dependensi training. Gradio dikunci pada versi 5.50.0 karena Gradio 6 membutuhkan `huggingface-hub` 1.16 atau lebih baru, sedangkan `transformers==4.57.6` membutuhkan versi di bawah 1.0.

Paket `torch` dari PyPI pada Windows adalah versi CPU. Untuk training dengan GPU NVIDIA, pasang `torch==2.7.1` versi CUDA mengikuti petunjuk [pytorch.org](https://pytorch.org/get-started/locally/).

## Data

Audio mentah tidak disimpan di repository. Ekstrak `dataset.zip` sehingga direktori `dataset_K04/` dan `dataset_K08/` berada di root repository:

```text
sundanese_ASR/
├── dataset_K04/{annotation,audio,metadata}/
├── dataset_K08/{annotation,audio,metadata}/
├── data/
└── src/
```

Korpus Fase 1: **TODO: tambahkan link repository korpus K04 dan K08.**

Manifest, split, laporan preprocessing, dan tokenizer hasil pipeline sudah tersimpan di `data/`. Audio hasil preprocessing (`data/preprocessed/audio/`) dan checkpoint (`experiments/fine_tuning/runs/`) tidak disimpan di repository dan harus dibuat ulang atau diunduh.

Ringkasan korpus (detail pada [docs/dataset_statistics.md](docs/dataset_statistics.md)):

| Ukuran                      | Nilai                                                           |
| --------------------------- | --------------------------------------------------------------- |
| Ujaran                      | 2.206 (K04: 1.456, K08: 750)                                    |
| Speaker                     | 21 (K04: 11, K08: 10)                                           |
| Total durasi                | 3,56 jam                                                        |
| Split setelah preprocessing | train 1.499, validation 354, test 311 ujaran                    |
| Speaker per split           | train 14, validation 4, test 3 (speaker-independent)            |
| Vocabulary CTC              | 29 token: `[PAD]` (blank), `[UNK]`, `\|` (pemisah kata), a–z, é |

## Menjalankan pipeline

Semua perintah dijalankan dari root repository dengan virtual environment aktif.

### 1. Integrasi dan split dataset

Hasil langkah ini sudah tersimpan di `data/`. Jalankan ulang hanya bila dataset berubah.

```sh
python -m src.data.inventory_sources     # docs/dataset_inventory.md
python -m src.data.merge_datasets        # data/processed/canonical_manifest.csv
python -m src.data.split_dataset         # data/splits/ (seed 42, 70/15/15 per speaker)
python -m src.data.dataset_statistics    # docs/dataset_statistics.md
```

### 2. Preprocessing dan tokenizer

Langkah ini wajib karena audio hasil preprocessing tidak disimpan di repository.

```sh
python -m src.preprocessing.preprocess_pipeline
```

Pipeline mengubah audio menjadi mono PCM16 16 kHz dengan peak normalization −1 dBFS, menormalisasi transkrip (huruf kecil, tanpa tanda baca, tag non-speech dihapus), lalu membangun vocabulary dari split train. Keluaran: `data/preprocessed/preprocessed_manifest.csv`, `data/preprocessed/audio/`, dan `data/tokenizer/`.

### 3. Fine-tuning

Smoke test singkat untuk memastikan pipeline berjalan (beberapa menit di CPU):

```sh
python -m src.training.train --output experiments/fine_tuning/runs/smoke \
  --epochs 1 --train-limit 8 --validation-limit 4 --batch-size 1 --no-state
```

Training satu konfigurasi dan matriks eksperimen E2 dan E3:

```sh
python -m src.training.train --output experiments/fine_tuning/runs/full/NAMA_RUN \
  --epochs JUMLAH_EPOCH --learning-rate LR --encoder frozen
python -m experiments.fine_tuning.run --output experiments/fine_tuning/runs/full
```

Direktori output harus kosong. Matriks E2 dan E3 membuat satu subdirektori per konfigurasi. `src.evaluation.evaluate` membaca setiap `runs/full/*/test.json`, sehingga run yang tidak ingin dievaluasi sebaiknya ditempatkan di luar `runs/full/`. Setiap run menyimpan `run.json`, `history.json`, dan checkpoint terbaik berdasarkan WER validation pada `best/`. Opsi lengkap tersedia pada [experiments/fine_tuning/README.md](experiments/fine_tuning/README.md).

### 4. Evaluasi

Buat prediksi split test, lalu hitung WER/CER dan error analysis:

```sh
python -m src.training.train --output experiments/fine_tuning/runs/full/NAMA_RUN --test
python -m src.evaluation.evaluate
python -m experiments.error_analysis.compare
```

`evaluate` memproses setiap `experiments/fine_tuning/runs/full/*/test.json` dan menulis `metrics.json`, `error_analysis.json`, `per_utterance.csv`, `alignments.jsonl`, serta `report.md` ke `experiments/error_analysis/results/<run>-test/`. Error analysis mencakup substitusi, deletion, insertion, kata yang sering salah, pengaruh frekuensi kata, serta WER/CER per speaker, sumber, gender, durasi, dan kualitas rekaman. `compare` menyusun tabel perbandingan antar-run pada `experiments/error_analysis/results/comparison.md`.

### 5. Inference

```sh
# satu atau beberapa berkas WAV
python -m src.inference.transcribe rekaman.wav --checkpoint experiments/fine_tuning/runs/full/NAMA_RUN

# satu direktori WAV → CSV
python -m src.inference.batch_inference --input folder_audio --output hasil.csv \
  --checkpoint experiments/fine_tuning/runs/full/NAMA_RUN

# satu split manifest → JSON dalam format yang dibaca evaluate
python -m src.inference.batch_inference --manifest data/preprocessed/preprocessed_manifest.csv \
  --split test --output prediksi_test.json --checkpoint experiments/fine_tuning/runs/full/NAMA_RUN
```

`--checkpoint` menerima direktori run atau direktori `best/`. Opsi lain: `--device auto|cpu|cuda|mps` dan, pada batch, `--batch-size` serta `--limit`. Audio mentah melalui preprocessing yang sama dengan pipeline (mono, resampling ke 16 kHz, penghapusan DC offset, peak normalization −1 dBFS). Mode manifest memakai audio dari `data/preprocessed/audio/` tanpa pemrosesan ulang, sama seperti `src.training.train --test`, sehingga prediksinya identik dengan `test.json` pada batch size yang sama. Decoding memakai greedy CTC, sama dengan training dan evaluasi. Berkas yang gagal dibaca pada mode batch dicatat beserta pesan error tanpa menghentikan berkas lain.

### 6. Demo

```sh
python -m src.demo.app --checkpoint experiments/fine_tuning/runs/full/NAMA_RUN
```

Buka `http://127.0.0.1:7860`. Demo menerima unggahan audio atau rekaman mikrofon, lalu menampilkan transkripsi beserta durasi audio, waktu inference, dan real-time factor (RTF). Contoh ujaran test dan transkripsi referensinya tersedia bila audio hasil preprocessing ada secara lokal.

### 7. Benchmark efisiensi inference (E6)

```sh
# checkpoint dengan arsitektur MMS-300M dan MMS-1B-all untuk pengukuran kecepatan
python -m experiments.inference_efficiency.prepare_checkpoints mms-300m mms-1b-all-sun

python -m experiments.inference_efficiency.benchmark \
  --checkpoint experiments/fine_tuning/runs/benchmark/mms-300m \
  --output experiments/inference_efficiency/results/mms-300m
```

Benchmark mengukur preprocessing, forward pass, dan decoding pada seluruh 311 ujaran test (audio mentah), ditambah audio sintetis 30 dan 60 detik, dengan 3 kali warm-up dan 5 pengulangan. Batch size 1, 2, 4, dan 8 dibandingkan pada 40 ujaran. Transkripsi yang dihasilkan saat pengukuran juga dinilai, sehingga setiap kelompok durasi memiliki RTF beserta WER dan CER. Direktori `--output` harus kosong. Opsi `--repeats`, `--synthetic-count`, `--batch-sizes`, dan `--batch-subset` dapat dikecilkan untuk model besar.

Kecepatan inference bergantung pada arsitektur, bukan pada nilai bobot. `prepare_checkpoints` membuat checkpoint dengan arsitektur model tim tanpa menunggu checkpoint hasil fine-tuning: MMS-300M dengan CTC head baru (transkripsinya tidak bermakna, hanya untuk kecepatan) dan MMS-1B-all dengan adapter Sunda zero-shot dari Meta (model yang berfungsi). Hasil setiap model tersimpan pada `experiments/inference_efficiency/results/<model>/`: `summary.md`, `results.json`, `per_utterance.csv`, `rtf_vs_duration.png`, dan `throughput_vs_batch_size.png`.

Error analysis khusus inference mengukur WER pada audio panjang (gabungan ujaran test sekitar 30 dan 60 detik dibandingkan dengan ujaran yang sama bila ditranskripsi satu per satu), konsistensi hasil antara batch size dan antara audio mentah dan audio hasil preprocessing, serta rekaman di luar korpus:

```sh
python -m experiments.inference_efficiency.error_analysis \
  --checkpoint experiments/fine_tuning/runs/full/NAMA_RUN \
  --output experiments/inference_efficiency/error_analysis/NAMA_RUN \
  [--recordings folder_rekaman]
```

Folder rekaman berisi berkas WAV dan `references.csv` dengan kolom `file,reference,condition`.

### Pengujian

```sh
python -m tests.run                        # semua test + ringkasan lulus/gagal
python -m unittest discover -s tests -v    # alternatif tanpa ringkasan
```

Pengujian memakai model wav2vec 2.0 kecil berbobot acak sehingga tidak memerlukan unduhan model maupun dataset.

## Hasil

**Model pralatih dan fine-tuning (E1).** Perbandingan pada 311 ujaran test dengan normalisasi `default` ([e1_summary.json](experiments/pretrained_comparison/results/e1_summary.json)):

| Model | WER | CER |
| ----- | --: | --: |
| MMS-1B-all + adapter Sunda, fine-tuned | 24,5% | 6,5% |
| **MMS-1B, fine-tuned (model final)** | **26,9%** | **7,4%** |
| MMS-300M, fine-tuned | 35,0% | 10,1% |
| MMS-1B-all + adapter Sunda, zero-shot | 36,1% | 10,2% |

Skor model final dihitung dari prediksi checkpoint `asr-model.zip` ([test.json](experiments/pretrained_comparison/runs/mms-1b-kaggle-final/test.json)) dengan `src.inference.batch_inference` dan `src.evaluation.evaluate` pada normalisasi yang sama. Model final memiliki WER 45,5% pada speaker K04:S08 dan 18,8% pada kedua speaker K08, serta WER 48,2% pada ujaran di bawah 3 detik dibanding 18,5% pada ujaran minimal 10 detik.

Pilot awal dengan wav2vec2-base (48 rekaman training, 2 epoch) menghasilkan WER 100% karena model belum keluar dari fase awal training CTC yang hanya memprediksi blank token. Uji overfit pada 4 rekaman selama 500 langkah update menunjukkan pipeline training mampu belajar, sehingga hasil pilot disebabkan jumlah langkah update yang terlalu sedikit.

**Efisiensi inference (E6).** Diukur pada CPU AMD Ryzen 7 8840HS (8 thread PyTorch, tanpa GPU) dengan audio mentah seluruh split test dan batch size 1:

| Arsitektur | Parameter | Median RTF | Median latensi | RTF audio 60 s | WER / CER saat diukur |
| ---------- | --------: | ---------: | -------------: | -------------: | --------------------- |
| wav2vec2-base | 95 juta | 0,073 | 0,31 s | 0,091 | tidak bermakna (checkpoint smoke test) |
| MMS-300M | 315 juta | 0,186 | 0,87 s | 0,211 | tidak bermakna (CTC head baru) |
| MMS-1B-all + adapter | 965 juta | 0,400 | 1,70 s | 0,438 | 36,1% / 10,1% (zero-shot) |

Ketiga arsitektur berjalan lebih cepat daripada real-time di CPU. MMS-1B sekitar 2,2 kali lebih lambat daripada MMS-300M dan 5,5 kali lebih lambat daripada wav2vec2-base, tetapi tetap memproses satu detik audio dalam sekitar 0,4 detik. Dengan WER model final 26,9% dibanding 35,0% pada MMS-300M fine-tuned, MMS-1B memberi akurasi lebih baik dengan latensi yang masih dapat diterima untuk demo. RTF ujaran pendek lebih tinggi karena biaya tetap per pemanggilan, dan RTF audio 60 detik naik karena biaya self-attention. Batch size 1 memberi throughput tertinggi pada ketiga arsitektur karena padding menambah komputasi. WER dan CER zero-shot yang dihasilkan benchmark sama dengan hasil `src.evaluation.evaluate` pada E1, sehingga jalur inference dari audio mentah menghasilkan transkripsi yang konsisten dengan pipeline evaluasi. MMS-1B diukur dengan satu pengulangan per ujaran dan eksperimen batch pada 20 ujaran karena waktu komputasi. Pengukuran MMS-1B memerlukan RAM bebas yang cukup: saat mesin virtual berjalan, RTF naik ke sekitar 1,8 dan tidak stabil karena memori dipindahkan ke disk. Model final memiliki arsitektur yang sama dengan MMS-1B-all tanpa adapter bahasa, sehingga kecepatannya mengikuti baris MMS-1B-all.

**Error analysis inference (model final).** Ujaran test yang digabung menjadi input sekitar 30 dan 60 detik memiliki WER sekitar 3,5 poin lebih tinggi daripada ujaran yang sama bila ditranskripsi satu per satu (28,4% menjadi 31,8%, dan 20,0% menjadi 23,6%). Kesalahan tambahan terutama berupa kata yang hilang dan kata yang menempel di batas ujaran. Model zero-shot jauh lebih terdampak (WER naik 10,7 poin pada input 60 detik), sehingga fine-tuning membuat model lebih tahan terhadap input yang lebih panjang daripada data training, walaupun audio panjang tetap sebaiknya dipotong per segmen sebelum ditranskripsi. Batch size 8 dan audio mentah dengan preprocessing penuh menghasilkan teks yang identik dengan batch size 1 dari audio hasil preprocessing pada seluruh 40 ujaran yang diuji ([hasil](experiments/inference_efficiency/error_analysis/mms-1b-final/summary.md)).

**Model.** Checkpoint final adalah `facebook/mms-1b` revisi `0d2f7adb9903d98894d70ae11f7fbdfc8cb71a69` yang di-fine-tune dengan CTC pada GPU Kaggle (epoch terbaik 21 dari 22 berdasarkan validation WER). Checkpoint tersedia sebagai `asr-output/asr-model.zip` pada output notebook [Speech ASR 5.0](https://www.kaggle.com/code/rusminnurwadin/speech-asr-5-0/output). Ekstrak folder `asr-model/best/` dari arsip ke `experiments/fine_tuning/runs/kaggle-mms-1b/best/`, lalu gunakan `--checkpoint experiments/fine_tuning/runs/kaggle-mms-1b` pada perintah inference, demo, dan benchmark.

## Struktur repository

```text
src/
├── data/            integrasi dataset, normalisasi metadata, split, statistik
├── preprocessing/   pemuatan WAV, resampling, normalisasi audio, pipeline preprocessing
├── tokenizer/       normalisasi transkrip, vocabulary, tokenizer CTC
├── models/          konfigurasi dan pemuatan wav2vec 2.0, langkah CTC
├── training/        batching, loop training, validasi, checkpoint
├── evaluation/      alignment, WER, CER, klasifikasi error, evaluasi
├── inference/       pemuatan checkpoint, transkripsi tunggal dan batch
└── demo/            demo web Gradio
experiments/
├── fine_tuning/          E2 dan E3
├── error_analysis/       perbandingan hasil evaluasi
├── inference_efficiency/ E6
├── data_quantity/        E4
└── text_normalization/   E5
data/                manifest, split, laporan preprocessing, tokenizer
docs/                dokumentasi dataset dan inference
tests/               unit test
tickets/             backlog per fokus
```

## Batasan

- Korpus kecil (3,56 jam, 21 speaker). Split test hanya berisi 3 speaker, sehingga hasil evaluasi sensitif terhadap karakteristik speaker tersebut.
- Decoding hanya memakai greedy CTC tanpa language model. Beam search dengan n-gram LM bahasa Sunda belum diimplementasikan.
- Pada `wav2vec2-base`, padding dalam batch dapat sedikit mengubah teks keluaran karena model tidak menerima attention mask. Model MMS memakai attention mask.
- MMS-1B membutuhkan sekitar 4 GB RAM untuk bobotnya. Pada mesin dengan RAM terbatas, inference menjadi lambat dan tidak stabil bila memori harus dipindahkan ke disk.
- Inference hanya membaca berkas WAV PCM. Demo dapat menerima format lain bila ffmpeg terpasang, karena Gradio memakainya untuk konversi.
- Akurasi pada audio jauh lebih panjang daripada data training (maksimum sekitar 20 detik) belum teruji.

## Referensi

| Komponen                  | Versi / sumber                                                                                                                                                                            |
| ------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Model pralatih | [MMS-300M](https://huggingface.co/facebook/mms-300m), [MMS-1B](https://huggingface.co/facebook/mms-1b), dan [wav2vec2-base](https://huggingface.co/facebook/wav2vec2-base). Revisi tercatat di `src/models/model_config.py`. |
| wav2vec 2.0               | Baevski, A., Zhou, H., Mohamed, A., & Auli, M. (2020). [wav2vec 2.0: A Framework for Self-Supervised Learning of Speech Representations](https://arxiv.org/abs/2006.11477). NeurIPS 2020. |
| CTC                       | Graves, A., Fernández, S., Gomez, F., & Schmidhuber, J. (2006). Connectionist Temporal Classification: Labelling Unsegmented Sequence Data with Recurrent Neural Networks. ICML 2006.     |
| PyTorch                   | 2.7.1, [`torch.nn.CTCLoss`](https://docs.pytorch.org/docs/stable/generated/torch.nn.CTCLoss.html)                                                                                         |
| Hugging Face Transformers | 4.57.6, [Wav2Vec2](https://huggingface.co/docs/transformers/en/model_doc/wav2vec2)                                                                                                        |
| NumPy / SciPy             | 2.2.6 / 1.15.3 (`scipy.signal.resample_poly` untuk resampling)                                                                                                                            |
| Gradio                    | 5.50.0 (demo)                                                                                                                                                                             |
| Matplotlib                | 3.11.2 (grafik benchmark)                                                                                                                                                                 |
