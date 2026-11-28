import torch
from torch.utils.data import DataLoader
from transformers import Wav2Vec2ForCTC

from ..models.wav2vec_ctc import ctc_step, decode_batch
from ..tokenizer.tokenizer import CTCTokenizer
from .callbacks import ErrorRates


def train_epoch(
    model: Wav2Vec2ForCTC, batches: DataLoader, optimizer: torch.optim.Optimizer,
    device: torch.device, accumulation: int, *, head_only: bool = False,
) -> float:
    model.train()
    if head_only:
        model.wav2vec2.eval()
    total = 0.0
    optimizer.zero_grad(set_to_none=True)
    for index, batch in enumerate(batches):
        if index % accumulation == 0:
            group_size = min(accumulation * batches.batch_size, len(batches.dataset) - index * batches.batch_size)
        loss, _, _ = ctc_step(model, batch, device)
        total += loss.item() * len(batch.records)
        (loss * (len(batch.records) / group_size)).backward()
        if (index + 1) % accumulation == 0 or index + 1 == len(batches):
            torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0, error_if_nonfinite=True)
            optimizer.step()
            optimizer.zero_grad(set_to_none=True)
    return total / len(batches.dataset)


@torch.no_grad()
def validate(
    model: Wav2Vec2ForCTC, batches: DataLoader, device: torch.device, tokenizer: CTCTokenizer,
    examples: list[dict[str, str]] | None = None,
) -> dict[str, float]:
    model.eval()
    total = 0.0
    errors = ErrorRates()
    for batch in batches:
        loss, logits, lengths = ctc_step(model, batch, device)
        total += loss.item() * len(batch.records)
        for record, prediction in zip(batch.records, decode_batch(logits, lengths, tokenizer)):
            errors.add(record.text, prediction)
            if examples is not None:
                examples.append({"record_id": record.record_id, "reference": record.text, "prediction": prediction})
    return {"loss": total / len(batches.dataset), **errors.rates()}
