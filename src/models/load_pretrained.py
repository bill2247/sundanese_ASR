from pathlib import Path

from transformers import Wav2Vec2Config, Wav2Vec2FeatureExtractor, Wav2Vec2ForCTC

from ..tokenizer.tokenizer import CTCTokenizer
from .model_config import SAMPLE_RATE, ctc_config


def load_features(source: str, revision: str | None = None) -> Wav2Vec2FeatureExtractor:
    features = Wav2Vec2FeatureExtractor.from_pretrained(source, revision=revision)
    if (features.sampling_rate, features.padding_value, features.padding_side) != (SAMPLE_RATE, 0, "right"):
        raise ValueError(f"{source}: expected a 16 kHz feature extractor with zero padding on the right")
    return features


def load_pretrained(
    source: str, revision: str | None, tokenizer: CTCTokenizer
) -> tuple[Wav2Vec2ForCTC, Wav2Vec2FeatureExtractor]:
    config = Wav2Vec2Config.from_pretrained(source, revision=revision)
    model, loading = Wav2Vec2ForCTC.from_pretrained(
        source, config=ctc_config(config, tokenizer), revision=revision, output_loading_info=True
    )
    missing = set(loading["missing_keys"])
    if missing != {"lm_head.weight", "lm_head.bias"} or loading["mismatched_keys"]:
        raise ValueError(f"{source}: expected pretrained encoder weights and a new CTC head, got {loading}")
    return model, load_features(source, revision)


def load_checkpoint(directory: Path) -> tuple[Wav2Vec2ForCTC, Wav2Vec2FeatureExtractor, CTCTokenizer]:
    from .mms_adapter import BASE_FILE, load_adapter_checkpoint

    if (Path(directory) / BASE_FILE).is_file():
        model = load_adapter_checkpoint(directory)
    else:
        model = Wav2Vec2ForCTC.from_pretrained(directory, local_files_only=True, use_safetensors=True)
    tokenizer = CTCTokenizer.load(directory)
    if (model.config.vocab_size, model.config.pad_token_id) != (tokenizer.vocab_size, tokenizer.blank_id):
        raise ValueError(f"{directory}: model vocabulary or CTC blank does not match the tokenizer")
    return model, load_features(str(directory)), tokenizer
