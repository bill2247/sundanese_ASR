# Inventaris korpus bahasa Sunda

Korpus sumber terdiri atas 1.456 rekaman K04 dan 750 rekaman K08. Inventaris mencatat struktur berkas, skema anotasi, dan format WAV sebelum integrasi serta kurasi. [Statistik korpus](dataset_statistics.md)

Jalankan perintah berikut untuk memperbarui inventaris dari korpus sumber.

```bash
python -m src.data.inventory_sources
```

## Pemetaan kolom ke skema kanonis

Pemetaan berikut menghubungkan kolom sumber dengan skema manifest kanonis. Penggabungan dan normalisasi menggunakan kolom yang sesuai untuk setiap korpus.

| Kolom kanonis | K04 | K08 |
| --- | --- | --- |
| audio_file | File | File |
| transcript | Transkripsi | Transcription |
| speaker_id | `Label Speaker` (anotasi) dan `Speaker` (metadata), diverifikasi dari awalan `File` | `Speaker` (anotasi dan metadata), diverifikasi dari awalan `File` |
| language | Label Bahasa (anotasi); Language/Dialect (metadata) | Language/Dialect |
| topic | Label Topik (anotasi); Topic (metadata) | Topic |
| events | Label Kejadian Khusus | Events |

Awalan nama pada kolom `File` membantu memverifikasi ID penutur dengan metadata. Metadata K04 memuat variasi seperti `006`, `8`, dan `9`. ID penutur pada manifest kanonis mencakup ID korpus agar label yang sama pada dua korpus tetap merujuk penutur masing-masing.

## K04

Direktori sumber `dataset_K04`

### Struktur sumber

- Direktori audio: `dataset_K04/audio`; susunan subfolder: `S01` (114 WAV), `S02` (48 WAV), `S03` (83 WAV), `S04` (106 WAV), `S05` (84 WAV), `S06` (132 WAV), `S07` (115 WAV), `S08` (183 WAV), `S09` (362 WAV), `S10` (126 WAV), `S11` (103 WAV).
- Berkas anotasi: 11 CSV, 1456 baris.
- Berkas metadata: 11 CSV, 1456 baris.
- Audio WAV: 1456 berkas; ekstensi: `.WAV` (435), `.wav` (1021).
- Contoh nama audio: `S01_T01_002.WAV`, `S01_T01_003.WAV`, `S01_T01_005.WAV`, `S02_T01_001.WAV`, `S02_T01_004.WAV`, `S02_T01_007.WAV`.
- ID penutur dari awalan nama berkas: `S01` (114), `S02` (48), `S03` (83), `S04` (106), `S05` (84), `S06` (132), `S07` (115), `S08` (183), `S09` (362), `S10` (126), `S11` (103).
- Nilai kolom penutur pada anotasi: `S01`, `S02`, `S03`, `S04`, `S05`, `S06`, `S07`, `S08`, `S09`, `S10`, `S11`.
- Nilai kolom penutur pada metadata: `006`, `8`, `9`, `S01`, `S02`, `S03`, `S04`, `S05`, `S07`, `S10`, `S11`.

### Skema CSV aktual

| Jenis | Berkas | Baris | Kolom |
| --- | --- | --- | --- |
| Anotasi | `annotation/annotation_S01.csv` | 114 | `File`, `Transkripsi`, `Label Speaker`, `Label Bahasa`, `Label Topik`, `Label Kejadian Khusus` |
| Anotasi | `annotation/annotation_S02.csv` | 48 | `File`, `Transkripsi`, `Label Speaker`, `Label Bahasa`, `Label Topik`, `Label Kejadian Khusus` |
| Anotasi | `annotation/annotation_S03.csv` | 83 | `File`, `Transkripsi`, `Label Speaker`, `Label Bahasa`, `Label Topik`, `Label Kejadian Khusus` |
| Anotasi | `annotation/annotation_S04.csv` | 106 | `File`, `Transkripsi`, `Label Speaker`, `Label Bahasa`, `Label Topik`, `Label Kejadian Khusus` |
| Anotasi | `annotation/annotation_S05.csv` | 84 | `File`, `Transkripsi`, `Label Speaker`, `Label Bahasa`, `Label Topik`, `Label Kejadian Khusus` |
| Anotasi | `annotation/annotation_S06.csv` | 132 | `File`, `Transkripsi`, `Label Speaker`, `Label Bahasa`, `Label Topik`, `Label Kejadian Khusus` |
| Anotasi | `annotation/annotation_S07.csv` | 115 | `File`, `Transkripsi`, `Label Speaker`, `Label Bahasa`, `Label Topik`, `Label Kejadian Khusus` |
| Anotasi | `annotation/annotation_S08.csv` | 183 | `File`, `Transkripsi`, `Label Speaker`, `Label Bahasa`, `Label Topik`, `Label Kejadian Khusus` |
| Anotasi | `annotation/annotation_S09.csv` | 362 | `File`, `Transkripsi`, `Label Speaker`, `Label Bahasa`, `Label Topik`, `Label Kejadian Khusus` |
| Anotasi | `annotation/annotation_S10.csv` | 126 | `File`, `Transkripsi`, `Label Speaker`, `Label Bahasa`, `Label Topik`, `Label Kejadian Khusus` |
| Anotasi | `annotation/annotation_S11.csv` | 103 | `File`, `Transkripsi`, `Label Speaker`, `Label Bahasa`, `Label Topik`, `Label Kejadian Khusus` |
| Metadata | `metadata/metadata_S01.csv` | 114 | `File`, `Speaker`, `Gender`, `Language/Dialect`, `Topic`, `Duration`, `Environment`, `Quality` |
| Metadata | `metadata/metadata_S02.csv` | 48 | `File`, `Speaker`, `Gender`, `Language/Dialect`, `Topic`, `Duration`, `Environment`, `Quality` |
| Metadata | `metadata/metadata_S03.csv` | 83 | `File`, `Speaker`, `Gender`, `Language/Dialect`, `Topic`, `Duration`, `Environment`, `Quality` |
| Metadata | `metadata/metadata_S04.csv` | 106 | `File`, `Speaker`, `Gender`, `Language/Dialect`, `Topic`, `Duration`, `Environment`, `Quality` |
| Metadata | `metadata/metadata_S05.csv` | 84 | `File`, `Speaker`, `Gender`, `Language/Dialect`, `Topic`, `Duration`, `Environment`, `Quality` |
| Metadata | `metadata/metadata_S06.csv` | 132 | `File`, `Speaker`, `Gender`, `Language/Dialect`, `Topic`, `Duration`, `Environment`, `Quality` |
| Metadata | `metadata/metadata_S07.csv` | 115 | `File`, `Speaker`, `Gender`, `Language/Dialect`, `Topic`, `Duration`, `Environment`, `Quality` |
| Metadata | `metadata/metadata_S08.csv` | 183 | `File`, `Speaker`, `Gender`, `Language/Dialect`, `Topic`, `Duration`, `Environment`, `Quality` |
| Metadata | `metadata/metadata_S09.csv` | 362 | `File`, `Speaker`, `Gender`, `Language/Dialect`, `Topic`, `Duration`, `Environment`, `Quality` |
| Metadata | `metadata/metadata_S10.csv` | 126 | `File`, `Speaker`, `Gender`, `Language/Dialect`, `Topic`, `Duration`, `Environment`, `Quality` |
| Metadata | `metadata/metadata_S11.csv` | 103 | `File`, `Speaker`, `Gender`, `Language/Dialect`, `Topic`, `Duration`, `Environment`, `Quality` |

### Format WAV yang terbaca

| Laju sampel | Kanal | Kedalaman bit | Jumlah |
| --- | --- | --- | --- |
| 16000 Hz | 1 | 16-bit | 1211 |
| 48000 Hz | 1 | 16-bit | 245 |

### Pemeriksaan referensi dan atribusi

- Referensi anotasi tanpa berkas audio yang cocok: 14 (`S03_T06_074.WAV`, `S03_T06_075.WAV`, `S03_T06_076.WAV`, `S03_T06_077.WAV`, `S03_T06_078.WAV`, `S03_T06_079.WAV`, `S03_T06_080.WAV`, `S03_T06_081.WAV`, `S03_T06_082.WAV`, `S03_T06_083.WAV`, `S03_T06_084.WAV`, `S03_T06_085.WAV`, `S03_T06_086.WAV`, `S03_T06_087.WAV`)
- Referensi metadata tanpa berkas audio yang cocok: 0 (tidak ada).
- Audio tanpa baris anotasi/metadata: 14 / 0.
- Referensi duplikat anotasi/metadata: 0 / 0 nama berkas.
- Baris dengan ID penutur berbeda dari awalan nama berkas (anotasi/metadata): 0 / 0.
- Variasi label penutur pada metadata yang sesuai dengan awalan nama berkas: `006` → `S06`, `8` → `S08`, `9` → `S09`.
- Berkas lisensi/atribusi dengan nama standar: tidak ditemukan; sumber/izin perlu dikonfirmasi kepada pemilik dataset.


## K08

Direktori sumber `dataset_K08`

### Struktur sumber

- Direktori audio: `dataset_K08/audio`; susunan subfolder: `S01` (63 WAV), `S02` (69 WAV), `S03` (88 WAV), `S04` (69 WAV), `S05` (66 WAV), `S06` (62 WAV), `S07` (63 WAV), `S08` (103 WAV), `S09` (61 WAV), `S10` (106 WAV).
- Berkas anotasi: 1 CSV, 750 baris.
- Berkas metadata: 1 CSV, 750 baris.
- Audio WAV: 750 berkas; ekstensi: `.wav` (750).
- Contoh nama audio: `S01_T01_001.wav`, `S01_T01_002.wav`, `S01_T01_003.wav`.
- ID penutur dari awalan nama berkas: `S01` (63), `S02` (69), `S03` (88), `S04` (69), `S05` (66), `S06` (62), `S07` (63), `S08` (103), `S09` (61), `S10` (106).
- Nilai kolom penutur pada anotasi: `S01`, `S02`, `S03`, `S04`, `S05`, `S06`, `S07`, `S08`, `S09`, `S10`.
- Nilai kolom penutur pada metadata: `S01`, `S02`, `S03`, `S04`, `S05`, `S06`, `S07`, `S08`, `S09`, `S10`.

### Skema CSV aktual

| Jenis | Berkas | Baris | Kolom |
| --- | --- | --- | --- |
| Anotasi | `annotation/annotation.csv` | 750 | `File`, `Speaker`, `Language/Dialect`, `Topic`, `Transcription`, `Events`, `Start`, `End`, `Reviewed_By` |
| Metadata | `metadata/metadata.csv` | 750 | `File`, `Speaker`, `Age`, `Gender`, `Region`, `Native_Status`, `Language/Dialect`, `Topic`, `Duration`, `Environment`, `Quality`, `Quality_Note`, `Device`, `Recording_Date`, `Channel`, `Bit_Depth`, `Sampling_Rate` |

### Format WAV yang terbaca

| Laju sampel | Kanal | Kedalaman bit | Jumlah |
| --- | --- | --- | --- |
| 16000 Hz | 1 | 16-bit | 750 |

### Pemeriksaan referensi dan atribusi

- Referensi anotasi tanpa berkas audio yang cocok: 0 (tidak ada).
- Referensi metadata tanpa berkas audio yang cocok: 0 (tidak ada).
- Audio tanpa baris anotasi/metadata: 0 / 0.
- Referensi duplikat anotasi/metadata: 0 / 0 nama berkas.
- Baris dengan ID penutur berbeda dari awalan nama berkas (anotasi/metadata): 0 / 0.
- Berkas lisensi/atribusi dengan nama standar: tidak ditemukan; sumber/izin perlu dikonfirmasi kepada pemilik dataset.


## Integrasi dan kurasi

K04 menyimpan CSV anotasi dan metadata per penutur. K08 memakai satu CSV untuk masing-masing jenis berkas. Empat belas referensi anotasi K04 memerlukan pemetaan nama berkas saat integrasi. Koreksi pasangan transkripsi K04:S08 pada set uji dicatat tersendiri dalam daftar penyelarasan yang dipakai untuk evaluasi akhir. [Laporan penggabungan](../data/processed/merge_report.json) · [Daftar koreksi K04:S08](../data/curation/s08_realignment.csv)
