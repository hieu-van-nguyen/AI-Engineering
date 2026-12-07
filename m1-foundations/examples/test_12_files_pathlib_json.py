"""Topic: files, pathlib, JSON, CSV and JSON Lines using pytest's tmp_path.

Examples 111-120. All file I/O uses encoding="utf-8" and a temporary directory.
"""

import csv
import json
from pathlib import Path

import pytest


def save_text(path: Path, text: str) -> int:
    return path.write_text(text, encoding="utf-8")  # returns characters written


def load_text(path: Path) -> str:
    return path.read_text(encoding="utf-8")


# Example 111: Path.write_text / read_text round-trip with explicit utf-8
def test_111_write_and_read_text(tmp_path: Path) -> None:
    target = tmp_path / "greeting.txt"
    written = save_text(target, "héllo wörld\n")
    assert written == len("héllo wörld\n")  # characters, not bytes
    assert load_text(target) == "héllo wörld\n"
    # On disk the accented letters take more than one byte each.
    assert len(target.read_bytes()) > written


def ensure_dir(path: Path) -> Path:
    path.mkdir(parents=True, exist_ok=True)
    return path


# Example 112: mkdir(parents=True, exist_ok=True) is idempotent and creates parents
def test_112_mkdir_parents(tmp_path: Path) -> None:
    deep = tmp_path / "a" / "b" / "c"
    with pytest.raises(FileNotFoundError):
        deep.mkdir()  # parents missing
    assert ensure_dir(deep).is_dir()
    assert ensure_dir(deep).is_dir()  # second call does not raise
    with pytest.raises(FileExistsError):
        deep.mkdir()  # exist_ok defaults to False


def find_files(root: Path, pattern: str, recursive: bool = False) -> list[str]:
    paths = root.rglob(pattern) if recursive else root.glob(pattern)
    return sorted(p.relative_to(root).as_posix() for p in paths)


# Example 113: glob matches one level; rglob searches recursively
def test_113_glob_and_rglob(tmp_path: Path) -> None:
    (tmp_path / "sub").mkdir()
    for name in ("a.py", "b.py", "c.txt", "sub/d.py"):
        (tmp_path / name).write_text("", encoding="utf-8")

    assert find_files(tmp_path, "*.py") == ["a.py", "b.py"]
    assert find_files(tmp_path, "*.py", recursive=True) == ["a.py", "b.py", "sub/d.py"]
    assert find_files(tmp_path, "*.txt") == ["c.txt"]


def save_json(path: Path, data: dict[str, object]) -> None:
    with path.open("w", encoding="utf-8") as fh:
        json.dump(data, fh, indent=2, sort_keys=True)


def load_json(path: Path) -> dict[str, object]:
    with path.open("r", encoding="utf-8") as fh:
        return json.load(fh)


# Example 114: json.dump / json.load round-trip (tuples come back as lists)
def test_114_json_round_trip(tmp_path: Path) -> None:
    target = tmp_path / "data.json"
    save_json(target, {"name": "Ada", "tags": ("x", "y"), "age": 36, "ok": None})
    loaded = load_json(target)
    assert loaded == {"name": "Ada", "tags": ["x", "y"], "age": 36, "ok": None}
    # JSON has no tuple type, so the tuple became a list.
    assert '"ok": null' in target.read_text(encoding="utf-8")


def write_rows(path: Path, rows: list[dict[str, str]]) -> None:
    # newline="" lets the csv module control line endings itself.
    with path.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=["name", "city"])
        writer.writeheader()
        writer.writerows(rows)


def read_rows(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


# Example 115: csv.DictWriter / DictReader handle quoting of commas for you
def test_115_csv_round_trip(tmp_path: Path) -> None:
    target = tmp_path / "people.csv"
    rows = [
        {"name": "Ada", "city": "London"},
        {"name": "Linus", "city": "Portland, OR"},  # comma forces quoting
    ]
    write_rows(target, rows)
    assert '"Portland, OR"' in target.read_text(encoding="utf-8")
    assert read_rows(target) == rows  # all values are strings


def describe_path(path: Path) -> tuple[str, str, str, str]:
    return path.name, path.stem, path.suffix, "".join(path.suffixes)


# Example 116: name/stem/suffix/suffixes/with_suffix are pure string ops (no disk access)
def test_116_suffix_and_stem() -> None:
    p = Path("reports/2024/summary.tar.gz")
    assert describe_path(p) == ("summary.tar.gz", "summary.tar", ".gz", ".tar.gz")
    assert p.parent == Path("reports/2024")
    assert p.with_suffix(".zip") == Path("reports/2024/summary.tar.zip")
    assert p.with_name("other.txt") == Path("reports/2024/other.txt")
    assert Path("archive").suffix == ""  # no suffix -> empty string


def list_dir(path: Path) -> tuple[list[str], list[str]]:
    files = sorted(p.name for p in path.iterdir() if p.is_file())
    dirs = sorted(p.name for p in path.iterdir() if p.is_dir())
    return files, dirs


# Example 117: iterdir lists direct children in arbitrary order, so sort for stable tests
def test_117_iterdir(tmp_path: Path) -> None:
    (tmp_path / "one.txt").write_text("1", encoding="utf-8")
    (tmp_path / "two.txt").write_text("2", encoding="utf-8")
    (tmp_path / "folder").mkdir()
    (tmp_path / "folder" / "nested.txt").write_text("n", encoding="utf-8")

    files, dirs = list_dir(tmp_path)
    assert files == ["one.txt", "two.txt"]
    assert dirs == ["folder"]  # iterdir is not recursive


def archive_file(path: Path) -> Path:
    return path.rename(path.with_suffix(".bak"))  # returns the new Path


# Example 118: rename moves a file; unlink deletes it (missing_ok avoids errors)
def test_118_rename_and_unlink(tmp_path: Path) -> None:
    original = tmp_path / "notes.txt"
    original.write_text("keep me", encoding="utf-8")

    renamed = archive_file(original)
    assert not original.exists()
    assert renamed.read_text(encoding="utf-8") == "keep me"

    renamed.unlink()
    assert not renamed.exists()
    with pytest.raises(FileNotFoundError):
        renamed.unlink()
    renamed.unlink(missing_ok=True)  # no error


def write_jsonl(path: Path, records: list[dict[str, int | str]]) -> None:
    with path.open("w", encoding="utf-8") as fh:
        for record in records:
            fh.write(json.dumps(record) + "\n")  # exactly one JSON value per line


def read_jsonl(path: Path) -> list[dict[str, int | str]]:
    with path.open("r", encoding="utf-8") as fh:
        return [json.loads(line) for line in fh if line.strip()]


# Example 119: JSON Lines stores one JSON object per line, so files can be streamed
def test_119_json_lines(tmp_path: Path) -> None:
    target = tmp_path / "events.jsonl"
    records: list[dict[str, int | str]] = [
        {"id": 1, "msg": "start"},
        {"id": 2, "msg": "naïve"},
    ]
    write_jsonl(target, records)
    assert len(target.read_text(encoding="utf-8").splitlines()) == 2
    assert read_jsonl(target) == records

    # Appending a record is just opening in "a" mode.
    with target.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps({"id": 3, "msg": "end"}) + "\n")
    assert [r["id"] for r in read_jsonl(target)] == [1, 2, 3]


def try_load_json(path: Path) -> dict[str, object] | None:
    try:
        return load_json(path)
    except json.JSONDecodeError:
        return None


# Example 120: missing files and invalid JSON raise distinct, catchable errors
def test_120_error_cases(tmp_path: Path) -> None:
    with pytest.raises(FileNotFoundError):
        load_text(tmp_path / "nope.txt")

    bad = tmp_path / "bad.json"
    bad.write_text("{not valid json", encoding="utf-8")
    with pytest.raises(json.JSONDecodeError):
        load_json(bad)  # JSONDecodeError is a subclass of ValueError
    assert try_load_json(bad) is None

    good = tmp_path / "good.json"
    good.write_text('{"a": 1}', encoding="utf-8")
    assert try_load_json(good) == {"a": 1}
