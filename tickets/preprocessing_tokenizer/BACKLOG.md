# Product Backlog — Preprocessing & Tokenizer

Fokus: pemrosesan audio dan teks serta tokenizer CTC untuk transkripsi Sundanese. Input metadata mengikuti skema kanonis dari Data Integration; sumber K04/K08 mungkin berbeda, sehingga preprocessing memakai manifest kanonis, bukan asumsi format sumber.

## PBI-PT-01 — Audio loader dan pemeriksaan input

**Prioritas:** P0 · **Target pipeline:** 22/11/2026 · **Berkas:** `src/preprocessing/audio_loader.py`

Muat WAV dari manifest dengan error yang jelas untuk file hilang/rusak, dan sediakan informasi audio untuk langkah berikutnya.

**Kriteria penerimaan**
- Menghasilkan waveform dan sample rate secara konsisten serta mempertahankan keterkaitan ke record sumber.
- File gagal dimuat dilaporkan dengan path dan penyebab; tidak diam-diam dilewati.
- Menangani ekstensi/nama file yang tersedia di korpus tanpa case-sensitivity yang rapuh.

## PBI-PT-02 — Resampling dan normalisasi audio

**Prioritas:** P0 · **Target pipeline:** 22/11/2026 · **Berkas:** `src/preprocessing/resample_audio.py`, `src/preprocessing/normalize_audio.py`

Siapkan waveform mono dengan sample rate 16 kHz sesuai spesifikasi tugas dan normalisasi yang terkonfigurasi.

**Kriteria penerimaan**
- Audio keluaran memenuhi 16 kHz dan mono; penanganan input multi-kanal terdokumentasi.
- Resampling hanya dilakukan bila dibutuhkan dan tidak mengubah urutan/pasangan record.
- Kebijakan normalisasi, clipping/silence, serta parameter tercatat dan dapat direproduksi.
- Audio bermasalah menghasilkan laporan yang dapat ditindaklanjuti.

## PBI-PT-03 — Normalisasi transkrip

**Prioritas:** P0 · **Target pipeline:** 22/11/2026 · **Berkas:** `src/tokenizer/normalize_transcript.py`

Sediakan konfigurasi normalisasi teks yang eksplisit dan dapat dipakai baik saat training maupun evaluasi.

**Kriteria penerimaan**
- Kebijakan huruf besar/kecil, spasi, tanda baca, karakter Unicode, dan simbol dijelaskan.
- Teks mentah tetap tersedia; teks normalisasi disimpan terpisah.
- Transformasi deterministik dan tidak menghapus informasi linguistik tanpa konfigurasi yang jelas.

## PBI-PT-04 — Vocabulary dan tokenizer CTC

**Prioritas:** P0 · **Target pipeline:** 22/11/2026 · **Berkas:** `src/tokenizer/build_vocabulary.py`, `src/tokenizer/tokenizer.py`

Bangun vocabulary dari transkrip training yang telah dinormalisasi, termasuk blank token CTC dan aturan encode/decode.

**Kriteria penerimaan**
- Vocabulary dan konfigurasi disimpan agar model training/inference menggunakan pemetaan token yang sama.
- Encode/decode round-trip diuji pada karakter yang didukung; karakter di luar vocabulary ditangani secara eksplisit.
- Blank token, pemisah kata, dan aturan spasi sesuai kebutuhan CTC dan terdokumentasi.
- Data validation/test tidak digunakan untuk membangun vocabulary berbasis frekuensi.

## PBI-PT-05 — Pipeline preprocessing terpadu

**Prioritas:** P1 · **Target pipeline:** 22/11/2026 · **Berkas:** `src/preprocessing/preprocess_pipeline.py`

Hubungkan loader, audio processing, dan pemrosesan transkrip/token sehingga manifest dapat disiapkan konsisten untuk training/evaluasi.

**Kriteria penerimaan**
- Konfigurasi pipeline eksplisit dan output terhubung ke ID record.
- Error per record tercatat, dan ringkasan jumlah input/berhasil/gagal tersedia.
- Proses reproducible serta kompatibel dengan manifest kanonis dari beberapa sumber.

## PBI-PT-06 — Eksperimen E5: normalisasi transkrip

**Prioritas:** P1 · **Target eksperimen & laporan:** 26/11/2026 · **Direktori:** `experiments/text_normalization/`

Bandingkan beberapa konfigurasi normalisasi menggunakan prediksi model yang sama agar dampak normalisasi pada WER/CER dapat diisolasi.

**Kriteria penerimaan**
- Konfigurasi dan aturan tiap normalisasi dijelaskan.
- Referensi dan prediksi diproses dengan kebijakan yang sepadan untuk setiap kondisi.
- Model/prediksi dasar tetap sama; WER/CER setiap kondisi dilaporkan.
- Analisis mencatat perubahan skor dan contoh efek normalisasi pada teks Sundanese.

