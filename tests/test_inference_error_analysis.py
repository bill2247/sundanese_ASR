import tempfile
import unittest
from pathlib import Path

from experiments.inference_efficiency.error_analysis import long_audio, recordings, render, score
from src.inference.load_model import load_model
from src.preprocessing.audio_loader import save_wav_pcm16
from tests.test_inference import tiny_checkpoint, tone


class InferenceErrorAnalysisTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.workspace = tempfile.TemporaryDirectory()
        cls.root = Path(cls.workspace.name)
        tiny_checkpoint(cls.root / "run" / "best")
        cls.loaded = load_model(cls.root / "run", device="cpu")

    @classmethod
    def tearDownClass(cls):
        cls.workspace.cleanup()

    def test_score_matches_word_and_character_errors(self):
        result = score([("nami abdi", "nami abdy")])
        self.assertEqual(result["wer"], 0.5)
        self.assertAlmostEqual(result["cer"], 1 / 9)

    def test_long_audio_joins_whole_utterances_with_gaps(self):
        utterances = [{"record_id": f"r{i}", "signal": tone(1.0, frequency=200 + 50 * i), "reference": f"kata{i}"}
                      for i in range(4)]
        result = long_audio(self.loaded, utterances, targets=[2.5], count=2, gap=0.5, seed=0)
        sample = result["samples"][0]
        self.assertEqual(sample["utterances"], 2)  # 1.5 s after the first, 3.0 s after the second
        self.assertAlmostEqual(sample["duration_seconds"], 2.5)  # two 1 s utterances and one 0.5 s gap
        self.assertEqual(len(sample["reference"].split()), 2)
        self.assertEqual(result["summary"][0]["samples"], 2)
        self.assertIn("Audio panjang", render({"model": self.loaded.info(), "long_audio": result}))

    def test_recordings_report_broken_files_and_continue(self):
        folder = self.root / "recordings"
        save_wav_pcm16(folder / "a.wav", tone(1.0, 44_100), 44_100)
        (folder / "b.wav").write_text("not audio", encoding="utf-8")
        (folder / "references.csv").write_text(
            "file,reference,condition\na.wav,\"Halo, Abdi!\",quiet\nb.wav,halo,noisy\n", encoding="utf-8")
        result = recordings(self.loaded, folder)
        self.assertEqual(result["files"][0]["reference"], "halo abdi")
        self.assertIn("prediction", result["files"][0])
        self.assertIn("invalid_wav", result["files"][1]["error"])
        self.assertEqual([group["condition"] for group in result["summary"]], ["quiet"])


if __name__ == "__main__":
    unittest.main()
