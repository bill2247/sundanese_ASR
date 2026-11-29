# Fine-tuning wav2vec 2.0 dengan CTC

Pelatihan model utama MMS-1B mengikuti [protokol Speech ASR 5.0](../../docs/mms_refinement.md). Konfigurasi, riwayat per epoch, dan prediksi tersimpan tersedia dalam [arsip pelatihan](results/mms-1b-refinement/README.md). Gunakan laporan [E2](results/mms-1b-refinement/experiments/e2_laju_belajar.md) dan [E3](results/mms-1b-refinement/experiments/e3_ekstraktor.md) untuk perbandingan yang tercatat pada notebook final.

## Menjalankan eksperimen mandiri

Struktur data yang digunakan pipeline adalah sebagai berikut.

```text
sundanese_ASR/
├── dataset_K04/
├── dataset_K08/
└── data/
    ├── preprocessed/
    │   └── preprocessed_manifest.csv
    └── tokenizer/
```

Buat virtual environment, pasang dependensi, lalu jalankan pengujian.

```sh
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m tests.run
```

Jalankan preprocessing untuk menghasilkan audio mono PCM16 pada 16 kHz, manifest gabungan, dan tokenizer CTC.

```sh
python -m src.preprocessing.preprocess_pipeline \
  --data-root . \
  --output-dir data/preprocessed \
  --tokenizer-dir data/tokenizer
```

Jalankan matriks eksplorasi laju belajar dan pembaruan ekstraktor. Mode mandiri memakai parameter CLI, sedangkan Speech ASR 5.0 menjalankan seleksi bertahap sesuai pengaturan notebook.

```sh
python -m experiments.fine_tuning.run \
  --manifest data/preprocessed/preprocessed_manifest.csv \
  --tokenizer data/tokenizer \
  --output experiments/fine_tuning/runs/full
```

Setiap run menyimpan konfigurasi pada `run.json`, metrik per epoch pada `history.json`, dan checkpoint terbaik pada direktori `best/`. Run yang dipilih tercatat pada `results.json`.

### Pencarian konfigurasi lanjutan

`--search-plan refined` memakai laju tetap `1e-4` dengan CNN beku sebagai kontrol. Lima kandidat CNN beku diuji dengan *warmup* linear selama 5% langkah optimisasi dan penurunan linear hingga akhir tahap penyetelan. Laju puncak yang diuji ialah `1e-5`, `3e-5`, `6e-5`, `1e-4`, dan `1.5e-4`. Laju tambahan mencakup wilayah di sekitar `1e-4` untuk menguji pengaruh laju puncak dan jadwal. Kontrol dan kandidat dengan laju puncak `1e-4` dipakai untuk membandingkan kebijakan jadwal pada laju yang sama.

Strategi ekstraktor dibandingkan pada laju dan jadwal terpilih. CNN dapat tetap beku, diperbarui dengan laju yang sama, atau diperbarui pada `0.1×` laju bagian lain. Rasio tersebut menjadi kandidat untuk menguji pembaruan yang lebih kecil pada fitur akustik pralatih. Kandidat memakai subset latih, validasi, seed, dan anggaran epoch yang sama. WER validasi dipakai untuk seleksi, dengan CER dan loss sebagai pemecah seri. Seluruh epoch pilot dijalankan. [Baevski dkk. (2020)](https://arxiv.org/abs/2006.11477) · [Jadwal linear Transformers](https://huggingface.co/docs/transformers/en/main_classes/optimizer_schedules#transformers.get_linear_schedule_with_warmup)

```sh
python -m experiments.fine_tuning.run \
  --output experiments/fine_tuning/runs/refined/pilot \
  --search-plan refined --train-limit 384 --epochs 7 \
  --head-epochs 3 --head-learning-rate 0.002 --accumulation 1 --device cuda
```

Pilot lanjutan hanya menyimpan pengaturan dan metrik. Pelatihan model utama memakai seluruh split latih dan membawa `learning_rate`, `schedule`, `warmup_ratio`, `encoder`, dan `feature_learning_rate_scale` dari kandidat terpilih. Jadwal dihitung ulang untuk jumlah langkah optimisasi model utama. Untuk melanjutkan run dengan jadwal linear, gunakan jumlah epoch yang sama agar laju belajar dapat dipulihkan dari checkpoint.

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

Konfigurasi bawaan memuat `facebook/mms-1b`, model wav2vec 2.0 multibahasa yang dipralatih secara *self-supervised*. MMS-300M, wav2vec2-base, dan XLS-R 300M tersedia sebagai model pembanding. Gunakan `--model facebook/mms-300m` atau `--model facebook/wav2vec2-xls-r-300m` untuk membandingkan bobot pralatih lain. Revisi setiap model dicatat di `src/models/model_config.py`. Hasil pilot pada bagian berikut diperoleh dengan wav2vec2-base. [MMS-1B](https://huggingface.co/facebook/mms-1b) · [MMS-300M](https://huggingface.co/facebook/mms-300m) · [wav2vec2-base](https://huggingface.co/facebook/wav2vec2-base) · [XLS-R 300M](https://huggingface.co/facebook/wav2vec2-xls-r-300m)

Untuk pilot mandiri dengan satu tahap khusus kepala CTC, gunakan `--epochs 8 --head-epochs 3 --head-learning-rate 0.002`. Model utama Speech ASR 5.0 memakai satu epoch awal dan laju kepala CTC `1e-3`. [Konfigurasi pelatihan utama](results/mms-1b-refinement/training/run.json) Tiga epoch pertama melatih CTC head. Sisa epoch memakai `--learning-rate` dan kebijakan `--encoder` yang dipilih. Matriks E2/E3 membandingkan metrik setelah tahap CTC head saat opsi ini aktif. Saat melanjutkan run lama, sertakan `--model` sesuai dengan `run.json`.

CTC head diinisialisasi dengan vocabulary karakter dari training split. Blank token menggunakan `[PAD]` dengan ID 0. _Greedy decoder_ memilih token dengan skor tertinggi pada setiap frame, menghapus pengulangan berurutan, lalu menghilangkan blank token. [Wav2Vec2 documentation](https://huggingface.co/docs/transformers/en/model_doc/wav2vec2) dan [PyTorch CTCLoss](https://docs.pytorch.org/docs/stable/generated/torch.nn.CTCLoss.html).

Training menggunakan AdamW, gradient accumulation, gradient clipping, dan gradient checkpointing. Validation WER menjadi metrik utama untuk memilih checkpoint. CER dan validation loss digunakan sebagai _tie-breaker_.

Versi dependensi utama tercantum pada [requirements-fine-tuning.txt](../../requirements-fine-tuning.txt).

## Validasi pipeline

Manifest hasil prapemrosesan memuat 2.164 pasangan audio dan transkripsi. Seluruh audio keluaran menggunakan format mono PCM16 pada 16 kHz. Data terbagi menjadi 1.499 ujaran latih, 354 ujaran validasi, dan 311 ujaran uji. Setiap penutur hanya muncul pada satu set.

Kosakata CTC berisi 29 token yang dibangun dari set latih. Pengujian otomatis mencakup pemuatan checkpoint, pemrosesan audio, kesesuaian prediksi inferensi dengan evaluasi pelatihan, dan fungsi demo.

## Hasil pilot lokal dengan wav2vec2-base

Pilot ini membandingkan laju belajar `1e-4`, `3e-5`, dan `1e-5` dengan feature encoder dalam kondisi _frozen_. Uji ekstraktor membandingkan feature encoder _frozen_ dan _unfrozen_ menggunakan learning rate terbaik dari E2. Eksperimen pilot menggunakan 48 rekaman training dan 24 validation, seed 42, dua epoch, batch size 1, serta gradient accumulation 4 pada perangkat dengan MPS.

| Eksperimen | Learning rate | Feature encoder | Epoch | Training loss | Validation loss | Validation WER | Validation CER |
| ---------- | ------------: | --------------- | ----: | ------------: | --------------: | -------------: | -------------: |
| E2         |        `1e-4` | Frozen          |     2 |        3,2612 |          3,0637 |           100% |           100% |
| E2         |        `3e-5` | Frozen          |     2 |        4,4318 |          3,3627 |           100% |           100% |
| E2 dan E3  |        `1e-5` | Frozen          |     1 |       12,7037 |          9,3809 |           100% |         96,62% |
| E3         |        `1e-5` | Unfrozen        |     1 |       12,5704 |          9,1364 |           100% |         98,68% |

Validation WER tetap 100% pada seluruh konfigurasi. Pada learning rate `1e-5`, konfigurasi _frozen_ menghasilkan validation CER terendah sebesar 96,62% pada epoch pertama dan dipilih sebagai checkpoint pilot. Perbedaan ini perlu dibaca dengan mempertimbangkan ukuran subset dan penggunaan satu seed.

Pada referensi yang digunakan saat pilot, checkpoint terpilih menghasilkan WER 99,97% dan CER 96,49% pada 311 ujaran uji.
