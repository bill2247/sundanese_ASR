# Protokol pembanding MMS-1B

Dokumen ini mencatat protokol prototipe. Pelatihan model utama pada laporan mengikuti [protokol Speech ASR 5.0](mms_refinement.md).

Notebook pembanding [ASR MMS-1B](https://www.kaggle.com/code/naylazahira9/asr-mms-1b) menerima `sundanese_asr_mms_1b.zip` dan `dataset.zip` yang memuat K04 dan K08. Notebook ini menjadi alternatif pertama. Eksperimen utama memakai [Speech ASR 5.0](https://www.kaggle.com/code/rusminnurwadin/speech-asr-5-0/notebook), sedangkan alternatif kedua adalah [Speech ASR 2.0](https://www.kaggle.com/code/rusminnurwadin/speech-asr-2-0). Dataset tersedia di [Google Drive](https://drive.google.com/file/d/1oW_2kR1rMIltoDMmbys3-8f0W2HJRr-C/view?usp=sharing). Aktifkan GPU dan akses internet untuk mengunduh checkpoint pralatih, lalu jalankan semua sel dalam satu sesi. Notebook mengekstrak arsip dan menyimpan keluaran melalui direktori `asr-output`. MMS-1B-All diunduh ke direktori sementara untuk inferensi.

Konfigurasi bawaan menjalankan seluruh eksperimen. Tuning memakai sembilan kandidat dengan tiga epoch, 256 ujaran latih, dan 192 ujaran validasi per kandidat. Pelatihan utama serta pembanding jumlah data masing-masing menjalani sepuluh epoch dan dinilai pada set validasi lengkap. Pada sistem dengan dua GPU CUDA, pelatihan pembanding berjalan berurutan di GPU kedua bersamaan dengan pelatihan utama di GPU pertama. Durasi bergantung pada perangkat, unduhan, dan penyimpanan. Checkpoint terbaik dan riwayat epoch disimpan. Gunakan `SAVE_TRAINING_STATE = True` jika status optimizer diperlukan untuk melanjutkan training di ruang kerja yang sama.

Pembagian data berdasarkan penutur diperiksa sebelum pelatihan. Audio masuk sebagai WAV mono 16 kHz PCM16. Kosakata CTC dibuat dari transkrip latih, dan konfigurasi serta checkpoint dipilih dengan WER validasi. CER dan loss digunakan bila hasil sebelumnya seri.

| Evaluasi | Protokol |
| --- | --- |
| ASR siap pakai | Bandingkan MMS-1B-All dengan adaptor Sunda `sun` dan MMS-1B yang diadaptasi pada K04 dan K08. Keduanya dievaluasi pada set uji dengan decoding greedy CTC dan normalisasi teks yang sama. |
| Laju belajar | Bandingkan `1e-5`, `3e-5`, dan `1e-4` pada subset latih dan set validasi yang sama. |
| Ekstraktor konvolusional | Bandingkan *frozen* dan *unfrozen* pada laju belajar terpilih. |
| Kedalaman, jadwal, dan regularisasi | Bandingkan 8, 12, dan 16 blok Transformer teratas, jadwal linier dan konstan, serta *weight decay* 0,01 dan 0,05. |
| Jumlah data | Bandingkan 25%, 50%, dan 100% data latih dengan validasi dan uji tetap. Subset kecil merupakan bagian dari subset yang lebih besar. |
| Normalisasi teks | Ukur WER/CER untuk beberapa preset pada prediksi yang sama. Normalisasi baku dipakai untuk hasil utama. |
| Efisiensi inferensi | Ukur latensi, RTF, dan throughput pada audio uji mentah. |

Uji augmentasi kecepatan memakai split latih. Uji normalisasi audio membandingkan penyeragaman kanal dan laju sampel dengan preprocessing proyek pada satu checkpoint yang sama. Skor uji dipakai untuk pelaporan. Audit urutan klip memakai prediksi pada validasi untuk memprioritaskan pemeriksaan audio dan transkrip.

Metadata kandidat tersimpan di `asr-output/<nama-run>/experiments/tuning`. Untuk menggunakan hasil tuning yang sudah tersimpan, isi `PILOT_REUSE_DIR` dengan jalur direktorinya. Konfigurasi dan manifest diperiksa sebelum hasil digunakan kembali. Untuk menghasilkan metadata tuning saja, aktifkan `TUNING_ONLY`.

## Artefak

- `asr-evaluation.zip` memuat prediksi uji, referensi, metadata, penyelarasan kata dan karakter, serta WER/CER.
- `asr-inference.zip` memuat checkpoint, tokenizer, konfigurasi, dan WAV uji olahan.
- `asr-report.zip` memuat ringkasan, tabel, grafik, serta hasil eksperimen.

Ekstrak arsip inferensi ke direktori proyek untuk menjalankan demonstrasi.

```sh
python -m src.demo.app --checkpoint asr-inference/best --manifest asr-inference/data/test.csv --device auto
```

## Rujukan dan pengumpulan

Rujukan dan versi model dicantumkan pada notebook dan metadata run. Checkpoint [MMS-1B](https://huggingface.co/facebook/mms-1b) dan [MMS-1B-All](https://huggingface.co/facebook/mms-1b-all) dirilis dengan lisensi CC BY-NC 4.0.

Korpus Fase 1 K04 dan K08 tersedia di [Google Drive](https://drive.google.com/file/d/1oW_2kR1rMIltoDMmbys3-8f0W2HJRr-C/view?usp=sharing). Output model dan arsip inferensi tersedia pada [output Speech ASR 5.0](https://www.kaggle.com/code/rusminnurwadin/speech-asr-5-0/output). Sertakan laporan dan materi presentasi serta pastikan pengajar dapat membuka [repositori proyek](https://github.com/bill2247/sundanese_ASR).
