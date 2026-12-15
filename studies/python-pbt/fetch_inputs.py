"""Retrieve pinned public authors' files, preserving their bytes and license."""
from __future__ import annotations
import hashlib
import json
import sys
from pathlib import Path
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parent
COMMIT = "29ef46af8d3a966118bf33890da9468c31422fa2"
BASE_URL = f"https://raw.githubusercontent.com/ucsd-salad/python-pbt-eval/{COMMIT}/"
SOURCES = [
    {"upstream_path": "mutation-testing/data/param_sweep_times_df.csv",
     "local_path": "data/param_sweep_times_df.csv", "bytes": 4004007,
     "git_blob_sha1": "30fe6baa88cc05b1fae17b6648cf4fd6df1fbc34",
     "sha256": "466d767afe98e0addfcfd1c63f9273d624ddc6fbdb08fb6215080ba98ad8cea4"},
    {"upstream_path": "pbt-classification/analysis/figures.ipynb",
     "local_path": "sources/figures.ipynb", "bytes": 1258210,
     "git_blob_sha1": "9058a6cd573b0a95d5f4b64b9ffb93787a99c895"},
    {"upstream_path": "pbt-classification/pyproject.toml",
     "local_path": "sources/pyproject.toml", "bytes": 596,
     "git_blob_sha1": "c35bef04ae96b0e9dbf67aefd916d6026c8e0f0d"},
    {"upstream_path": "README.md", "local_path": "sources/README.md", "bytes": 6809,
     "git_blob_sha1": "99cf714bfca98b159ea6e8f5aae64152db0cff5d"},
    {"upstream_path": "LICENSE.txt", "local_path": "sources/LICENSE.txt", "bytes": 18657,
     "git_blob_sha1": "da6ab6cc8f333d7e89a99812866df8f24374d47c"}]


def validate(payload: bytes, item: dict) -> dict:
    blob = hashlib.sha1(b"blob " + str(len(payload)).encode("ascii") + b"\0" + payload).hexdigest()
    digest = hashlib.sha256(payload).hexdigest()
    if len(payload) != item["bytes"] or blob != item["git_blob_sha1"]:
        raise ValueError(f"Source identity mismatch: {item['local_path']}")
    if item.get("sha256") and digest != item["sha256"]:
        raise ValueError(f"Source SHA-256 mismatch: {item['local_path']}")
    return {**item, "sha256": digest, "url": BASE_URL + item["upstream_path"]}


def download_source(item: dict) -> bytes:
    request = Request(BASE_URL + item["upstream_path"], headers={"User-Agent": "reproducibility-portfolio/1"})
    with urlopen(request, timeout=30) as response:
        return response.read(item["bytes"] + 1)


def acquire_files(root: Path, sources=None, downloader=None) -> list[dict]:
    """Validate all inputs before writing; never overwrite a source file."""
    sources = SOURCES if sources is None else sources
    downloader = download_source if downloader is None else downloader
    pending, records = [], []
    for item in sources:
        target = root / item["local_path"]
        if target.exists():
            payload = target.read_bytes()
        else:
            payload = downloader(item)
            pending.append((target, payload))
        records.append(validate(payload, item))
    for target, payload in pending:
        target.parent.mkdir(parents=True, exist_ok=True)
        with target.open("xb") as stream:
            stream.write(payload)
    return records


def main() -> int:
    try:
        records = acquire_files(ROOT)
        manifest = {"repository": "https://github.com/ucsd-salad/python-pbt-eval",
                    "commit": COMMIT, "upstream_license": "CC BY 4.0",
                    "files": records}
        text = json.dumps(manifest, indent=2) + "\n"
        target = ROOT / "SOURCE_MANIFEST.json"
        if target.exists() and target.read_bytes() != text.encode("utf-8"):
            raise FileExistsError("Existing SOURCE_MANIFEST.json differs; it was preserved")
        if not target.exists():
            with target.open("xb") as stream:
                stream.write(text.encode("utf-8"))
        for item in records:
            print(f"VERIFIED {item['local_path']} {item['bytes']} bytes SHA256={item['sha256']}")
        print("All five pinned source files verified; computation can proceed offline.")
        return 0
    except (OSError, ValueError) as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
