# Product Backlog — Inference & Integration

Fokus: menjalankan model ASR untuk satu atau banyak audio, demo, integrasi komponen, dokumentasi, dan benchmark inference. Input audio harus mengikuti kontrak preprocessing; keluaran memuat transkripsi dan konfigurasi model.

## PBI-II-01 — Loader model untuk inference

**Prioritas:** P0 · **Target pipeline:** 25/11/2026 · **Berkas:** `src/inference/load_model.py`

Muat checkpoint hasil fine-tuning beserta konfigurasi model dan tokenizer yang cocok.

**Kriteria penerimaan**
- Loader memvalidasi keberadaan dan kompatibilitas checkpoint, konfigurasi, dan vocabulary.
- Mendukung device yang tersedia dan memberi pesan jelas bila fallback diperlukan.
- Prediksi reproducible dengan konfigurasi decoding yang tercatat.

## PBI-II-02 — Transkripsi satu audio dan batch

**Prioritas:** P0 · **Target pipeline:** 25/11/2026 · **Berkas:** `src/inference/transcribe.py`, `src/inference/batch_inference.py`

Sediakan API transkripsi single-file dan batch yang menggunakan preprocessing serta decoding yang sama.

**Kriteria penerimaan**
- Menerima WAV yang valid dan menghasilkan teks; kasus input salah ditangani dengan pesan yang jelas.
- Batch menjaga pasangan path, hasil, dan error per file.
- Parameter decoding dan preprocessing dapat diketahui/dikonfigurasi.

## PBI-II-03 — Demo dan integrasi pipeline

**Prioritas:** P1 · **Target pipeline:** 25/11/2026 · **Berkas:** `src/demo/app.py`, `src/demo/components.py`

Integrasikan input audio, pemrosesan, inference, dan tampilan transkripsi untuk demonstrasi tugas.

**Kriteria penerimaan**
- Pengguna dapat memasukkan audio Sundanese dan melihat hasil transkripsi.
- Error input/model disampaikan dengan jelas, tanpa menghentikan sesi demo.
- Demo menggunakan model dan tokenizer proyek yang sama dengan pipeline evaluasi.

## PBI-II-04 — Eksperimen E6: efisiensi inference

**Prioritas:** P1 · **Target eksperimen & laporan:** 27/11/2026 · **Berkas:** `experiments/inference_efficiency/`, `benchmark.py`

Ukur waktu inference untuk audio dengan durasi berbeda, throughput, dan real-time factor (RTF).

**Kriteria penerimaan**
- Protokol benchmark, device, batch size, warm-up, jumlah pengulangan, dan kondisi model dicatat.
- Durasi audio, waktu inference, throughput, dan RTF dilaporkan untuk tiap kondisi.
- Hasil membedakan waktu pemuatan model dari waktu transkripsi bila keduanya diukur.
- Analisis menjelaskan batas penggunaan hasil benchmark pada perangkat yang diuji.

## PBI-II-05 — README dan dokumentasi menjalankan proyek

**Prioritas:** P1 · **Target laporan:** 27/11/2026 · **Berkas:** `README.md`

Dokumentasikan instalasi, sumber data/manifest, preprocessing, training/inference, evaluasi, demo, benchmark, dan referensi eksternal.

**Kriteria penerimaan**
- Perintah untuk menjalankan pipeline inti ditulis berurutan dan kebutuhan dependency/perangkat dijelaskan.
- Nama/versi checkpoint, konfigurasi, sumber, dan referensi library/model dicantumkan.
- Dokumentasi mencakup integrasi kontribusi seluruh fokus dan batasan yang diketahui.
- Instruksi demo dapat diikuti dari checkout proyek yang bersih dengan data/model yang tersedia.

