from unicodedata import normalize

import torch
from transformers import Wav2Vec2Config, Wav2Vec2CTCTokenizer, Wav2Vec2FeatureExtractor, Wav2Vec2ForCTC

from ..tokenizer.tokenizer import CTCTokenizer
from .load_pretrained import load_features

ADAPTER_MODEL = "facebook/mms-1b-all"

def extend_vocabulary(vocab: dict[str, int], texts) -> tuple[dict[str, int], dict[str, str | None]]:
    extended = dict(vocab)
    sources: dict[str, str | None] = {}
    for character in sorted({char for text in texts for char in text if char != " "}):
        if character in extended:
            continue
        base = normalize("NFKD", character)[0]
        sources[character] = base if base != character and base in vocab else None
        extended[character] = len(extended)
    return extended, sources


def grow_head(model: Wav2Vec2ForCTC, vocab: dict[str, int], sources: dict[str, str | None]) -> None:
    old = model.lm_head
    head = torch.nn.Linear(old.in_features, len(vocab), dtype=old.weight.dtype, device=old.weight.device)
    letters = [index for token, index in vocab.items() if token.isalpha() and index < old.out_features]
    with torch.no_grad():
        head.weight[:old.out_features] = old.weight
        head.bias[:old.out_features] = old.bias
        for character, base in sources.items():
            rows = [vocab[base]] if base is not None else letters
            head.weight[vocab[character]] = old.weight[rows].mean(dim=0)
            head.bias[vocab[character]] = old.bias[rows].mean()
    model.lm_head = head
    model.config.vocab_size = len(vocab)


def load_adapter_model(
    source: str, revision: str | None, language: str, project_tokenizer: CTCTokenizer, texts
) -> tuple[Wav2Vec2ForCTC, Wav2Vec2FeatureExtractor, CTCTokenizer]:
    mms = Wav2Vec2CTCTokenizer.from_pretrained(source, revision=revision, target_lang=language)
    config = Wav2Vec2Config.from_pretrained(source, revision=revision)
    if not config.adapter_attn_dim:
        raise ValueError(f"{source}: checkpoint has no language adapters")
    config.apply_spec_augment = False  # same as the main fine-tuning runs
    model = Wav2Vec2ForCTC.from_pretrained(source, config=config, revision=revision)
    model.load_adapter(language, revision=revision)

    vocab = mms.get_vocab()
    if sorted(vocab.values()) != list(range(model.config.vocab_size)):
        raise ValueError(f"{source}: '{language}' vocabulary does not match its CTC head")
    vocab, sources = extend_vocabulary(vocab, texts)
    grow_head(model, vocab, sources)
    model.config.pad_token_id = mms.pad_token_id
    model.config.bos_token_id = model.config.eos_token_id = None
    tokenizer = CTCTokenizer(vocab, pad_token=mms.pad_token, unk_token=mms.unk_token,
                             word_delimiter_token=mms.word_delimiter_token,
                             normalization_preset=project_tokenizer.normalization_preset)
    return model, load_features(source, revision), tokenizer


def adapter_optimizer(model: Wav2Vec2ForCTC, learning_rate: float) -> torch.optim.Optimizer:
    model.freeze_base_model()
    for parameter in model._get_adapters().values():  # attention adapters + CTC head
        parameter.requires_grad = True
    return torch.optim.AdamW((p for p in model.parameters() if p.requires_grad), lr=learning_rate)


# Compact checkpoints: only the trained adapter and CTC head (about 9 MB instead of 3.9 GB). The frozen
# 1B base is reloaded from the pinned Hugging Face revision, so checkpoints move easily between machines.
ADAPTER_WEIGHTS = "adapter.safetensors"
BASE_FILE = "base_model.json"


def trainable_state(model: Wav2Vec2ForCTC) -> dict[str, torch.Tensor]:
    return {name: parameter.detach().cpu().contiguous() for name, parameter in model._get_adapters().items()}


def load_trainable_state(model: Wav2Vec2ForCTC, state: dict[str, torch.Tensor]) -> None:
    expected = set(model._get_adapters())
    if set(state) != expected:
        raise ValueError(f"Adapter state does not match the model: {sorted(set(state) ^ expected)[:5]}")
    model.load_state_dict(state, strict=False)


def save_adapter_checkpoint(directory, model, features, tokenizer, source: str, revision: str | None) -> None:
    import json
    from pathlib import Path
    from tempfile import TemporaryDirectory

    from safetensors.torch import save_file

    with TemporaryDirectory(dir=directory) as staging:
        staging = Path(staging)
        save_file(trainable_state(model), staging / ADAPTER_WEIGHTS)
        model.config.save_pretrained(staging)
        features.save_pretrained(staging)
        tokenizer.save(staging)
        (staging / BASE_FILE).write_text(json.dumps({"source": source, "revision": revision}) + "\n")
        for item in staging.iterdir():
            item.replace(Path(directory) / item.name)


def load_adapter_checkpoint(directory) -> Wav2Vec2ForCTC:
    import json
    from pathlib import Path
    from safetensors.torch import load_file

    directory = Path(directory)
    base = json.loads((directory / BASE_FILE).read_text())
    config = Wav2Vec2Config.from_pretrained(directory)
    from transformers.utils import logging
    previous = logging.get_verbosity()
    logging.set_verbosity_error()
    try:
        model = Wav2Vec2ForCTC.from_pretrained(base["source"], revision=base["revision"], config=config, ignore_mismatched_sizes=True)
    finally:
        logging.set_verbosity(previous)
    load_trainable_state(model, load_file(directory / ADAPTER_WEIGHTS))
    return model
