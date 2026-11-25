from transformers import Wav2Vec2Config

from ..tokenizer.tokenizer import CTCTokenizer


BASE_MODEL = "facebook/wav2vec2-base"
BASE_REVISION = "0b5b8e868dd84f03fd87d01f9c4ff0f080fecfe8"
SAMPLE_RATE = 16_000


def ctc_config(config: Wav2Vec2Config, tokenizer: CTCTokenizer) -> Wav2Vec2Config:
    if config.add_adapter:
        raise ValueError("Wav2vec 2.0 checkpoints with adapter layers are unsupported")
    config.vocab_size = tokenizer.vocab_size
    config.pad_token_id = tokenizer.blank_id
    config.bos_token_id = None
    config.eos_token_id = None
    config.apply_spec_augment = False
    if hasattr(config, "gradient_checkpointing"):
        del config.gradient_checkpointing
    return config
