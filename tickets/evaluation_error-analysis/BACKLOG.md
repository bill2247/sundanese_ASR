# Product Backlog — Evaluation & Error Analysis

Fokus: evaluasi model ASR dengan WER/CER, perbandingan hasil eksperimen, dan analisis kesalahan. Evaluasi menggunakan split test speaker-independent yang ditetapkan Data Integration serta normalisasi yang dikonfigurasi Preprocessing.

## PBI-EA-01 — Hitung WER dan CER

**Prioritas:** P0 · **Target pipeline:** 25/11/2026 · **Berkas:** `src/evaluation/calculate_wer.py`, `src/evaluation/calculate_cer.py`

Implementasikan metrik utama sesuai spesifikasi dan aturan normalisasi yang dapat dipilih.

**Kriteria penerimaan**
- Metrik dihitung per ujaran dan agregat dataset; denominator dan perilaku referensi kosong dijelaskan.
- Referensi/prediksi disejajarkan melalui ID record, bukan urutan file semata.
- Hasil dapat direproduksi dan konfigurasi normalisasi tercatat.

## PBI-EA-02 — Alignment dan klasifikasi kesalahan

**Prioritas:** P1 · **Target pipeline:** 25/11/2026 · **Berkas:** `src/evaluation/align_transcripts.py`, `src/evaluation/classify_errors.py`

Bangun alignment token referensi-prediksi dan ringkasan substitusi, deletion, insertion, serta kata yang sering salah.

**Kriteria penerimaan**
- Alignment per record dapat ditelusuri ke referensi, prediksi, speaker, durasi, dan source ID.
- Kategori S/D/I dihitung konsisten dengan metrik.
- Ringkasan kesalahan dapat difilter menurut speaker, durasi, sumber, dan kualitas audio bila metadata tersedia.

## PBI-EA-03 — Evaluasi model utama dan tabel perbandingan

**Prioritas:** P0 · **Target pipeline:** 25/11/2026 · **Berkas:** `src/evaluation/evaluate.py`, `experiments/error_analysis/`

Jalankan evaluasi model utama pada test dan rangkum hasil eksperimen anggota lain dengan protokol sebanding.

**Kriteria penerimaan**
- Setiap hasil mencantumkan checkpoint, split, tokenizer/normalisasi, dan konfigurasi decoding.
- WER/CER test dilaporkan bersama jumlah ujaran yang dievaluasi.
- Perbandingan tidak mencampur hasil dari split atau aturan normalisasi berbeda tanpa penjelasan.
- Jika baseline pretrained ASR valid tersedia, E1 membandingkan baseline dan fine-tuned pada data/test/protokol sama; jika tidak, alasan tidak dijalankan dicatat.

## PBI-EA-04 — Analisis kesalahan dan contoh transkripsi

**Prioritas:** P1 · **Target analisis & laporan:** 27/11/2026

Pilih contoh hasil pengenalan dan analisis pengaruh kata umum, variasi dialek/aksen, speaker, durasi, kualitas audio/noise, kata jarang, serta perbedaan ujaran dan ejaan.

**Kriteria penerimaan**
- Laporan memuat beberapa pasangan referensi-prediksi beserta WER/CER dan tipe kesalahan.
- Analisis didukung contoh/data hasil alignment; keterbatasan sampel dinyatakan.
- Implikasi linguistik Sundanese dan keterbatasan model dijelaskan tanpa klaim yang tidak didukung data.

