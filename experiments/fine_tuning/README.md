# Fine-tuning wav2vec 2.0 dengan CTC

## Menjalankan pipeline

Struktur data yang digunakan pipeline adalah sebagai berikut.

```text
data/
├── dataset_K04/
├── dataset_K08/
├── preprocessed/
│   └── preprocessed_manifest.csv
└── tokenizer/
```

Buat virtual environment, pasang dependensi, lalu jalankan pengujian.

```sh
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-fine-tuning.txt
python -m unittest discover -s tests -v
```

Jalankan preprocessing untuk menghasilkan audio mono PCM16 pada 16 kHz, manifest gabungan, dan tokenizer CTC.

```sh
python -m src.preprocessing.preprocess_pipeline \
  --data-root data \
  --output-dir data/preprocessed \
  --tokenizer-dir data/tokenizer
```

Jalankan matriks eksperimen E2 dan E3.

```sh
python -m experiments.fine_tuning.run \
  --manifest data/preprocessed/preprocessed_manifest.csv \
  --tokenizer data/tokenizer \
  --output experiments/fine_tuning/runs/full
```

Setiap run menyimpan konfigurasi pada `run.json`, metrik per epoch pada `history.json`, dan checkpoint terbaik pada direktori `best/`. Run yang dipilih tercatat pada `results.json`.

Evaluasi checkpoint terpilih pada test set dilakukan dengan perintah berikut.

```sh
python -m src.training.train \
  --manifest data/preprocessed/preprocessed_manifest.csv \
  --tokenizer data/tokenizer \
  --output experiments/fine_tuning/runs/full/NAMA_RUN \
  --test
```

Hasil evaluasi disimpan pada `test.json` dan memuat loss, WER, CER, serta pasangan referensi dan prediksi. Training dapat dilanjutkan dengan `--resume` dan jumlah epoch total pada `--epochs`. Gunakan `--no-state` jika hanya checkpoint terbaik yang perlu disimpan.

## Konfigurasi model

Konfigurasi bawaan memuat `facebook/mms-300m`, model wav2vec 2.0 multibahasa yang dipralatih secara *self-supervised*. Gunakan `--model facebook/mms-1b` atau `--model facebook/wav2vec2-base` untuk memilih bobot awal lain. Revisi ketiga model disimpan di `src/models/model_config.py`. Hasil pilot pada bagian berikut diperoleh dengan wav2vec2-base. [MMS-300M](https://huggingface.co/facebook/mms-300m) · [MMS-1B](https://huggingface.co/facebook/mms-1b) · [wav2vec2-base](https://huggingface.co/facebook/wav2vec2-base)

Untuk pelatihan bertahap seperti di notebook, gunakan `--epochs 8 --head-epochs 3 --head-learning-rate 0.002`. Tiga epoch pertama melatih CTC head. Sisa epoch memakai `--learning-rate` dan kebijakan `--encoder` yang dipilih. Matriks E2/E3 membandingkan metrik setelah tahap CTC head saat opsi ini aktif. Saat melanjutkan run lama, sertakan `--model` sesuai dengan `run.json`.

CTC head diinisialisasi dengan vocabulary karakter dari training split. Blank token menggunakan `[PAD]` dengan ID 0. _Greedy decoder_ memilih token dengan skor tertinggi pada setiap frame, menghapus pengulangan berurutan, lalu menghilangkan blank token. [Wav2Vec2 documentation](https://huggingface.co/docs/transformers/en/model_doc/wav2vec2) dan [PyTorch CTCLoss](https://docs.pytorch.org/docs/stable/generated/torch.nn.CTCLoss.html).

Training menggunakan AdamW, gradient accumulation, gradient clipping, dan gradient checkpointing. Validation WER menjadi metrik utama untuk memilih checkpoint. CER dan validation loss digunakan sebagai _tie-breaker_.

Versi dependensi utama tercantum pada [requirements-fine-tuning.txt](../../requirements-fine-tuning.txt).

## Notebook eksperimen

Pipeline Anggota 1 sampai 5 juga tersedia dalam [notebooks/asr_experiment_pipeline.ipynb](../../notebook/asr_experiment_pipeline.ipynb). Notebook memanggil modul proyek untuk EDA, preprocessing, tokenizer, pelatihan, evaluasi, dan demo. Flag pada sel konfigurasi mengatur tahap yang dijalankan.

## Validasi pipeline

Manifest hasil preprocessing memuat 2.164 pasangan audio dan transkripsi. Seluruh audio keluaran menggunakan format mono PCM16 pada 16 kHz. Data terbagi menjadi 1.499 rekaman training, 354 validation, dan 311 test dengan _speaker-independent split_.

Vocabulary berisi 29 token dan dibangun dari training split. Pemeriksaan _round-trip tokenizer_ dan pemeriksaan panjang input CTC tidak menemukan pelanggaran. Empat unit test mencakup pemuatan ulang checkpoint, matriks E2 dan E3, validasi speaker split, serta CTC decoding pada batch dengan padding.

## Eksperimen E2 dan E3

Konfigurasi, riwayat validasi, dan ringkasan E2/E3 untuk checkpoint MMS-300M delapan epoch tersedia pada [hasil fine-tuning MMS-300M](results/mms-300m-staged-v1/README.md).

### Pilot lokal dengan wav2vec2-base

E2 membandingkan learning rate `1e-4`, `3e-5`, dan `1e-5` dengan feature encoder dalam kondisi _frozen_. E3 membandingkan feature encoder _frozen_ dan _unfrozen_ menggunakan learning rate terbaik dari E2. Eksperimen pilot menggunakan 48 rekaman training dan 24 validation, seed 42, dua epoch, batch size 1, gradient accumulation 4, serta Apple MPS.

| Eksperimen | Learning rate | Feature encoder | Epoch | Training loss | Validation loss | Validation WER | Validation CER |
| ---------- | ------------: | --------------- | ----: | ------------: | --------------: | -------------: | -------------: |
| E2         |        `1e-4` | Frozen          |     2 |        3,2612 |          3,0637 |           100% |           100% |
| E2         |        `3e-5` | Frozen          |     2 |        4,4318 |          3,3627 |           100% |           100% |
| E2 dan E3  |        `1e-5` | Frozen          |     1 |       12,7037 |          9,3809 |           100% |         96,62% |
| E3         |        `1e-5` | Unfrozen        |     1 |       12,5704 |          9,1364 |           100% |         98,68% |

Validation WER tetap 100% pada seluruh konfigurasi. Pada learning rate `1e-5`, konfigurasi _frozen_ menghasilkan validation CER terendah sebesar 96,62% pada epoch pertama dan dipilih sebagai checkpoint pilot. Perbedaan ini perlu dibaca dengan mempertimbangkan ukuran subset dan penggunaan satu seed.

Checkpoint pilot terpilih menghasilkan WER 99,97% dan CER 96,49% pada 311 rekaman test.
