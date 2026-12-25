import contextlib
import io
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

SOURCE = (Path(__file__).resolve().parents[1] / "configurator.py").read_text()


class ConfiguratorTests(unittest.TestCase):
    def run_config(self, *args):
        values = {"out_dir": "default", "batch_size": 16}
        with patch.object(sys, "argv", ["sample.py", *args]), contextlib.redirect_stdout(io.StringIO()):
            exec(compile(SOURCE, "configurator.py", "exec"), values)
        return values

    def test_string_with_equals(self):
        self.assertEqual(self.run_config("--out_dir=run/a=b=c")["out_dir"], "run/a=b=c")

    def test_numeric_override(self):
        self.assertEqual(self.run_config("--batch_size=32")["batch_size"], 32)

    def test_unknown_override_rejected(self):
        with self.assertRaises(ValueError):
            self.run_config("--unknown=1")


if __name__ == "__main__":
    unittest.main()
