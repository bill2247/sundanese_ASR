# E6 · Efisiensi inferensi model akhir MMS-1B

E6 mengukur inferensi checkpoint **MMS-1B epoch ke-21** pada CPU lokal dengan empat utas PyTorch. Median latensi per ujaran berada pada rentang **27,72 sampai 29,92 detik** untuk tiga contoh uji dengan durasi berbeda. [Data pengukuran MMS-1B](../../../../inference_efficiency/results/mms-1b-cpu.json)

## Protokol dan hasil

Pengukuran memakai ukuran batch 1. Setiap ujaran diukur dua kali setelah satu kali pemanasan. *Real-time factor* (RTF) dihitung dengan membagi median latensi dengan durasi ujaran. Nilai RTF lebih dari satu berarti waktu inferensi melebihi durasi rekaman.

| Ujaran uji | Durasi (detik) | Median latensi (detik) | RTF | Pengulangan |
| --- | ---: | ---: | ---: | ---: |
| `K04:S08:S08_T02_008.wav` | 1,25 | 29,92 | 23,859 | 2 |
| `K04:S08:S08_T04_009.wav` | 3,78 | 29,90 | 7,900 | 2 |
| `K08:S06:S06_T03_004.wav` | 10,72 | 27,72 | 2,587 | 2 |

![Median latensi dan faktor waktu nyata MMS-1B pada tiga ujaran berdurasi 1,25 detik, 3,78 detik, dan 10,72 detik](figures/e6-mms-1b-cpu.png)

*Gambar 1. Median latensi dan RTF checkpoint MMS-1B epoch ke-21 pada CPU lokal.*

Ketiga ujaran memiliki RTF di atas satu. Median latensi hampir sama pada ketiga contoh, sementara audio terpanjang memiliki RTF terendah. Cakupan pengukuran terbatas pada tiga ujaran, satu perangkat, dan ukuran batch 1. Angka ini menggambarkan latensi contoh pada konfigurasi tersebut. Akurasi checkpoint pada seluruh set uji tersedia dalam [ringkasan evaluasi akhir](../../../../error_analysis/results/mms-1b-refinement/ringkasan_evaluasi.md).

## Pengukuran pembanding

Benchmark MMS-300M pada Tesla T4 mencakup 311 ujaran uji serta uji throughput pada beberapa ukuran batch. Perbandingan langsung kecepatan antarmodel memerlukan perangkat, masukan, dan protokol yang setara. [MMS-300M pada CUDA](../../../../inference_efficiency/results/mms-300m-cuda/summary.md) · [MMS-300M pada CPU](../../../../inference_efficiency/results/mms-300m/summary.md) · [MMS-1B-All pada CPU](../../../../inference_efficiency/results/mms-1b-all/summary.md)
