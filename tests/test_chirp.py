import base64
import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from engine.voice import chirp


def segment(word, start, stop):
    return {"text": word, "offsets": {"from": start, "to": stop}}


class TestChirp(unittest.TestCase):
    def test_preserves_script_and_interpolates_merged_tokens(self):
        segments = [segment(" test", 100, 350), segment(" 3HD", 350, 750),
                    segment(" now", 750, 1200)]
        words = chirp._align("Test 3 HD now!", segments, 1.1)
        self.assertEqual([w["w"] for w in words], ["Test", "3", "HD", "now!"])
        self.assertEqual([w["s"] for w in words], [0.1, 0.35, 0.55, 0.75])
        self.assertEqual(words[-1]["e"], 1.1)

    def test_duplicate_starts_and_bad_transcripts(self):
        segments = [segment("one", 0, 0), segment("two", 0, 400)]
        words = chirp._align("one two", segments, 0.5)
        self.assertEqual(words[1]["s"], 0.2)
        with self.assertRaises(ValueError):
            chirp._align("unrelated script", segments, 0.5)

    @patch.object(chirp, "_api")
    def test_rejects_invalid_input_before_cloud_request(self, api):
        for text in (" ", "é" * 2501):
            with self.assertRaises(ValueError):
                chirp.synthesize(Path("."), text)
        api.assert_not_called()

    @patch.object(chirp, "_timings")
    @patch.object(chirp, "_api")
    def test_output_and_failed_retry(self, api, timing):
        with TemporaryDirectory() as tmp, patch("shutil.which", return_value="whisper-cli"), \
                patch.dict("os.environ", WHISPER_MODEL=__file__):
            folder = Path(tmp)
            api.return_value = {"audioContent": base64.b64encode(b"voice")}
            timing.return_value = [{"w": "Hello", "s": 0.0, "e": 0.5}]
            chirp.synthesize(folder, "Hello")
            self.assertEqual(api.call_args.args[1]["voice"]["name"], chirp.DEFAULT_VOICE)
            self.assertEqual(json.loads((folder / "words.json").read_text()), timing.return_value)
            api.return_value = {"audioContent": base64.b64encode(b"other")}
            timing.side_effect = ValueError("Bad timing")
            with self.assertRaises(ValueError):
                chirp.synthesize(folder, "Other")
            self.assertEqual((folder / "voice.mp3").read_bytes(), b"voice")
