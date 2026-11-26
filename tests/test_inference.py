import csv
import tempfile
import unittest
from pathlib import Path

import numpy as np
import torch
from torch.utils.data import DataLoader
from transformers import Wav2Vec2Config, Wav2Vec2FeatureExtractor, Wav2Vec2ForCTC

from src.inference.batch_inference import folder_items, manifest_items, run_batches
from src.inference.load_model import load_model, resolve_checkpoint
from src.inference.transcribe import InferenceError, prepare_audio, transcribe_file
from src.preprocessing.audio_loader import save_wav_pcm16
from src.tokenizer.tokenizer import CTCTokenizer
from src.training.batches import FIELDS, AudioSet, Collate, read_manifest
from src.training.save_checkpoint import save_model
from src.training.trainer import validate


ROOT = Path(__file__).resolve().parents[1]


def tiny_checkpoint(directory: Path) -> None:
    """A randomly initialised, very small wav2vec2 CTC model with the project tokenizer."""
    tokenizer = CTCTokenizer.load(ROOT / "data" / "tokenizer")
    torch.manual_seed(0)
    config = Wav2Vec2Config(
        hidden_size=32, num_hidden_layers=2, num_attention_heads=2, intermediate_size=64,
        conv_dim=(16,) * 7, num_conv_pos_embeddings=16, num_conv_pos_embedding_groups=2,
        vocab_size=tokenizer.vocab_size, pad_token_id=tokenizer.blank_id,
        bos_token_id=None, eos_token_id=None, apply_spec_augment=False,
    )
    features = Wav2Vec2FeatureExtractor(sampling_rate=16_000, padding_value=0.0, return_attention_mask=False)
    directory.mkdir(parents=True)
    save_model(directory, Wav2Vec2ForCTC(config), features, tokenizer)


def tone(seconds: float, rate: int = 16_000, frequency: float = 220.0) -> np.ndarray:
    time = np.arange(int(seconds * rate)) / rate
    return (0.5 * np.sin(2 * np.pi * frequency * time)).astype(np.float32)


class InferenceTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.workspace = tempfile.TemporaryDirectory()
        cls.root = Path(cls.workspace.name)
        tiny_checkpoint(cls.root / "run" / "best")
        cls.loaded = load_model(cls.root / "run", device="cpu")

    @classmethod
    def tearDownClass(cls):
        cls.workspace.cleanup()

    def test_resolves_run_and_checkpoint_directories(self):
        best = self.root / "run" / "best"
        self.assertEqual(resolve_checkpoint(self.root / "run"), best)
        self.assertEqual(resolve_checkpoint(best), best)
        with self.assertRaises(FileNotFoundError):
            resolve_checkpoint(self.root / "missing")

    def test_manifest_predictions_match_training_evaluation(self):
        folder = self.root / "manifest"
        rows = []
        for index, (seconds, text) in enumerate(((0.6, "a"), (1.4, "halo abdi"), (1.0, "nami"))):
            relative = f"audio/{index}.wav"
            save_wav_pcm16(folder / relative, tone(seconds, frequency=200.0 + 90 * index), 16_000)
            rows.append({"record_id": f"r{index}", "speaker_id": "s1", "split": "test",
                         "processed_audio_path": relative, "sample_rate": "16000", "transcript_normalized": text})
        manifest = folder / "manifest.csv"
        with manifest.open("w", encoding="utf-8", newline="") as stream:
            writer = csv.DictWriter(stream, fieldnames=FIELDS)
            writer.writeheader()
            writer.writerows(rows)

        items = manifest_items(manifest, "test")
        loaded = self.loaded
        batches = DataLoader(AudioSet(read_manifest(manifest)["test"], None, 0),
                             batch_size=2, collate_fn=Collate(loaded.features, loaded.tokenizer))
        examples = []
        validate(loaded.model, batches, loaded.device, loaded.tokenizer, examples)
        ours = run_batches(loaded, items, batch_size=2, preprocess=False)
        self.assertEqual([row["prediction"] for row in ours], [row["prediction"] for row in examples])
        self.assertEqual([row["record_id"] for row in ours], [row["record_id"] for row in examples])

    def test_raw_audio_is_preprocessed_to_16k_mono(self):
        stereo = (np.stack([tone(1.0, 44_100), tone(1.0, 44_100)]) * 20_000).astype(np.int16)
        signal = prepare_audio(stereo, 44_100)
        self.assertEqual(signal.ndim, 1)
        self.assertEqual(len(signal), 16_000)
        self.assertAlmostEqual(float(np.abs(signal).max()), 10 ** (-1 / 20), places=2)

    def test_unprocessed_audio_is_rejected_without_preprocessing(self):
        with self.assertRaises(InferenceError):
            prepare_audio(tone(1.0, 44_100), 44_100, preprocess=False)

    def test_too_short_audio_raises_clear_error(self):
        path = self.root / "short.wav"
        save_wav_pcm16(path, tone(0.01), 16_000)
        with self.assertRaisesRegex(InferenceError, "too short"):
            transcribe_file(self.loaded, path)

    def test_batch_keeps_going_after_a_broken_file(self):
        folder = self.root / "folder"
        save_wav_pcm16(folder / "a.wav", tone(1.0), 16_000)
        save_wav_pcm16(folder / "nested" / "c.wav", tone(0.8), 16_000)
        (folder / "b.wav").write_text("not audio", encoding="utf-8")
        rows = run_batches(self.loaded, folder_items(folder), batch_size=2, preprocess=True)
        self.assertEqual([row["record_id"] for row in rows], ["a.wav", "b.wav", "nested/c.wav"])
        self.assertIsNone(rows[0]["error"])
        self.assertIn("invalid_wav", rows[1]["error"])
        self.assertIsNone(rows[2]["error"])
        self.assertIsInstance(rows[2]["prediction"], str)


if __name__ == "__main__":
    unittest.main()
