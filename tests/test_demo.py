import tempfile
import unittest
from pathlib import Path

import numpy as np

from src.demo import components
from src.demo.app import build_app
from src.inference.load_model import load_model
from src.inference.transcribe import InferenceError
from tests.test_inference import tiny_checkpoint, tone


class DemoTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.workspace = tempfile.TemporaryDirectory()
        tiny_checkpoint(Path(cls.workspace.name) / "best")
        cls.loaded = load_model(Path(cls.workspace.name), device="cpu")

    @classmethod
    def tearDownClass(cls):
        cls.workspace.cleanup()

    def test_microphone_stereo_int16_is_transposed(self):
        data = (np.stack([tone(1.0, 48_000)] * 2, axis=1) * 30_000).astype(np.int16)  # (samples, channels)
        waveform, rate = components.gradio_audio((48_000, data))
        self.assertEqual(waveform.shape, (2, 48_000))
        self.assertEqual(rate, 48_000)

    def test_missing_or_empty_audio_gives_message(self):
        with self.assertRaisesRegex(InferenceError, "Belum ada audio"):
            components.gradio_audio(None)
        with self.assertRaisesRegex(InferenceError, "kosong"):
            components.gradio_audio((16_000, np.array([], dtype=np.int16)))

    def test_transcribe_returns_text_and_timing_table(self):
        text, details = components.transcribe(self.loaded, (16_000, (tone(1.2) * 20_000).astype(np.int16)))
        self.assertTrue(text)
        self.assertIn("RTF", details)
        self.assertIn("1.20 s", details)

    def test_warm_up_runs_on_silence(self):
        components.warm_up(self.loaded, seconds=1.0, runs=1)

    def test_app_builds_without_examples(self):
        app = build_app(self.loaded, Path(self.workspace.name) / "missing.csv")
        self.assertEqual(app.title, "Sundanese ASR")


if __name__ == "__main__":
    unittest.main()
