## **IF4071 Pemrosesan Ucapan** 

## **Semester 1 2026/2027** 

**Pembangunan Sistem Pengenal Ucapan Bahasa Daerah Indonesia** 

# **1. Tujuan Tugas** 

Pada Fase 1, setiap kelompok telah mengumpulkan korpus suara bahasa daerah Indonesia. Pada Fase 2, setiap kelompok melanjutkan pekerjaan tersebut dengan membangun sistem Automatic Speech Recognition (ASR) untuk mengenali ucapan dan menghasilkan transkripsi dalam bahasa daerah yang telah dipilih. 

Setiap kelompok harus menerapkan salah satu teknik pemodelan ASR yang dibahas dalam perkuliahan, melakukan eksperimen, dan mengevaluasi kinerja model menggunakan korpus yang telah dikumpulkan. 

Tujuan tugas ini adalah: 

1. Memahami penerapan berbagai pendekatan pemodelan untuk ASR. 

2. Mengimplementasikan model ASR menggunakan korpus bahasa daerah. 3. Melakukan eksperimen dan analisis terhadap hasil pengenalan ucapan. 

4. Membandingkan kinerja berbagai teknik pemodelan ASR. 

5. Memahami tantangan pembangunan ASR untuk bahasa daerah dengan sumber daya data yang terbatas ( _low-resource languages_ ). 

# **2. Ketentuan Kelompok** 

1. Menggunakan kelompok yang sama dengan Tugas Besar Fase 1 (Pengumpulan Korpus Suara Bahasa Daerah). 

2. Menggunakan bahasa daerah dan korpus yang telah dikumpulkan oleh kelompok masing-masing dan kelompok lain yang memilih teknik pemodelan yang sama. 

3. Setiap kelompok memilih satu teknik pemodelan utama dari daftar yang disediakan. 

4. Setiap teknik pemodelan harus dipilih oleh minimal dua kelompok dengan bahasa daerah yang sama agar hasil eksperimen dapat dibandingkan. 

5. Pemilihan teknik dilakukan dengan koordinasi dengan seluruh anggota kelas dan dikoordinasikan oleh ketua kelas. 

6. Setiap kelompok wajib melakukan implementasi, eksperimen, evaluasi, dan analisis hasil. 

# **3. Pilihan Teknik Pemodelan** 

Setiap kelompok memilih salah satu teknik berikut. 

|**No**<br>**.**|**Teknik Pemodelan**|**Deskripsi**|
|---|---|---|
|1|End-to-End<br>ASR<br>dengan CTC|Memetakan rangkaian fitur audio langsung menjadi<br>urutan karakter atau token teks menggunakan CTC.|
|2|wav2vec 2.0|Menggunakan<br>pretrained<br>self-supervised<br>speech<br>representation dan melakukan fine-tuning untuk ASR<br>menggunakan CTC.|
|3|HuBERT|Menggunakan<br>pretrained<br>speech<br>representation<br>berbasis masked prediction of hidden units dan<br>melakukan fine-tuning untuk ASR menggunakan CTC.|
|4|Whisper|Menggunakan model Transformer encoder-decoder<br>untuk menghasilkan transkripsi. Dapat menggunakan<br>model pretrained secara langsung atau melakukan<br>fine-tuning jika memungkinkan.|
|5|Qwen-Audio/<br>Audio-Language<br>Model|Mengeksplorasi kemampuan model audio-language<br>untuk<br>melakukan<br>pengenalan<br>ucapan<br>atau<br>menghasilkan transkripsi bahasa daerah.|



## **Catatan:** 

- Implementasi tidak harus membangun seluruh arsitektur dari awal. Kelompok diperbolehkan menggunakan pretrained model dan library yang telah tersedia. 

- Untuk wav2vec 2.0 dan HuBERT, eksperimen utama diarahkan pada fine-tuning menggunakan data bertranskrip dari korpus kelompok. 

- Untuk Whisper dan Qwen-Audio, penggunaan model pretrained diperbolehkan untuk dibandingkan dengan hasil fine-tuning menggunakan data bertranskrip dari korpus kelompok. Kelompok harus menjelaskan konfigurasi model dan cara penggunaannya. 

- Untuk GMM-HMM dan Hybrid HMM-DNN, kelompok harus menjelaskan implementasi dan integrasi komponen model yang digunakan. 

- Jika terdapat keterbatasan teknis dalam implementasi suatu metode, kelompok harus menjelaskan kendala dan alternatif eksperimen yang dilakukan. 

# **4. Data dan Persiapan Eksperimen** 

Gunakan korpus yang telah dikumpulkan pada Fase 1 dengan ketentuan: 

- Audio dalam format WAV. 

- Sampling rate 16 kHz. 

- Mono, 16-bit. 

- Memiliki transkripsi yang sesuai dengan audio. 

- Metadata dan identitas penutur tersedia. 

- Rekaman telah melalui proses quality control. 

# **A. Pembagian data** 

Kelompok harus membagi data menjadi: 

1. Training set: digunakan untuk melatih atau melakukan fine-tuning model. 2. Validation set: digunakan untuk memantau proses pelatihan dan memilih konfigurasi model. 

3. Testing set: digunakan untuk mengevaluasi kinerja akhir model. 

Pembagian data harus memperhatikan identitas penutur ( _speaker-independent split_ ). Penutur pada testing set tidak boleh digunakan dalam training set. 

Karena jumlah penutur relatif terbatas, kelompok harus menjelaskan strategi pembagian data yang digunakan dan keterbatasannya. Misal menggunakan n-fold cross validation. 

# **B. Preprocessing** 

Kelompok dapat melakukan preprocessing sesuai kebutuhan metode, misalnya: 

- Resampling audio jika diperlukan. 

- Normalisasi audio. 

- Voice activity detection (VAD), jika diperlukan. 

- Ekstraksi fitur MFCC atau log-Mel spectrogram. 

- Tokenisasi transkripsi. 

- Penyesuaian vocabulary atau tokenizer untuk bahasa daerah. 

Semua preprocessing harus dijelaskan dalam laporan. 

# **5. Eksperimen dan Evaluasi** 

Setiap kelompok wajib melakukan eksperimen untuk membangun dan mengevaluasi model ASR. 

# **A. Implementasi Model** 

Jelaskan: 

- Arsitektur atau pretrained model yang digunakan. 

- Library dan framework yang digunakan. 

Contoh library dan framework: 

   - PyTorch 

   - TensorFlow / Keras 

   - Hugging Face Transformers 

   - Hugging Face Datasets 

   - SpeechBrain 

   - ESPnet 

   - Kaldi 

   - torchaudio 

   - librosa 

   - scikit-learn 

- Parameter atau konfigurasi model. 

- Preprocessing audio. 

- Metode pelatihan atau fine-tuning. 

- Strategi decoding dan konfigurasi inferensi. 

## **Ketentuan penggunaan library dan framework:** 

1. Semua library, framework, pretrained model, dan kode sumber eksternal harus dicantumkan referensinya. 

2. Cantumkan nama model, versi, sumber unduhan, dan konfigurasi yang digunakan. 

3. Jika menggunakan kode dari GitHub atau repository lain, cantumkan URL repository dan bagian kode yang digunakan. 

4. Kelompok harus memahami dan mampu menjelaskan cara kerja model yang digunakan. 

5. Penggunaan library tidak menggantikan kewajiban melakukan eksperimen, evaluasi, dan analisis. 

6. Kelompok tidak diperkenankan hanya menjalankan demo atau mengambil hasil dari aplikasi ASR tanpa melakukan eksperimen sendiri yang dapat dipertanggungjawabkan. 

# **B. Eksperimen** 

Lakukan eksperimen dengan konfigurasi yang dapat dipertanggungjawabkan. 

Contoh variasi eksperimen: 

- Penggunaan fitur akustik yang berbeda. 

- Perubahan learning rate. 

- Perubahan batch size. 

- Perubahan jumlah epoch. 

- Perubahan ukuran model. 

- Perbandingan pretrained model dan model hasil fine-tuning. 

- Perbandingan hasil sebelum dan sesudah preprocessing. 

Tidak semua variasi harus dilakukan. Pilih eksperimen yang relevan dengan teknik yang digunakan. 

# **C. Evaluasi** 

- Gunakan metrik utama: _Word Error Rate (WER)_ dan _Character Error Rate (CER)_ 

- Kelompok juga harus menyajikan beberapa contoh hasil pengenalan ucapan: 

|**Audio /**<br>**Ujaran**|**Transkripsi**<br>**Referensi**|**Prediksi Model**|**WER**|**CER**|
|---|---|---|---|---|
|Audio 1|Transkripsi<br>benar|Hasil prediksi|||
|Audio 2|Transkripsi<br>benar|Hasil prediksi|||
|Audio 3|Transkripsi<br>benar|Hasil prediksi|||



Berikan analisis terhadap kesalahan yang terjadi, misalnya: 

- Kata yang sering salah dikenali. 

- Pengaruh variasi dialek atau aksen. 

- Pengaruh noise dan kualitas rekaman. 

- Pengaruh penutur pada kualitas transkripsi. 

- Kesulitan mengenali kata yang jarang muncul. 

- Perbedaan antara bahasa lisan dan bentuk penulisan. 

# **6. Output yang Dikumpulkan** 

## **Setiap kelompok mengumpulkan satu folder tugas besar yang berisi:** 

## **1. Source Code** 

- Kode preprocessing. 

- Kode training atau fine-tuning (jika dilakukan). 

- Kode inferensi atau decoding. 

- Kode evaluasi. 

- README untuk menjalankan program. 

## **2. Model** 

- Model hasil pelatihan atau fine-tuning, jika memungkinkan. 

- Jika ukuran model terlalu besar, sertakan link penyimpanan model. 

- Jika menggunakan pretrained model tanpa fine-tuning sebagai pembanding, cantumkan nama dan konfigurasi model. 

## **3. Dataset** 

- Link repository korpus Fase 1. 

- File transkripsi dan metadata yang digunakan. 

- Dokumentasi pembagian training, validation, dan testing. 

## **4. Laporan** 

Laporan minimal mencakup: 

1. Pendahuluan dan tujuan. 

2. Deskripsi korpus bahasa daerah. 

3. Teknik pemodelan ASR yang dipilih. 

4. Arsitektur dan konfigurasi model. 

5. Implementasi dan preprocessing. 

6. Skenario eksperimen. 

7. Hasil dan evaluasi. 

8. Analisis kesalahan. 

9. Kesimpulan dan keterbatasan. 

10. Saran Perbaikan. 

11. Referensi. 

12. Link ke repository **folder tugas besar** dalam bentuk Link repository GitHub. Link ini harus dapat diakses oleh dosen. 

# **7. Pembagian Tugas dalam Kelompok** 

Setiap kelompok terdiri dari lima mahasiswa. Contoh Pembagian tanggung jawab:: 

|**Anggota**|**Tanggung Jawab**|
|---|---|
|Mahasiswa 1|●Membaca dan memahami referensi.<br>●Koordinator, persiapan data, dan pembagian dataset|
|Mahasiswa 2|●Membaca dan memahami referensi.<br>●Preprocessing dan implementasi model|
|Mahasiswa 3|●Membaca dan memahami referensi.<br>●Training / fine-tuning dan konfigurasi eksperimen|
|Mahasiswa 4|●Membaca dan memahami referensi.<br>●Evaluasi, pengukuran WER/CER, dan analisis kesalahan|
|Mahasiswa 5|●Membaca dan memahami referensi.<br>●Integrasi program, dokumentasi, laporan, dan presentasi|



Seluruh anggota tetap harus memahami keseluruhan sistem dan berkontribusi dalam pengerjaan tugas. 

# **8. Presentasi dan Demonstrasi** 

Setiap kelompok wajib mempresentasikan hasil tugas besar pada minggu ke-15. 

Materi presentasi minimal mencakup: 

1. Bahasa daerah dan karakteristik korpus yang digunakan. 

2. Teknik pemodelan ASR yang dipilih dan alasan pemilihannya. 

3. Arsitektur model dan alur kerja sistem. 

4. Implementasi dan eksperimen yang dilakukan. 

5. Hasil evaluasi WER/CER. 

6. Contoh audio dan hasil transkripsi sistem. 

7. Analisis kesalahan dan tantangan. 

8. Kesimpulan dan kemungkinan pengembangan. 

9. Demonstrasi sistem:  kelompok harus menunjukkan contoh penggunaan sistem ASR, yaitu memasukkan audio bahasa daerah dan menampilkan hasil transkripsi yang dihasilkan oleh model. 

**Setiap anggota kelompok harus memahami metode dan hasil eksperimen serta dapat menjawab pertanyaan saat presentasi.** 

# **9. Jadwal dan Pengumpulan** 

|**Kegiatan**|**Waktu**|
|---|---|
|Pemilihan<br>teknik<br>pemodelan<br>dan<br>pembagian|Sebelum<br>pelaksanaan|
|kelompok|eksperimen|
|Persiapan data dan implementasi model|Minggu ke-13–14|
|Eksperimen dan evaluasi|Minggu ke-14|
|Pengumpulan laporan dan source code melalui|Minggu ke-15|
|edunex||
|Presentasi dan demonstrasi|Minggu ke-15|



# **10. Komponen Penilaian** 

|**Komponen**|**Bobot**|
|---|---|
|Implementasi dan kesesuaian teknik pemodelan|25%|
|Eksperimen dan evaluasi model|25%|
|Analisis hasil dan kesalahan pengenalan ucapan|20%|
|Demonstrasi sistem|10%|
|Laporan dan dokumentasi|10%|
|Presentasi dan pemahaman anggota kelompok|10%|



Penilaian tidak hanya berdasarkan nilai WER terendah, tetapi juga memperhatikan ketepatan implementasi, kualitas eksperimen, analisis, dan pemahaman terhadap metode yang digunakan. 

**Selamat Mengerjakan  -** 

