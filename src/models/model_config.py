from transformers import Wav2Vec2Config

from ..tokenizer.tokenizer import CTCTokenizer


MODEL_REVISIONS = {
    "facebook/mms-300m": "4ee317ce793c53dbc041fc4376c7558292dd38dc",
    "facebook/mms-1b": "0d2f7adb9903d98894d70ae11f7fbdfc8cb71a69",
    "facebook/mms-1b-all": "3d33597edbdaaba14a8e858e2c8caa76e3cec0cd",
    "facebook/wav2vec2-base": "0b5b8e868dd84f03fd87d01f9c4ff0f080fecfe8",
    "facebook/wav2vec2-xls-r-300m": "1a640f32ac3e39899438a2931f9924c02f080a54",
}
BASE_MODEL = "facebook/mms-300m"
BASE_REVISION = MODEL_REVISIONS[BASE_MODEL]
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
