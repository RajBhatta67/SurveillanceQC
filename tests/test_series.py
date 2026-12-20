"""Exercise the public-series verification with synthetic inputs only."""

import tempfile
import unittest
from pathlib import Path

from tools.validate_series import read, verify


class SeriesValidation(unittest.TestCase):
    def test_controlled_changes(self):
        with tempfile.TemporaryDirectory() as temp:
            verify([3] * 72, [2] * 72, [1] * 72, [10] * 72, Path(temp))

    def test_component_disagreement(self):
        with (
            tempfile.TemporaryDirectory() as temp,
            self.assertRaisesRegex(ValueError, "component totals"),
        ):
            verify([4] * 72, [2] * 72, [1] * 72, [10] * 72, Path(temp))

    def test_changed_download_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "ldeaths.csv").write_bytes(b"different")
            with self.assertRaisesRegex(ValueError, "digest"):
                read(root, "ldeaths.csv", 1974)
