# E4 — Data Quantity

E4 compares wav2vec 2.0 CTC fine-tuning with 25%, 50%, and 100% of the
preprocessed training split. Validation and test records remain exactly the
same for all three conditions. The training subsets are deterministic, nested,
and stratified by the source-scoped speaker record counts.

Untuk menjalankan eksperimen di Google Colab dengan GPU, buka notebook
[`data_quantity_colab.ipynb`](data_quantity_colab.ipynb). Notebook sudah menyertakan seluruh source code eksperimen sehingga folder kode tidak perlu diunggah. Notebook membaca `preprocessed/` dan `tokenizer/` dari folder data Drive, menyalinnya ke disk lokal Colab, menjalankan tiga kondisi training, menampilkan WER/CER beserta grafik, lalu menyimpan artifacts ke `dataset/data_quantity_artifacts/`.

Untuk menjalankan seluruh eksperimen secara lokal menggunakan CPU, buka [`data_quantity_local_cpu.ipynb`](data_quantity_local_cpu.ipynb) dari root repository. Notebook memasang semua dependensi dari `requirements-fine-tuning.txt` dengan wheel CPU PyTorch dan menyimpan hasil terpisah di `artifacts_local_cpu/`.

## Prepare manifests and artifacts

```bash
python -m experiments.data_quantity.run
```

This writes `artifacts/train_025pct.csv`, `artifacts/train_050pct.csv`, and
`artifacts/train_100pct.csv`, each containing its selected train subset and the
full fixed validation/test splits. The manifests keep audio paths resolvable
from their own directory. `artifacts/config.json` records the seed, input hash,
fixed holdout hashes, subset membership hashes, model, and training settings.

The preparation command also creates `summary.md`, `results.json`,
`data_quantity.svg`, and `wer_cer.svg`. WER/CER remain blank until model runs
have completed; no illustrative values are inserted into the result table.

## Run fine-tuning and test evaluation

Create a Python 3.12 virtual environment, install
`requirements-fine-tuning.txt`, and run all three training/evaluation
conditions with one command:

```bash
bash experiments/data_quantity/run_experiment.sh
```

The wrapper uses `.venv/` and downloads the pinned `facebook/mms-300m`
checkpoint if it is not cached. Set `ALLOW_MODEL_DOWNLOAD=0` to run offline;
the checkpoint must then already be available in the Hugging Face cache. Set
`PYTHON_BIN` or `VENV_DIR` to choose another Python 3.12 executable or
virtualenv path.

Each condition trains with identical model, tokenizer, seed, epochs, batch
size, accumulation, learning rate, and feature encoder settings. The test
command evaluates all conditions on the unchanged test set. Logs and outputs
are stored under `artifacts/runs/<condition>/`.

Additional options are passed to `run.py`, for example:

```bash
bash experiments/data_quantity/run_experiment.sh --epochs 3 --device cuda
```

Change the shared training seed, epoch count, or other hyperparameters with
the matching command-line options. Keep those options fixed when comparing
data quantities.

## Current run status

The latest Colab run failed in the 25% condition because a referenced audio
file was not 16 kHz mono PCM16. The 50% and 100% subsets were prepared but not
trained; WER/CER are unavailable. See [`analysis_report.md`](analysis_report.md)
for the run analysis and the required audio preprocessing fix.
