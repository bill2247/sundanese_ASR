# Hasil evaluasi ASR Bahasa Sunda

Set uji memuat 311 ujaran.

## Skor uji model utama

| Kondisi | WER | CER |
| --- | --- | --- |
| MMS-1B | 26.87% | 7.38% |

## Sistem pembanding · uji

| Kondisi | WER | CER |
| --- | --- | --- |
| MMS-1B-All · zero-shot | 36.14% | 10.20% |
| MMS-300M · acuan | 35.03% | 10.06% |
| MMS-1B-All · adaptor Sunda | 24.49% | 6.51% |

## Laju belajar · validasi

| Kondisi | WER | CER |
| --- | --- | --- |
| 1 × 10⁻⁵ | 56.30% | 16.76% |
| 3 × 10⁻⁵ | 50.13% | 15.60% |
| 1 × 10⁻⁴ | 50.31% | 15.23% |

## Strategi ekstraktor · validasi

| Kondisi | WER | CER |
| --- | --- | --- |
| Beku | 52.39% | 16.27% |
| Diperbarui | 51.47% | 15.72% |

## Jumlah data latih · epoch 8

| Kondisi | WER | CER |
| --- | --- | --- |
| 25% data latih | 36.36% | 9.01% |
| 50% data latih | 31.35% | 8.35% |
| 100% data latih | 29.99% | 7.94% |

## Normalisasi transkripsi

| Kondisi | WER | CER |
| --- | --- | --- |
| minimal | 47.95% | 11.45% |
| default | 26.87% | 7.38% |
| no_fillers | 26.87% | 7.38% |
| fold_accents | 24.79% | 6.79% |
| aggressive | 24.79% | 6.79% |

## Pembanding inferensi

| Kondisi | WER | CER |
| --- | --- | --- |
| Audio mono 16 kHz | 27.06% | 7.41% |
| MMS-1B-All · zero-shot | 36.14% | 10.20% |

Analisis per ujaran, transkripsi, dan jenis kesalahan disertakan dalam arsip.
Grafik disimpan dalam format PNG dan SVG.
