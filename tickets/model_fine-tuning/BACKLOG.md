# Product Backlog — Model & Fine-tuning

Fokus: fine-tuning wav2vec 2.0 dengan CTC pada data Sundanese. Model menerima output preprocessing/tokenizer yang konsisten dan manifest split speaker-independent.

## PBI-MF-01 — Konfigurasi model dan pretrained checkpoint

**Prioritas:** P0 · **Target pipeline:** 24/11/2026 · **Berkas:** `src/models/load_pretrained.py`, `src/models/model_config.py`

Pilih dan dokumentasikan checkpoint wav2vec 2.0, versi library, konfigurasi, sumber unduhan, dan lisensi/referensi.

**Kriteria penerimaan**
- Identitas checkpoint, konfigurasi, dan versi dependency tersimpan.
- Loader menangani kegagalan unduh/ketidakcocokan konfigurasi dengan pesan jelas.
- Vocabulary tokenizer proyek terhubung konsisten ke output CTC.
- Referensi sumber model/kode eksternal tersedia untuk laporan.

## PBI-MF-02 — Wav2vec 2.0 dengan CTC head

**Prioritas:** P0 · **Target pipeline:** 24/11/2026 · **Berkas:** `src/models/wav2vec_ctc.py`

Bangun model ASR dari pretrained encoder dan CTC head untuk vocabulary proyek.

**Kriteria penerimaan**
- Model menerima batch waveform/label dari pipeline data dan menghasilkan logits/loss CTC.
- Padding/attention mask dan panjang input-output ditangani dengan benar.
- Model dapat disimpan dan dimuat kembali dengan konfigurasi serta tokenizer yang sama.

## PBI-MF-03 — Training, validasi, logging, dan checkpoint

**Prioritas:** P0 · **Target pipeline:** 24/11/2026 · **Berkas:** `src/training/train.py`, `src/training/trainer.py`, `src/training/callbacks.py`, `src/training/save_checkpoint.py`

Implementasikan loop fine-tuning dengan evaluasi validation, pencatatan konfigurasi/training behavior, dan penyimpanan checkpoint.

**Kriteria penerimaan**
- Seed, optimizer, learning rate, batch size, epoch, gradient accumulation, dan konfigurasi terkait dicatat.
- Training dan validation menggunakan split yang benar; test tidak dipakai memilih checkpoint.
- Loss/metric per epoch dan checkpoint terbaik tersimpan.
- Training dapat dilanjutkan atau kegagalan sumber daya dijelaskan tanpa menghilangkan hasil yang sudah tersimpan.

## PBI-MF-04 — Eksperimen E2: learning rate

**Prioritas:** P1 · **Target eksperimen & laporan:** 27/11/2026 · **Direktori:** `experiments/fine_tuning/`

Bandingkan learning rate 1e-4, 3e-5, dan 1e-5 dengan kondisi lain dibuat sama.

**Kriteria penerimaan**
- Setiap run memiliki konfigurasi dan hasil yang dapat ditelusuri.
- Kondisi data, seed, model, serta parameter selain learning rate dibuat sebanding.
- Hasil validation dan evaluasi akhir yang disepakati dilaporkan bersama training behavior.
- Analisis menyebutkan keterbatasan komputasi atau run yang tidak selesai.

## PBI-MF-05 — Eksperimen E3: strategi feature encoder

**Prioritas:** P1 · **Target eksperimen & laporan:** 27/11/2026 · **Direktori:** `experiments/fine_tuning/`

Bandingkan feature encoder frozen dan unfrozen.

**Kriteria penerimaan**
- Status freeze/unfreeze terverifikasi dan dicatat untuk tiap run.
- Parameter lain dibuat sebanding sejauh memungkinkan dan setiap penyimpangan dicatat.
- Hasil WER/CER serta training behavior dirangkum dan dianalisis.

