import contextlib
import io
import sys
import subprocess
import tempfile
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

    def test_wrong_type_rejected(self):
        with self.assertRaises(ValueError):
            self.run_config("--out_dir=123")

    def test_option_requires_value(self):
        with self.assertRaises(ValueError):
            self.run_config("--out_dir")

    def test_config_filename_with_equals(self):
        with tempfile.TemporaryDirectory() as tmp:
            config = Path(tmp) / "run=a.py"
            config.write_text("batch_size = 32")
            self.assertEqual(self.run_config(str(config))["batch_size"], 32)

    def test_optimized_python_preserves_type_validation(self):
        script = str(Path(__file__).resolve().parents[1] / "configurator.py")
        code = ("import sys; sys.argv=['sample.py','--out_dir=123']; "
                "out_dir='original'; exec(open(" + repr(script) + ").read())")
        proc = subprocess.run([sys.executable, "-O", "-c", code],
                              capture_output=True, text=True)
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("Type mismatch", proc.stderr)


if __name__ == "__main__":
    unittest.main()
