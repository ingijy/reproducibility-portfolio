"""Failure-directed tests for pinned retrieval; no network requests."""
import hashlib
import sys
import tempfile
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import fetch_inputs


def item(payload=b"original\n"):
    return {"upstream_path": "example.csv", "local_path": "data/example.csv",
            "bytes": len(payload), "sha256": hashlib.sha256(payload).hexdigest(),
            "git_blob_sha1": hashlib.sha1(b"blob " + str(len(payload)).encode() + b"\0" + payload).hexdigest()}


class RetrievalChecks(unittest.TestCase):
    def test_corrupt_download_produces_no_source_file(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            with self.assertRaises(ValueError):
                fetch_inputs.acquire_files(root, [item()], lambda _: b"corrupt!\n")
            self.assertFalse((root / "data").exists())

    def test_conflicting_existing_source_is_preserved(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            p = root / "data/example.csv"
            p.parent.mkdir()
            p.write_bytes(b"someone else's file\n")
            with self.assertRaises(ValueError):
                fetch_inputs.acquire_files(root, [item()], lambda _: self.fail("Must not redownload over a file"))
            self.assertEqual(p.read_bytes(), b"someone else's file\n")

    def test_matching_cached_sources_are_reusable_offline(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            first = fetch_inputs.acquire_files(root, [item()], lambda _: b"original\n")
            second = fetch_inputs.acquire_files(root, [item()], lambda _: self.fail("Cached run must be offline"))
            self.assertEqual(first, second)
            self.assertEqual((root / "data/example.csv").read_bytes(), b"original\n")


if __name__ == "__main__":
    unittest.main()
