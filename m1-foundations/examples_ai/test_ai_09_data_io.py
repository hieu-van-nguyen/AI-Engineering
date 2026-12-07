"""Data I/O for ML datasets using only the standard library and NumPy.

Topic: CSV, JSON, JSON Lines, .npy/.npz, line iteration, pathlib globbing,
batched reading, UTF-8 round trips, atomic writes and checksummed manifests.
All files live under pytest's tmp_path.

AI Examples 081-090.
"""

import csv
import hashlib
import json
import os
import tempfile
from collections.abc import Iterator
from pathlib import Path
from typing import Any

import numpy as np
import pytest


# AI Example 081: CSV with DictWriter and DictReader
def write_csv(path: Path, rows: list[dict[str, Any]], fields: list[str]) -> None:
    # newline="" lets the csv module control line endings itself.
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def test_081_csv_dictreader_dictwriter(tmp_path: Path) -> None:
    path = tmp_path / "train.csv"
    rows = [
        {"text": "hello, world", "label": 1},  # embedded comma gets quoted
        {"text": 'say "hi"', "label": 0},
    ]
    write_csv(path, rows, ["text", "label"])
    back = read_csv(path)
    assert back[0]["text"] == "hello, world"
    assert back[1]["text"] == 'say "hi"'
    # CSV has no types: everything comes back as str and must be cast.
    assert back[0]["label"] == "1"
    assert [int(r["label"]) for r in back] == [1, 0]


# AI Example 082: JSON dump and load (and what does not survive)
def test_082_json_round_trip(tmp_path: Path) -> None:
    path = tmp_path / "config.json"
    config = {"lr": 0.001, "layers": [64, 32], "name": "mlp", "dropout": None}
    path.write_text(json.dumps(config, indent=2, sort_keys=True), encoding="utf-8")
    assert json.loads(path.read_text(encoding="utf-8")) == config
    with path.open("r", encoding="utf-8") as f:
        assert json.load(f)["layers"] == [64, 32]
    # Lossy cases: tuples become lists, int keys become strings.
    lossy = json.loads(json.dumps({"shape": (2, 3), 1: "a"}))
    assert lossy == {"shape": [2, 3], "1": "a"}
    with pytest.raises(TypeError):
        json.dumps({"w": np.zeros(2)})  # ndarrays need .tolist() first
    assert json.loads(json.dumps({"w": np.zeros(2).tolist()})) == {"w": [0.0, 0.0]}


# AI Example 083: Streaming JSON Lines
def iter_jsonl(path: Path) -> Iterator[dict[str, Any]]:
    # A generator reads one record at a time: memory stays flat for huge files.
    with path.open("r", encoding="utf-8") as f:
        for line in f:
            if line.strip():  # tolerate blank lines
                yield json.loads(line)


def test_083_jsonl_streaming_read(tmp_path: Path) -> None:
    path = tmp_path / "data.jsonl"
    records = [{"id": i, "text": f"sample {i}"} for i in range(5)]
    lines = [json.dumps(r) for r in records]
    path.write_text("\n".join(lines[:2]) + "\n\n" + "\n".join(lines[2:]) + "\n", encoding="utf-8")
    stream = iter_jsonl(path)
    assert next(stream) == records[0]  # lazy: only one record consumed
    assert list(stream) == records[1:]
    assert list(iter_jsonl(path)) == records  # a fresh generator re-reads


# AI Example 084: NumPy .npy and .npz persistence
def test_084_numpy_npy_npz(tmp_path: Path) -> None:
    rng = np.random.default_rng(0)
    x = rng.normal(size=(4, 3)).astype(np.float32)
    npy = tmp_path / "x.npy"
    np.save(npy, x)
    loaded = np.load(npy)
    assert loaded.dtype == np.float32 and loaded.shape == (4, 3)  # dtype/shape preserved
    np.testing.assert_array_equal(loaded, x)

    y = np.arange(4)
    npz = tmp_path / "dataset.npz"
    np.savez_compressed(npz, features=x, labels=y)
    with np.load(npz) as data:  # lazy archive: arrays are read on access
        assert sorted(data.files) == ["features", "labels"]
        np.testing.assert_array_equal(data["features"], x)
        np.testing.assert_array_equal(data["labels"], y)

    obj_path = tmp_path / "obj.npy"
    np.save(obj_path, np.array([{"a": 1}], dtype=object))
    with pytest.raises(ValueError):
        np.load(obj_path)  # pickled objects are refused by default (security)


# AI Example 085: Iterating over a text file line by line
def count_nonempty_lines(path: Path) -> list[tuple[int, str]]:
    out: list[tuple[int, str]] = []
    with path.open("r", encoding="utf-8") as f:
        for number, line in enumerate(f, start=1):  # file objects are lazy iterators
            text = line.rstrip("\n")
            if text:
                out.append((number, text))
    return out


def test_085_text_file_line_iteration(tmp_path: Path) -> None:
    path = tmp_path / "corpus.txt"
    path.write_text("first\n\nsecond\nthird", encoding="utf-8")  # no trailing newline
    assert count_nonempty_lines(path) == [(1, "first"), (3, "second"), (4, "third")]
    with path.open(encoding="utf-8") as f:
        assert next(f) == "first\n"  # lines keep their newline
    assert path.read_text(encoding="utf-8").splitlines() == ["first", "", "second", "third"]


# AI Example 086: pathlib globbing for dataset shards
def find_shards(root: Path, pattern: str = "shard_*.csv") -> list[Path]:
    # glob order is filesystem dependent, so always sort for determinism.
    return sorted(root.glob(pattern))


def test_086_pathlib_globbing(tmp_path: Path) -> None:
    for name in ["shard_2.csv", "shard_0.csv", "shard_1.csv", "notes.txt"]:
        (tmp_path / name).write_text("x\n", encoding="utf-8")
    nested = tmp_path / "val"
    nested.mkdir()
    (nested / "shard_9.csv").write_text("x\n", encoding="utf-8")

    shards = find_shards(tmp_path)
    assert [p.name for p in shards] == ["shard_0.csv", "shard_1.csv", "shard_2.csv"]
    assert [p.name for p in sorted(tmp_path.rglob("shard_*.csv"))][-1] == "shard_9.csv"
    assert shards[0].stem == "shard_0" and shards[0].suffix == ".csv"
    assert all(p.parent == tmp_path for p in shards)  # glob is not recursive


# AI Example 087: Reading in batches with a generator
def read_batches(path: Path, batch_size: int) -> Iterator[list[str]]:
    batch: list[str] = []
    with path.open("r", encoding="utf-8") as f:
        for line in f:
            batch.append(line.rstrip("\n"))
            if len(batch) == batch_size:
                yield batch
                batch = []
    if batch:  # last partial batch
        yield batch


def test_087_chunked_batch_reading(tmp_path: Path) -> None:
    path = tmp_path / "lines.txt"
    path.write_text("\n".join(str(i) for i in range(7)) + "\n", encoding="utf-8")
    batches = list(read_batches(path, 3))
    assert [len(b) for b in batches] == [3, 3, 1]
    assert [x for b in batches for x in b] == [str(i) for i in range(7)]  # nothing lost
    assert list(read_batches(path, 100)) == [[str(i) for i in range(7)]]
    empty = tmp_path / "empty.txt"
    empty.write_text("", encoding="utf-8")
    assert list(read_batches(empty, 3)) == []


# AI Example 088: UTF-8 round trip with Unicode
def test_088_utf8_round_trip(tmp_path: Path) -> None:
    text = "naïve café 日本語 😀"
    path = tmp_path / "unicode.txt"
    path.write_text(text, encoding="utf-8")  # never rely on the platform default
    assert path.read_text(encoding="utf-8") == text
    raw = path.read_bytes()
    assert len(raw) > len(text)  # bytes != characters
    assert len(text.encode("utf-8")) == len(raw)
    # Decoding with the wrong codec corrupts text (mojibake) instead of failing...
    mojibake = raw.decode("latin-1")
    assert mojibake != text and "Ã" in mojibake
    # ...or raises when the bytes are not valid in that codec.
    with pytest.raises(UnicodeDecodeError):
        raw.decode("ascii")
    assert raw.decode("ascii", errors="replace").count("�") > 0


# AI Example 089: Atomic write via temp file and replace
def atomic_write_json(path: Path, obj: Any) -> None:
    # Write a sibling temp file, then os.replace (atomic on one filesystem), so
    # readers never see a half-written checkpoint.
    fd, tmp_name = tempfile.mkstemp(dir=path.parent, suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(obj, f)
        os.replace(tmp_name, path)
    except BaseException:
        Path(tmp_name).unlink(missing_ok=True)
        raise


def test_089_atomic_write(tmp_path: Path) -> None:
    target = tmp_path / "checkpoint.json"
    atomic_write_json(target, {"epoch": 1})
    atomic_write_json(target, {"epoch": 2})  # replaces atomically
    assert json.loads(target.read_text(encoding="utf-8")) == {"epoch": 2}
    # A failure while serializing leaves the old file intact and no temp litter.
    with pytest.raises(TypeError):
        atomic_write_json(target, {"epoch": object()})
    assert json.loads(target.read_text(encoding="utf-8")) == {"epoch": 2}
    assert [p.name for p in tmp_path.iterdir()] == ["checkpoint.json"]


# AI Example 090: Dataset manifest with SHA-256 checksums
def sha256_file(path: Path, chunk_size: int = 8192) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as f:
        while chunk := f.read(chunk_size):  # constant memory for big files
            digest.update(chunk)
    return digest.hexdigest()


def build_manifest(root: Path, files: list[str]) -> dict[str, dict[str, Any]]:
    return {
        name: {"sha256": sha256_file(root / name), "bytes": (root / name).stat().st_size}
        for name in sorted(files)
    }


def verify_manifest(root: Path, manifest: dict[str, dict[str, Any]]) -> list[str]:
    return [n for n, meta in manifest.items() if sha256_file(root / n) != meta["sha256"]]


def test_090_dataset_manifest_checksums(tmp_path: Path) -> None:
    (tmp_path / "a.txt").write_text("alpha", encoding="utf-8")
    (tmp_path / "b.txt").write_text("beta", encoding="utf-8")
    manifest = build_manifest(tmp_path, ["b.txt", "a.txt"])
    assert manifest["a.txt"]["sha256"] == hashlib.sha256(b"alpha").hexdigest()
    assert manifest["a.txt"]["bytes"] == 5
    assert list(manifest) == ["a.txt", "b.txt"]

    saved = tmp_path / "manifest.json"
    saved.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    reloaded = json.loads(saved.read_text(encoding="utf-8"))
    assert verify_manifest(tmp_path, reloaded) == []
    (tmp_path / "b.txt").write_text("BETA", encoding="utf-8")  # silent corruption
    assert verify_manifest(tmp_path, reloaded) == ["b.txt"]
