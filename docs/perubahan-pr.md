# Perubahan untuk pull request

Tabel ini menjelaskan perubahan yang disiapkan untuk pengumpulan dan alasan setiap kelompok berkas diubah.

| Berkas atau kelompok berkas | Perubahan | Alasan |
| --- | --- | --- |
| `README.md` | Menyusun ulang dokumentasi hasil final, cara menjalankan demo, tautan notebook utama dan pembanding, tautan dataset, eksperimen, serta batasan. | Memudahkan pemeriksa menemukan model, data, cara menjalankan sistem, dan hasil terukur. |
| `docs/kesiapan-pengumpulan.md` | Menambahkan daftar periksa keluaran tugas dan status artefaknya. | Menunjukkan secara eksplisit bahwa setiap keluaran tersedia, ditautkan, atau sengaja berada di luar repo. |
| `docs/perubahan-pr.md` | Menambahkan tabel perubahan dan justifikasi. | Memberi konteks review untuk setiap perubahan pada PR. |
| `docs/figures/` | Menambahkan diagram arsitektur, gambar demo, dan grafik ringkasan. | Menyediakan artefak visual yang dirujuk dokumentasi dan laporan. |
| `docs/mms_1b_pipeline.md`, `docs/mms_refinement.md` | Mendokumentasikan pipeline MMS-1B, seleksi konfigurasi, dan protokol reproduksi. | Menjelaskan metode yang dipakai serta cara menelusuri hasil. |
| `data/curation/s08_realignment.csv` | Menyertakan koreksi pasangan referensi uji. | Menjaga evaluasi akhir dapat ditelusuri. |
| `data/*` pada manifest dan split | Memperbarui manifest hasil kurasi dan pembagian data. | Menyamakan metadata, koreksi transkripsi, dan evaluasi dengan run final. |
| `src/evaluation/`, `src/models/`, `src/training/` | Memperbarui evaluasi, konfigurasi model, fine-tuning bertahap, augmentasi, checkpoint, dan strategi penghentian. | Mendukung pipeline model utama dan eksperimen final. |
| `experiments/error_analysis/` dan `experiments/fine_tuning/` | Menambahkan kode eksperimen serta hasil E1 sampai E5, evaluasi, grafik, riwayat, dan notebook `notebooks/speech-asr 5.0.ipynb`. | Menyediakan bukti eksperimen dan artefak notebook utama di repo. |
| `experiments/fine_tuning/results/mms-1b-refinement/experiments/e2_laju_belajar.md`, `e3_ekstraktor.md` | Menambahkan laporan terpisah untuk E2 dan E3 berdasarkan metrik validasi pada `e2_e3.json`. | Menyamakan dokumentasi E2 dan E3 dengan eksperimen lain serta memudahkan pemeriksaan metode dan hasil. |
| `experiments/inference_efficiency/results/mms-1b-cpu.json` | Menyimpan benchmark tambahan inferensi. | Melengkapi dokumentasi efisiensi tanpa mengubah acuan E6 pada laporan, yaitu MMS-300M di CUDA. |
| `tickets/`, `spesifikasi.md`, `pembagian_tugas.md` | Menghapus backlog internal, salinan spesifikasi, dan pembagian kerja internal. | Menjaga repo pengumpulan berisi artefak proyek dan dokumentasi pengguna, tanpa catatan kerja internal. |
| `.gitignore` | Mengabaikan audio, checkpoint besar, arsip model, cache, dan keluaran run lokal. | Mencegah artefak berukuran besar atau sementara masuk ke repo. |

Laporan final sengaja tidak disalin ke repositori. README dan daftar periksa mengarahkan pemeriksa ke notebook, dataset, output model, dan hasil yang diperlukan.
