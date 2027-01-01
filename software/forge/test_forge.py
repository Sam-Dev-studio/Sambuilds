import tempfile
import unittest
from pathlib import Path

import forge


class ForgeTests(unittest.TestCase):
    def test_python_cli_scaffold(self):
        with tempfile.TemporaryDirectory() as tmp:
            dest = forge.scaffold("python-cli", "demo", Path(tmp))
            self.assertTrue((dest / "demo.py").exists())
            self.assertTrue((dest / "test_demo.py").exists())

    def test_c_tool_scaffold(self):
        with tempfile.TemporaryDirectory() as tmp:
            dest = forge.scaffold("c-tool", "demo", Path(tmp))
            self.assertTrue((dest / "demo.c").exists())
            self.assertTrue((dest / "Makefile").exists())

    def test_rejects_existing(self):
        with tempfile.TemporaryDirectory() as tmp:
            forge.scaffold("python-cli", "demo", Path(tmp))
            with self.assertRaises(FileExistsError):
                forge.scaffold("python-cli", "demo", Path(tmp))


if __name__ == "__main__":
    unittest.main()
