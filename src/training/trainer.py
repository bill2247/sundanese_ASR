import torch
from torch.utils.data import DataLoader
from transformers import Wav2Vec2ForCTC

from ..models.wav2vec_ctc import ctc_step
from ..tokenizer.tokenizer import CTCTokenizer
from .callbacks import ErrorRates


def train_epoch(
    model: Wav2Vec2ForCTC, batches: DataLoader, optimizer: torch.optim.Optimizer,
    device: torch.device, accumulation: int, *, head_only: bool = False,
    scheduler: torch.optim.lr_scheduler.LRScheduler | None = None,
    scaler: torch.amp.GradScaler | None = None,
    frozen_eval: bool = False, diagnostics: dict | None = None,
) -> float:
    model.train()
    if head_only:
        model.wav2vec2.eval()
    elif frozen_eval:
        for module in model.modules():
            parameters = tuple(module.parameters())
            if parameters and not any(parameter.requires_grad for parameter in parameters):
                module.eval()
    total = 0.0
    optimizer.zero_grad(set_to_none=True)
    for index, batch in enumerate(batches):
        if index % accumulation == 0:
            group_size = min(accumulation * batches.batch_size, len(batches.dataset) - index * batches.batch_size)
        loss, _, _ = ctc_step(model, batch, device, amp=scaler is not None)
        total += loss.item() * len(batch.records)
        step_loss = loss * (len(batch.records) / group_size)
        if scaler is None:
            step_loss.backward()
        else:
            scaler.scale(step_loss).backward()
        if (index + 1) % accumulation == 0 or index + 1 == len(batches):
            updated = True
            if scaler is None:
                scale = None
            else:
                scale = scaler.get_scale()
                scaler.unscale_(optimizer)
            if diagnostics is not None:
                diagnostics["optimizer_attempts"] += 1
                if diagnostics["optimizer_attempts"] % 20 == 1 or index + 1 == len(batches):
                    for name, parameters in (("head", model.lm_head.parameters()),
                                             ("backbone", model.wav2vec2.parameters())):
                        norms = [p.grad.detach().float().norm() for p in parameters if p.grad is not None]
                        if norms:
                            norm = torch.stack(norms).norm().item()
                            if norm < float("inf"):
                                key = f"max_{name}_grad_norm"
                                diagnostics[key] = max(diagnostics[key], norm)
            torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0, error_if_nonfinite=scaler is None)
            if scaler is None:
                optimizer.step()
            else:
                scaler.step(optimizer)
                scaler.update()
                updated = scaler.get_scale() >= scale
            if diagnostics is not None and not updated:
                diagnostics["overflow_steps"] += 1
            if scheduler is not None and updated:
                scheduler.step()
            optimizer.zero_grad(set_to_none=True)
    return total / len(batches.dataset)


@torch.no_grad()
def validate(
    model: Wav2Vec2ForCTC, batches: DataLoader, device: torch.device, tokenizer: CTCTokenizer,
    examples: list[dict[str, str]] | None = None,
    *, monitor: bool = False,
) -> dict:
    model.eval()
    total = 0.0
    errors = ErrorRates()
    sources: dict[str, ErrorRates] = {}
    frames = blanks = delimiters = predicted_words = empty = 0
    for batch in batches:
        loss, logits, lengths = ctc_step(model, batch, device)
        total += loss.item() * len(batch.records)
        frame_ids = logits.argmax(dim=-1).cpu().numpy()
        for record, row, length in zip(batch.records, frame_ids, lengths.tolist(), strict=True):
            ids = row[:length]
            prediction = tokenizer.ctc_decode(ids)
            errors.add(record.text, prediction)
            if monitor:
                source = record.record_id.split(":", 1)[0] if ":" in record.record_id else "corpus"
                sources.setdefault(source, ErrorRates()).add(record.text, prediction)
                frames += length
                blanks += int((ids == tokenizer.blank_id).sum())
                delimiters += int((ids == tokenizer.word_delimiter_id).sum())
                predicted_words += len(prediction.split())
                empty += int(not prediction)
            if examples is not None:
                examples.append({"record_id": record.record_id, "reference": record.text, "prediction": prediction})
    result = {"loss": total / len(batches.dataset), **errors.rates()}
    if monitor:
        result.update({
            "by_source": {source: source_errors.rates() for source, source_errors in sources.items()},
            "blank_frame_rate": blanks / frames,
            "word_delimiter_frame_rate": delimiters / frames,
            "empty_prediction_rate": empty / len(batches.dataset),
            "predicted_word_ratio": predicted_words / errors.words,
        })
    return result
