import torch
from torch import Tensor
from torch.nn.functional import ctc_loss
from transformers import Wav2Vec2ForCTC

from ..tokenizer.tokenizer import CTCTokenizer
from ..training.batches import Batch


def freeze_features(model: Wav2Vec2ForCTC, frozen: bool) -> int:
    encoder = model.wav2vec2.feature_extractor
    if frozen:
        model.freeze_feature_encoder()
    return sum(parameter.numel() for parameter in encoder.parameters() if parameter.requires_grad)


def ctc_step(
    model: Wav2Vec2ForCTC, batch: Batch, device: torch.device, *, amp: bool = False
) -> tuple[Tensor, Tensor, Tensor]:
    lengths = batch.mask.sum(dim=-1)
    for kernel, stride in zip(model.config.conv_kernel, model.config.conv_stride):
        lengths = (lengths - kernel) // stride + 1
    invalid = (batch.target_lengths == 0) | (lengths < batch.minimum_frames)
    if invalid.any():
        names = ", ".join(batch.records[index].record_id for index in invalid.nonzero().flatten().tolist())
        raise ValueError(f"Audio too short or transcript empty for CTC: {names}")

    mask = batch.mask.to(device) if model.config.feat_extract_norm == "layer" else None
    if amp:
        with torch.autocast(device_type="cuda", dtype=torch.float16):
            logits = model(batch.audio.to(device), attention_mask=mask).logits
    else:
        logits = model(batch.audio.to(device), attention_mask=mask).logits
    log_probs = logits.float().log_softmax(dim=-1).transpose(0, 1)
    if device.type == "mps":
        log_probs = log_probs.cpu()
    loss = ctc_loss(
        log_probs, batch.labels.to(log_probs.device), lengths, batch.target_lengths,
        blank=model.config.pad_token_id,
    )
    return loss, logits, lengths


def decode_batch(logits: Tensor, lengths: Tensor, tokenizer: CTCTokenizer) -> list[str]:
    frame_ids = logits.argmax(dim=-1).cpu().numpy()
    return [tokenizer.ctc_decode(row[:length]) for row, length in zip(frame_ids, lengths.tolist())]
