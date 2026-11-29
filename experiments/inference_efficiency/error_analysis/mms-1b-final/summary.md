# Error analysis inference

Checkpoint `experiments/fine_tuning/runs/kaggle-mms-1b/best`, normalisasi `default`, decoding greedy CTC (argmax per frame, collapse repeats, drop blank).

## Audio panjang

Ujaran test digabung dengan jeda 0.3 detik. WER gabungan dibandingkan dengan WER ujaran yang sama bila ditranskripsi satu per satu.

| Target | Sampel | Rerata durasi (s) | Ujaran | WER gabungan | WER per ujaran | CER gabungan | CER per ujaran |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 30 s | 5 | 33.6 | 29 | 31.8% | 28.4% | 7.1% | 6.9% |
| 60 s | 5 | 64.9 | 50 | 23.6% | 20.0% | 5.0% | 4.7% |

Contoh dengan selisih WER terbesar (30 s #4), 300 karakter pertama:

```text
REF   : imah jeung loba kenangan ti mangsa pikeun abdi kulawarga henteu kudu salawasna ayeuna abdi kuliah di teknik informatika bari gawé ogé dina widang nu sarua ti mimiti nyobaan ngulik komputer jeung ngoding karasana cukup cocok sanajan ayeuna abdi kuliah di bandung nu paling matak bungah téh mun hasil d
LONG  : imah jeung goga kenangan ti mangsakpikeun abdi kaluwarga enteu kuduh salawanayeuna abdi kuliha di teknik informatika bari gowe ogé dina widang nu sarua ti mimiti nyobaan ngulih komputer jeung ngoding karasana cukup cocokuna sanajaun ayeuna abdi kuliadi bandunnu paling matak bungah téh mun hasil disa
SINGLE: i mah jeung loba kenangan ti mangsek na pikeun abdi kaluwargas henteu kuduh salawan ayeuna abdi kuliha di teknik informatika bari gowé ogé dina widang nu sarua ti mimiti nyobaan ngulih komputer jeung ngoding karasana cukup cocok ena sanajean ayeuna abdi kulia di bandu nu paling matak bungah téh mun 
```

## Konsistensi jalur inference

| Kondisi | Ujaran | Teks identik dengan baseline | WER | CER |
| --- | --- | --- | --- | --- |
| preprocessed audio, batch size 1 | - | - | 28.5% | 7.4% |
| preprocessed audio, batch size 8 | 40 | 40 | 28.5% | 7.4% |
| raw audio with full preprocessing, batch size 1 | 40 | 40 | 28.5% | 7.4% |
