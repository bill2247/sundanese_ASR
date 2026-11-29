## Ringkasan eksperimen

| Eksperimen | Keluaran | Status |
| --- | --- | --- |
| ASR siap pakai dan adaptasi | [perbandingan_berpasangan.json](experiments/perbandingan_berpasangan.json), [laporan E1](experiments/e1_perbandingan_model.md) | Lengkap |
| Laju belajar | [e2_e3.json](experiments/e2_e3.json), [laporan E2](experiments/e2_laju_belajar.md) | Lengkap |
| Ekstraktor konvolusional | [e2_e3.json](experiments/e2_e3.json), [laporan E3](experiments/e3_ekstraktor.md) | Lengkap |
| Jumlah data latih | [e4_data_quantity.json](experiments/e4_data_quantity.json), [laporan E4](experiments/e4_jumlah_data.md) | Lengkap |
| Normalisasi transkripsi | [e5_normalization.json](experiments/e5_normalization.json), [laporan E5](experiments/e5_normalisasi_transkripsi.md) | Lengkap |
| Efisiensi inferensi | [Laporan E6](experiments/e6_efisiensi_inferensi.md) | Lengkap |

Run Kaggle awal mencatat WER 39,40% dan CER 21,21% pada 311 ujaran dari 3 penutur uji. Setelah referensi 157 ujaran K04:S08 diselaraskan kembali, laporan final melaporkan WER 26,87% dan CER 7,38% untuk checkpoint epoch ke-21.

Kesalahan kata terdiri atas 1033 substitusi, 165 penghapusan, dan 238 penyisipan. Tabel per penutur, korpus, durasi, dan frekuensi kata tersedia di laporan evaluasi.

Model adaptasi berselisih -6.53 poin persentase WER dan -1.27 poin persentase CER dari ASR siap pakai pada ujaran yang sama. Kedua sistem memakai inisialisasi berbeda.

Dari 25% ke 100% data, WER uji berubah -4.69 dan CER -0.68 poin persentase pada epoch 8. Jumlah pembaruan optimizer per epoch berbeda mengikuti jumlah ujaran.

Pilihan normalisasi menggeser WER hingga 19.17 dan CER hingga 3.76 poin persentase pada prediksi yang sama. Hasil utama memakai normalisasi baku yang telah ditetapkan.

Laju belajar backbone dibandingkan pada epoch 12. Rentang WER validasi antar laju belajar mencapai 6.17 poin persentase.

Strategi ekstraktor konvolusional dibandingkan pada epoch 8. Pembaruan ekstraktor menggeser WER validasi -0.93 dan CER -0.55 poin persentase.

Satu seed dan sedikit penutur uji membatasi generalisasi. Perbedaan korpus, dialek, penutur, kualitas, dan topik dapat saling tumpang tindih. Dugaan salah pasangan audio dan transkripsi perlu dikonfirmasi dengan mendengarkan rekaman.
