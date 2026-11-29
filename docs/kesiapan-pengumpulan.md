# Kesiapan pengumpulan

Pemeriksaan ini mencocokkan isi repositori dengan keluaran yang diminta pada tugas besar.

| Keluaran | Lokasi atau tautan | Status | Catatan |
| --- | --- | --- | --- |
| Kode preprocessing | `src/preprocessing/`, `src/tokenizer/` | Lengkap | Pipeline audio, transkripsi, dan kosakata tersedia. |
| Kode pelatihan atau fine-tuning | `src/models/`, `src/training/`, `experiments/fine_tuning/` | Lengkap | Konfigurasi MMS-1B, CTC, penyimpanan checkpoint, resume, dan eksperimen tersedia. |
| Kode inferensi dan decoding | `src/inference/`, `src/demo/` | Lengkap | CLI inferensi dan demo Gradio tersedia. |
| Kode evaluasi | `src/evaluation/` | Lengkap | WER, CER, alignment, dan analisis kesalahan tersedia. |
| README penggunaan | `README.md` | Lengkap | Instalasi, demo, evaluasi ulang, eksperimen, dan batasan dijelaskan. |
| Model dan checkpoint | [Output Speech ASR 5.0](https://www.kaggle.com/code/rusminnurwadin/speech-asr-5-0/output) | Tersedia melalui tautan | Bobot besar tidak disimpan di Git. |
| Notebook utama | `notebooks/speech-asr 5.0.ipynb` dan [Kaggle](https://www.kaggle.com/code/rusminnurwadin/speech-asr-5-0/notebook) | Lengkap | Notebook utama memiliki keluaran sel. |
| Notebook pembanding | [ASR MMS-1B](https://www.kaggle.com/code/naylazahira9/asr-mms-1b), [Speech ASR 2.0](https://www.kaggle.com/code/rusminnurwadin/speech-asr-2-0) | Tersedia melalui tautan | Dicantumkan sebagai alternatif eksperimen. |
| Dataset, transkripsi, dan metadata | `data/` dan [Google Drive](https://drive.google.com/file/d/1oW_2kR1rMIltoDMmbys3-8f0W2HJRr-C/view?usp=sharing) | Lengkap | Audio mentah dan arsip dataset diakses melalui tautan. |
| Pembagian train, validation, dan test | `data/splits/`, `data/preprocessed/` | Lengkap | Split bersifat speaker-independent. |
| Hasil eksperimen | `experiments/fine_tuning/results/`, `experiments/error_analysis/results/` | Lengkap | E1 sampai E5, evaluasi akhir, contoh transkripsi, dan grafik tersedia. |
| Benchmark inferensi | `experiments/inference_efficiency/results/` dan output Speech ASR 5.0 | Lengkap | E6 pada laporan memakai MMS-300M di CUDA. |
| Laporan final | Di luar repositori | Sengaja tidak disertakan | Laporan akan memuat tautan ke repositori ini. |

Repositori tidak menyimpan audio mentah, bobot model besar, atau laporan final. Ketiganya tersedia melalui tautan atau diserahkan pada media yang ditentukan untuk pengumpulan.

Tiga penanda `[PERLU DATA]` pada bagian reproduksibilitas laporan final dapat diisi dengan tautan berikut:

- Korpus K04 dan K08: [Google Drive](https://drive.google.com/file/d/1oW_2kR1rMIltoDMmbys3-8f0W2HJRr-C/view?usp=sharing).
- Notebook pelatihan dan evaluasi: [Speech ASR 5.0](https://www.kaggle.com/code/rusminnurwadin/speech-asr-5-0/notebook).
- Model dan paket inferensi: [Output Speech ASR 5.0](https://www.kaggle.com/code/rusminnurwadin/speech-asr-5-0/output).
