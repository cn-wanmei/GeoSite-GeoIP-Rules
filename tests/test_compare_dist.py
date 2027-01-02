import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from compare_dist import compare  # noqa: E402


def manifest(paths, files=100, values=1000):
    return {"files": [{"path": p} for p in paths], "file_count": files,
            "clients": {"loon": {"rule_files": 10, "values": values}}}


class CompareDistTest(unittest.TestCase):
    def test_same_passes(self):
        self.assertEqual(compare(manifest(["a"]), manifest(["a", "b"])), [])

    def test_deleted_path_fails_by_default(self):
        failures = compare(manifest(["a", "b"]), manifest(["a"]))
        self.assertTrue(any("deleted" in f for f in failures))
        self.assertEqual(compare(manifest(["a", "b"]), manifest(["a"]),
                                 allow_path_deletions=True), [])

    def test_value_drop_over_threshold_fails(self):
        failures = compare(manifest(["a"], values=1000),
                           manifest(["a"], values=900))
        self.assertTrue(any("values dropped" in f for f in failures))
        self.assertEqual(compare(manifest(["a"], values=1000),
                                 manifest(["a"], values=960)), [])


if __name__ == "__main__":
    unittest.main()
