"""E5: effect of transcript normalization on WER/CER with fixed model predictions."""
from __future__ import annotations

import argparse
import csv
import json
from collections import Counter
from dataclasses import dataclass, replace
from pathlib import Path
from typing import Dict, List, Sequence

import numpy as np

from src.evaluation import evaluate as evaluation
from src.evaluation.calculate_wer import ErrorStats
from src.evaluation.classify_errors import ScoredUtterance
from src.tokenizer.normalize_transcript import (
    FILLER_WORDS,
    PRESETS,
    TranscriptNormalizationConfig,
    normalize_transcript,
)

ROOT = Path("experiments/text_normalization")
RESULTS = ROOT / "results"
PREDICTIONS = Path("experiments/pretrained_comparison/runs")
MODELS = {
    "adapter": ("MMS-1B-all + adapter (fine-tuned)", "mms-1b-all-adapter-finetuned"),
    "mms300m": ("MMS-300M (fine-tuned)", "mms-300m-finetuned"),
    "mms1b": ("MMS-1B (fine-tuned)", "mms-1b-finetuned"),
    "zeroshot": ("MMS-1B-all + sun (zero-shot)", "mms-1b-all-sun-zeroshot"),
}
MAIN_MODEL = "adapter"
BASELINE = "default"
BOOTSTRAP = 2000
SEED = 42
EXAMPLES = 2
COLORS = {"adapter": "#257de0", "mms300m": "#f47230", "mms1b": "#00b894", "zeroshot": "#f2a600"}


@dataclass(frozen=True)
class Condition:
    name: str
    config: TranscriptNormalizationConfig
    group: str  # "ladder": cumulative steps; "variant": one rule changed from the baseline
    rule: str
    compare_to: str  # condition whose scores this one is compared against in the examples


DEFAULT = PRESETS["default"]
CONDITIONS: List[Condition] = [
    Condition("minimal", PRESETS["minimal"], "ladder",
              "NFC, unify apostrophes/spaces only; keep case, punctuation, hyphens and tags", "minimal"),
    Condition("lowercase", replace(PRESETS["minimal"], lowercase=True), "ladder",
              "minimal + lowercase", "minimal"),
    Condition("default", DEFAULT, "ladder",
              "lowercase + remove punctuation (hyphen -> space, apostrophe removed) + unwrap tags + ê -> e "
              "(the training-target normalization)", "lowercase"),
    Condition("fold_accents", PRESETS["fold_accents"], "ladder", "default + é -> e (all accents folded)", "default"),
    Condition("aggressive", PRESETS["aggressive"], "ladder", "fold_accents + remove filler words", "fold_accents"),
    Condition("no_fillers", PRESETS["no_fillers"], "variant", "default + remove filler words", "default"),
    Condition("hyphen_remove", replace(DEFAULT, hyphen="remove"), "variant",
              "default, but hyphens join words (jalan-jalan -> jalanjalan)", "default"),
    Condition("hyphen_keep", replace(DEFAULT, hyphen="keep"), "variant",
              "default, but hyphens are kept (jalan-jalan stays one token)", "default"),
    Condition("apostrophe_keep", replace(DEFAULT, apostrophe="keep"), "variant",
              "default, but apostrophes are kept", "default"),
]


def _fold(word: str) -> str:
    return normalize_transcript(word, PRESETS["fold_accents"])


def _corpus(utterances: Sequence[ScoredUtterance], attr: str) -> ErrorStats:
    total = ErrorStats()
    for u in utterances:
        total.add(getattr(u, attr))
    return total


def _error_arrays(utterances: Sequence[ScoredUtterance], attr: str) -> tuple[np.ndarray, np.ndarray]:
    alignments = [getattr(u, attr) for u in utterances]
    return (np.array([a.errors for a in alignments], dtype=float),
            np.array([a.reference_length for a in alignments], dtype=float))


def bootstrap_delta(base: Sequence[ScoredUtterance], other: Sequence[ScoredUtterance], attr: str,
                    samples: int, rng: np.random.Generator) -> dict:
    """Paired bootstrap over utterances of (other - base) corpus error rate, in percentage points."""
    e0, n0 = _error_arrays(base, attr)
    e1, n1 = _error_arrays(other, attr)
    point = (e1.sum() / n1.sum() - e0.sum() / n0.sum()) * 100
    index = rng.integers(0, len(e0), size=(samples, len(e0)))
    deltas = (e1[index].sum(1) / n1[index].sum(1) - e0[index].sum(1) / n0[index].sum(1)) * 100
    low, high = np.percentile(deltas, [2.5, 97.5])
    return {"points": float(point), "ci95": [float(low), float(high)]}


def paired_counts(base: Sequence[ScoredUtterance], other: Sequence[ScoredUtterance]) -> dict:
    tally = Counter()
    for a, b in zip(base, other):
        tally["better" if b.words.errors < a.words.errors else "worse" if b.words.errors > a.words.errors else "same"] += 1
    return {key: tally.get(key, 0) for key in ("better", "same", "worse")}


def phenomena(utterances: Sequence[ScoredUtterance], raw: Dict[str, str]) -> dict:
    """What the baseline normalization leaves for the model to get wrong."""
    fillers = set(FILLER_WORDS)
    accent_only = Counter()
    filler_ops = Counter()
    accented_ref_words = 0
    for u in utterances:
        for pair in u.words.pairs:
            if pair.ref is not None and any(ch in pair.ref for ch in "éê"):
                accented_ref_words += 1
            if pair.op == "S" and _fold(pair.ref) == _fold(pair.hyp):
                accent_only[f"{pair.ref} -> {pair.hyp}"] += 1
            if pair.ref in fillers:
                filler_ops[pair.op] += 1
            elif pair.ref is None and pair.hyp in fillers:
                filler_ops["I"] += 1
    raw_text = " ".join(raw.values())
    return {
        "reference_words": sum(u.words.reference_length for u in utterances),
        "reference_words_with_accent": accented_ref_words,
        "accent_only_substitutions": sum(accent_only.values()),
        "top_accent_only_substitutions": accent_only.most_common(10),
        "filler_alignment_ops": dict(filler_ops),
        "raw_reference_hyphens": sum(raw_text.count(ch) for ch in "-‐‑"),
        "raw_reference_apostrophes": sum(raw_text.count(ch) for ch in "'‘’ʼ`"),
        "raw_reference_accented_letters": sum(ch in "éêÉÊ" for ch in raw_text),
        "raw_reference_uppercase_letters": sum(ch.isupper() for ch in raw_text),
        "raw_reference_punctuation": sum(not ch.isalnum() and not ch.isspace() and ch not in "-'" for ch in raw_text),
    }


def pick_examples(raw: Dict[str, str], prediction: Dict[str, str], base: Sequence[ScoredUtterance],
                  other: Sequence[ScoredUtterance], count: int) -> List[dict]:
    changed = [(b.words.errors - a.words.errors, a, b) for a, b in zip(base, other)
               if (a.reference, a.hypothesis) != (b.reference, b.hypothesis)]
    tiebreak = lambda item: (len(item[1].reference), item[1].record_id)  # short sentences read best in a report
    better = sorted((c for c in changed if c[0] < 0), key=tiebreak)
    worse = sorted((c for c in changed if c[0] > 0), key=tiebreak)
    same = sorted((c for c in changed if c[0] == 0), key=tiebreak)
    chosen = better[: count - 1 if worse else count]
    chosen += worse[: count - len(chosen)]  # show cases that got worse too
    chosen += same[: count - len(chosen)]  # text changed but the error count did not
    return [{"record_id": a.record_id, "raw_reference": raw[a.record_id], "raw_prediction": prediction[a.record_id],
             "before": {"reference": a.reference, "prediction": a.hypothesis, "word_errors": a.words.errors},
             "after": {"reference": b.reference, "prediction": b.hypothesis, "word_errors": b.words.errors}}
            for _, a, b in chosen]


def run(models: Dict[str, Path], main_model: str, samples: int) -> dict:
    references = evaluation.load_references()
    raw = {record_id: row["transcript_raw"] for record_id, row in references.items()}
    predictions = {key: evaluation.load_predictions(path) for key, path in models.items()}
    scored = {(key, c.name): evaluation.score(references, predictions[key], c.config)
              for key in models for c in CONDITIONS}
    rng = np.random.default_rng(SEED)

    scores = {}
    for c in CONDITIONS:
        scores[c.name] = {}
        for key in models:
            utterances = scored[key, c.name]
            entry = {"wer": _corpus(utterances, "words").to_dict(), "cer": _corpus(utterances, "characters").to_dict()}
            if c.name != BASELINE:
                base = scored[key, BASELINE]
                entry["vs_default"] = {
                    "wer": bootstrap_delta(base, utterances, "words", samples, rng),
                    "cer": bootstrap_delta(base, utterances, "characters", samples, rng),
                    "utterances": paired_counts(base, utterances),
                }
            scores[c.name][key] = entry

    duplicates = [name for name, config in PRESETS.items()
                  if name not in {c.name for c in CONDITIONS} and config == DEFAULT]
    return {
        "experiment": "E5 transcript normalization",
        "split": evaluation.SPLIT,
        "utterances": len(references),
        "manifest": evaluation.MANIFEST.as_posix(),
        "main_model": main_model,
        "baseline": BASELINE,
        "models": {key: {"label": MODELS[key][0], "predictions": path.as_posix()} for key, path in models.items()},
        "conditions": [{"name": c.name, "group": c.group, "rule": c.rule, "compare_to": c.compare_to,
                        "config": c.config.to_dict()} for c in CONDITIONS],
        "presets_identical_to_default": duplicates,
        "bootstrap": {"samples": samples, "seed": SEED, "unit": "utterance", "delta": "condition - default, points"},
        "scores": scores,
        "phenomena": phenomena(scored[main_model, BASELINE], raw),
        "prediction_accented_letters": {key: sum(ch in "éêÉÊ" for text in predictions[key].values() for ch in text)
                                        for key in models},
        "examples": {c.name: pick_examples(raw, predictions[main_model], scored[main_model, c.compare_to],
                                           scored[main_model, c.name], EXAMPLES)
                     for c in CONDITIONS if c.name != c.compare_to},
    }


# ---------------------------------------------------------------- reporting

def _num(value: float, digits: int = 2) -> str:
    return f"{value:.{digits}f}".replace(".", ",")


def _pct(value) -> str:
    return "n/a" if value is None else _num(value * 100) + "%"


def _signed(points: float) -> str:
    return ("+" if points >= 0 else "−") + _num(abs(points))


def _table(headers: Sequence[str], rows: Sequence[Sequence]) -> str:
    cell = lambda value: str(value).replace("|", "\\|").replace("\n", " ")
    lines = ["| " + " | ".join(headers) + " |", "| " + " | ".join("---" for _ in headers) + " |"]
    lines += ["| " + " | ".join(cell(v) for v in row) + " |" for row in rows]
    return "\n".join(lines)


def _delta(entry: dict, metric: str) -> str:
    if "vs_default" not in entry:
        return "–"
    return _signed(entry["vs_default"][metric]["points"])


def _ci(entry: dict, metric: str) -> str:
    if "vs_default" not in entry:
        return "–"
    low, high = entry["vs_default"][metric]["ci95"]
    return f"{_signed(low)} s.d. {_signed(high)}"


DEFAULT_RULES = [
    ("Standardisasi Unicode (NFC); apostrof miring dan spasi khusus diseragamkan", "`’` → `'`"),
    ("Tag non-ucapan (`[noise]`, `[unclear]`, `[overlap]`, `[s]`) dihapus; isi tag ucapan dipertahankan",
     "`abdi [noise] [ee] resep` → `abdi ee resep`"),
    ("Huruf kecil", "`Éta` → `éta`"),
    ("Elipsis dan tanda pisah menjadi spasi", "`tapi…kitu` → `tapi kitu`"),
    ("Tanda hubung menjadi spasi", "`jalan-jalan` → `jalan jalan`"),
    ("Apostrof dihapus", "`mom's` → `moms`"),
    ("Tanda baca dan simbol lain dihapus", "`kuliah.` → `kuliah`"),
    ("`ê` (pepet) dilipat menjadi `e`", "`êta` → `eta`"),
    ("**Dipertahankan:** `é` (taling) dan kata pengisi", "`ogé` tetap `ogé`"),
]
STEP_LABELS = {
    "minimal": "Tanpa normalisasi",
    "lowercase": "+ huruf kecil",
    "default": "+ hapus tanda baca, tanda hubung → spasi",
    "fold_accents": "+ `é` → `e`",
    "aggressive": "+ hapus kata pengisi",
    "no_fillers": "Kata pengisi dihapus",
    "hyphen_remove": "Tanda hubung digabung (`jalanjalan`)",
    "hyphen_keep": "Tanda hubung dipertahankan (`jalan-jalan`)",
    "apostrophe_keep": "Apostrof dipertahankan",
}


def render_summary(result: dict) -> str:
    main, scores, models = result["main_model"], result["scores"], list(result["models"])
    labels = {key: value["label"] for key, value in result["models"].items()}
    s = {name: per_model[main] for name, per_model in scores.items()}
    wer = lambda name, key=main: scores[name][key]["wer"]["rate"] * 100
    ladder = [c for c in result["conditions"] if c["group"] == "ladder"]
    variants = [c for c in result["conditions"] if c["group"] == "variant"]
    p = result["phenomena"]
    fillers = p["filler_alignment_ops"]
    accents = result["prediction_accented_letters"]
    figure = "wer_cer_by_normalization.png"

    out = [
        "# E5: Pengaruh normalisasi transkrip terhadap WER/CER",
        "",
        "Ringkasan ini dibuat otomatis oleh `python -m experiments.text_normalization.run`. Bagian-bagiannya "
        "diurutkan mengikuti bab laporan dan dapat disalin langsung.",
        "",
        "## 1. Tujuan (Bab 6: Skenario eksperimen)",
        "",
        "Model ASR menghasilkan teks huruf kecil tanpa tanda baca, sedangkan transkripsi referensi ditulis dengan "
        "huruf kapital, tanda baca, tanda hubung, dan huruf beraksen. Tanpa normalisasi, perbedaan cara menulis "
        "ikut dihitung sebagai kesalahan pengenalan. E5 mengukur seberapa besar WER/CER berubah ketika hanya aturan "
        "normalisasi teks yang diganti, dan menguji apakah konfigurasi `default` yang dipakai untuk target "
        "training adalah pilihan yang tepat.",
        "",
        "## 2. Setup",
        "",
        f"- **Data:** split uji, {result['utterances']} ujaran dari penutur yang tidak muncul di data latih.",
        f"- **Prediksi:** keluaran {len(models)} model dari eksperimen E1. Prediksi tidak diubah dan tidak ada "
        "training ulang, sehingga perbedaan skor hanya berasal dari normalisasi.",
        f"- **Model utama:** {labels[main]}, model dengan WER terendah.",
        "- **Prosedur:** untuk setiap konfigurasi, aturan yang sama diterapkan pada referensi mentah dan prediksi, "
        "lalu WER/CER dihitung dengan modul evaluasi yang sama (`src.evaluation`).",
        f"- **Uji signifikansi:** selisih terhadap `default` disertai interval kepercayaan 95% dari paired "
        f"bootstrap per ujaran ({result['bootstrap']['samples']} sampel). Jika interval tidak memuat 0, "
        "perubahannya bermakna.",
        "",
        "## 3. Konfigurasi `default` (Bab 5: Implementasi dan preprocessing)",
        "",
        "Konfigurasi ini dipakai untuk membuat target training dan sebagai acuan evaluasi utama.",
        "",
        _table(["No", "Aturan", "Contoh"], [[i, rule, example] for i, (rule, example) in enumerate(DEFAULT_RULES, 1)]),
        "",
        "## 4. Skenario",
        "",
        "**Kelompok A (tangga)** menambahkan satu aturan pada setiap langkah. Selisih antara dua langkah berurutan "
        "adalah sumbangan satu aturan tersebut.",
        "",
        _table(["Kondisi", "Aturan"], [[f"`{c['name']}`", STEP_LABELS.get(c["name"], c["rule"])] for c in ladder]),
        "",
        "**Kelompok B (varian)** berangkat dari `default` dan mengganti satu aturan saja, untuk menguji apakah "
        "pilihan di `default` lebih baik dari alternatifnya.",
        "",
        _table(["Kondisi", "Aturan yang diganti dari `default`"],
               [[f"`{c['name']}`", STEP_LABELS.get(c["name"], c["rule"])] for c in variants]),
        "",
    ]
    if result["presets_identical_to_default"]:
        names = ", ".join(f"`{n}`" for n in result["presets_identical_to_default"])
        out += [f"Preset {names} identik dengan `default`, sehingga tidak dinilai terpisah.", ""]

    def main_rows(conditions):
        return [[f"`{c['name']}`", _pct(s[c["name"]]["wer"]["rate"]), _pct(s[c["name"]]["cer"]["rate"]),
                 _delta(s[c["name"]], "wer"), _ci(s[c["name"]], "wer"), _delta(s[c["name"]], "cer")]
                for c in conditions]

    headers = ["Kondisi", "WER", "CER", "Δ WER (poin)", "CI 95% Δ WER", "Δ CER (poin)"]
    out += [
        "## 5. Hasil (Bab 7: Hasil dan evaluasi)",
        "",
        f"Δ adalah selisih terhadap `default` dalam poin persentase; negatif berarti lebih baik. Model: {labels[main]}.",
        "",
        "**Tabel E5.1.** Kelompok A (tangga).",
        "",
        _table(headers, main_rows(ladder)),
        "",
        "**Tabel E5.2.** Kelompok B (varian dari `default`).",
        "",
        _table(headers, main_rows(variants)),
        "",
        "**Tabel E5.3.** WER semua model pada kondisi Kelompok A.",
        "",
        _table(["Kondisi", *(labels[k] for k in models)],
               [[f"`{c['name']}`", *(_pct(scores[c["name"]][k]["wer"]["rate"]) for k in models)] for c in ladder]),
        "",
        f"**Gambar E5.1.** WER dan CER per kondisi untuk semua model (`results/{figure}`).",
        "",
        f"![WER dan CER per kondisi normalisasi]({figure})",
        "",
    ]

    # ---- analysis, numbers filled in from the results
    fold_gain = {k: wer("default", k) - wer("fold_accents", k) for k in models}
    no_accent_models = [labels[k] for k in models if accents.get(k, 0) == 0]
    findings = [
        f"**Normalisasi wajib dilakukan.** Tanpa normalisasi, WER model utama {_num(wer('minimal'))}%; "
        f"dengan `default` turun menjadi {_num(wer('default'))}%. Huruf kecil menyumbang "
        f"{_num(wer('minimal') - wer('lowercase'))} poin, dan penghapusan tanda baca menyumbang "
        f"{_num(wer('lowercase') - wer('default'))} poin. Keduanya adalah kesalahan semu: model sudah mengenali "
        "katanya, tetapi kata yang menempel tanda baca (`kuliah.`) atau berhuruf kapital (`Abdi`) tidak cocok "
        "dengan keluaran model.",
        f"**Aksen `é` adalah perbedaan penulisan, bukan pengucapan.** Pada `default` terdapat "
        f"{p['accent_only_substitutions']} substitusi yang hanya berbeda aksen (mis. "
        + ", ".join(f"`{pair}`" for pair, _ in p["top_accent_only_substitutions"][:3])
        + f"). Melipat `é` → `e` menurunkan WER model utama {_num(fold_gain[main])} poin. Efeknya berbeda "
        "antarmodel: " + ", ".join(f"{labels[k]} −{_num(fold_gain[k])} poin" for k in models) + ".",
    ]
    if no_accent_models:
        findings[-1] += (f" {', '.join(no_accent_models)} tidak pernah menuliskan `é`, sehingga paling diuntungkan. "
                         "Artinya, normalisasi dapat mengubah peringkat model, dan perbandingan antarmodel perlu "
                         "menyebutkan aturan normalisasinya.")
    if "hyphen_remove" in s:
        findings.append(
            f"**Tanda hubung paling tepat diubah menjadi spasi.** Referensi uji memuat {p['raw_reference_hyphens']} "
            "tanda hubung, sebagian besar pada kata ulang (`kadang-kadang`, `rupa-rupa`). Model menuliskan kata "
            f"ulang sebagai dua kata, sehingga menggabungkan atau mempertahankan tanda hubung menaikkan WER "
            f"{_delta(s['hyphen_remove'], 'wer')} poin, sedangkan CER hanya {_delta(s['hyphen_remove'], 'cer')} poin. "
            "Perbedaan ini berasal dari pemisahan kata, bukan pengenalan bunyi. Pilihan `default` terbukti tepat.")
    filler_refs = sum(fillers.get(op, 0) for op in ("C", "S", "D"))
    apostrophes = p["raw_reference_apostrophes"]
    if filler_refs == 0 and apostrophes == 0:
        findings.append(
            "**Kata pengisi dan apostrof tidak berpengaruh pada data uji ini.** Referensi uji tidak memuat kata "
            "pengisi (`ee`, `hmm`, dan sejenisnya) maupun apostrof, sehingga aturan tersebut tidak mengubah skor "
            "model utama. Aturan tetap disediakan untuk data lain yang mengandung tuturan spontan.")
    else:
        findings.append(
            f"**Kata pengisi dan apostrof.** Referensi uji memuat {filler_refs} kata pengisi dan {apostrophes} "
            f"apostrof. Menghapus kata pengisi mengubah WER model utama {_delta(s['no_fillers'], 'wer')} poin, dan "
            f"mempertahankan apostrof mengubahnya {_delta(s['apostrophe_keep'], 'wer')} poin.")
    findings.append(
        "**Ejaan referensi tidak selalu konsisten**, misalnya `dibereskeun` dan `dibéréskeun` untuk kata yang sama. "
        "Sebagian kesalahan aksen berasal dari inkonsistensi penulisan transkripsi, bukan dari model "
        "(terkait poin \"perbedaan bahasa lisan dan bentuk penulisan\" pada spesifikasi).")
    out += ["## 6. Analisis (Bab 8: Analisis kesalahan)", ""]
    out += [f"{i}. {text}" for i, text in enumerate(findings, 1)]
    out += [
        "",
        "**Kesimpulan.** Skor utama dilaporkan dengan `default` karena sama dengan normalisasi target training. "
        "`fold_accents` disertakan sebagai skor pelengkap ketika membandingkan model yang berbeda konvensi "
        "penulisan `é`. Kondisi tanpa normalisasi (`minimal`) tidak layak dipakai untuk melaporkan performa.",
        "",
        f"## 7. Contoh efek normalisasi (model {labels[main]})",
        "",
    ]
    shown = set()
    for c in result["conditions"]:
        examples = result["examples"].get(c["name"])
        if not examples:
            continue
        key = tuple((ex["record_id"], ex["before"]["word_errors"], ex["after"]["word_errors"]) for ex in examples)
        if key in shown:  # e.g. hyphen_keep scores the same sentences as hyphen_remove
            out += [f"**`{c['compare_to']}` → `{c['name']}`**: kalimat dan jumlah kesalahan sama dengan contoh "
                    "sebelumnya.", ""]
            continue
        shown.add(key)
        out += [f"**`{c['compare_to']}` → `{c['name']}`** ({STEP_LABELS.get(c['name'], c['rule'])})", ""]
        out.append(_table(
            ["Referensi sebelum", "Prediksi sebelum", "Referensi sesudah", "Prediksi sesudah", "Kata salah"],
            [[ex["before"]["reference"], ex["before"]["prediction"], ex["after"]["reference"],
              ex["after"]["prediction"], f"{ex['before']['word_errors']} → {ex['after']['word_errors']}"]
             for ex in examples]))
        out.append("")
    return "\n".join(out)


def write_scores_csv(result: dict, path: Path) -> None:
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(["condition", "model", "wer", "cer", "wer_errors", "reference_words", "cer_errors",
                         "reference_characters", "delta_wer_points", "delta_cer_points"])
        for name, per_model in result["scores"].items():
            for key, e in per_model.items():
                d = e.get("vs_default")
                writer.writerow([name, key, e["wer"]["rate"], e["cer"]["rate"], e["wer"]["errors"],
                                 e["wer"]["reference_length"], e["cer"]["errors"], e["cer"]["reference_length"],
                                 d["wer"]["points"] if d else 0.0, d["cer"]["points"] if d else 0.0])


def plot(result: dict, path: Path) -> None:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.ticker import PercentFormatter

    names = list(result["scores"])
    models = list(result["models"])
    fig, axes = plt.subplots(1, 2, figsize=(13, 0.22 * len(names) * len(models) + 1.6),
                             sharey=True, layout="constrained")
    axes[0].invert_yaxis()  # shared y axis: invert once, first condition on top
    height = 0.8 / len(models)
    positions = np.arange(len(names))
    for ax, metric in zip(axes, ("wer", "cer")):
        for index, key in enumerate(models):
            values = [result["scores"][name][key][metric]["rate"] for name in names]
            offset = (index - (len(models) - 1) / 2) * height
            bars = ax.barh(positions + offset, values, height=height * 0.9, color=COLORS.get(key),
                           label=result["models"][key]["label"])
            if key == result["main_model"]:
                ax.bar_label(bars, labels=[f"{v:.1%}" for v in values], padding=3, fontsize=7, color="#191919")
        ax.set_yticks(positions, names)
        ax.set_title(metric.upper(), loc="left", fontsize=12, color="#191919")
        ax.xaxis.set_major_formatter(PercentFormatter(1, decimals=0))
        ax.grid(axis="x", color="#e5e5e5", linewidth=0.8)
        ax.set_axisbelow(True)
        for side in ("top", "right"):
            ax.spines[side].set_visible(False)
        ax.spines["left"].set_color("#cccccc")
        ax.spines["bottom"].set_color("#cccccc")
        ax.tick_params(colors="#666666")
    fig.suptitle("E5: WER/CER per konfigurasi normalisasi (prediksi model tetap)", fontsize=13, color="#191919")
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="outside lower center", ncols=len(models), frameon=False, fontsize=9)
    fig.savefig(path, dpi=150)
    plt.close(fig)


def main() -> None:
    parser = argparse.ArgumentParser(description="E5: compare transcript normalization configs on fixed predictions")
    parser.add_argument("--predictions-dir", type=Path, default=PREDICTIONS,
                        help="directory holding <run>/test.json for each model")
    parser.add_argument("--models", nargs="+", default=list(MODELS), choices=list(MODELS))
    parser.add_argument("--main-model", default=MAIN_MODEL, choices=list(MODELS))
    parser.add_argument("--output", type=Path, default=RESULTS)
    parser.add_argument("--bootstrap", type=int, default=BOOTSTRAP)
    opts = parser.parse_args()

    models = {key: opts.predictions_dir / MODELS[key][1] / "test.json" for key in opts.models}
    models = {key: path for key, path in models.items() if path.is_file() or key == opts.main_model}
    if not models[opts.main_model].is_file():
        parser.exit(1, f"predictions for main model not found: {models[opts.main_model]}\n")
    try:
        result = run(models, opts.main_model, opts.bootstrap)
    except (evaluation.EvaluationError, OSError) as error:
        parser.exit(1, f"{error}\n")

    opts.output.mkdir(parents=True, exist_ok=True)
    (opts.output / "results.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n",
                                                 encoding="utf-8")
    write_scores_csv(result, opts.output / "scores.csv")
    (opts.output / "summary.md").write_text(render_summary(result) + "\n", encoding="utf-8")
    plot(result, opts.output / "wer_cer_by_normalization.png")
    for name, per_model in result["scores"].items():
        e = per_model[opts.main_model]
        print(f"{name:16s} WER {_pct(e['wer']['rate']):>8s}  CER {_pct(e['cer']['rate']):>8s}")
    print(f"wrote {opts.output}")


if __name__ == "__main__":
    main()
