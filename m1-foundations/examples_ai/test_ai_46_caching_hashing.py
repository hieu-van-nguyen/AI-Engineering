"""Caching and hashing for LLM / ML pipelines: cache keys, TTL, LRU, disk caches, manifests.

AI Examples 451-460.

Run with: pytest m1-foundations/examples_ai/test_ai_46_caching_hashing.py -q
"""

import functools
import hashlib
import json
from collections import OrderedDict
from collections.abc import Callable
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import numpy as np
import pytest
from numpy.typing import NDArray


# AI Example 451: sha256 of a prompt as a cache key
def prompt_key(prompt: str) -> str:
    """Hash the UTF-8 bytes of a prompt; identical prompts share one cache entry."""
    return hashlib.sha256(prompt.encode("utf-8")).hexdigest()


def test_451_sha256_prompt_cache_key() -> None:
    key = prompt_key("Summarise this document")
    assert len(key) == 64  # sha256 -> 32 bytes -> 64 hex chars
    assert key == prompt_key("Summarise this document")  # deterministic
    assert key != prompt_key("Summarise this document.")  # one char changes everything
    # Known test vector for the empty string
    assert prompt_key("") == "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"


# AI Example 452: Canonical JSON (sort_keys) for stable request hashing
def request_key(request: dict[str, Any]) -> str:
    """Hash an LLM request dict; sort_keys + compact separators make it order-independent."""
    canonical = json.dumps(request, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def test_452_canonical_json_stable_hash() -> None:
    a = {"model": "m1", "temperature": 0.0, "params": {"top_p": 1.0, "max_tokens": 64}}
    b = {"params": {"max_tokens": 64, "top_p": 1.0}, "temperature": 0.0, "model": "m1"}
    assert list(a) != list(b)  # different insertion order...
    assert request_key(a) == request_key(b)  # ...same cache key
    # Without sort_keys the plain dump differs, which would cause spurious cache misses
    assert json.dumps(a) != json.dumps(b)
    assert request_key(a) != request_key({**a, "temperature": 0.7})


# AI Example 453: In-memory dict cache with hit/miss counters
@dataclass
class DictCache:
    store: dict[str, str] = field(default_factory=dict)
    hits: int = 0
    misses: int = 0

    def get_or_compute(self, key: str, compute: Callable[[], str]) -> str:
        if key in self.store:
            self.hits += 1
            return self.store[key]
        self.misses += 1
        value = compute()
        self.store[key] = value
        return value


def test_453_dict_cache_hit_miss_counters() -> None:
    calls: list[str] = []

    def fake_llm(prompt: str) -> str:
        calls.append(prompt)
        return prompt.upper()

    cache = DictCache()
    for p in ["a", "b", "a", "a", "b"]:
        assert cache.get_or_compute(prompt_key(p), lambda p=p: fake_llm(p)) == p.upper()
    assert (cache.hits, cache.misses) == (3, 2)
    assert calls == ["a", "b"]  # the "LLM" ran once per unique prompt (saves money)


# AI Example 454: functools.lru_cache on a pure function with cache_info
def test_454_lru_cache_info() -> None:
    calls = 0

    @functools.lru_cache(maxsize=2)
    def tokenize_len(text: str) -> int:
        nonlocal calls
        calls += 1
        return len(text.split())

    assert tokenize_len("a b c") == 3
    assert tokenize_len("a b c") == 3
    assert tokenize_len("x y") == 2
    info = tokenize_len.cache_info()
    assert (info.hits, info.misses, info.currsize, info.maxsize) == (1, 2, 2, 2)
    assert calls == 2
    tokenize_len.cache_clear()  # also what you call when the function's logic changes
    assert tokenize_len.cache_info().currsize == 0


# AI Example 455: TTL cache with an injected clock
class TTLCache:
    """Entries expire ttl seconds after being set; the clock is injected for testing."""

    def __init__(self, ttl: float, clock: Callable[[], float]) -> None:
        self._ttl = ttl
        self._clock = clock
        self._data: dict[str, tuple[float, str]] = {}

    def set(self, key: str, value: str) -> None:
        self._data[key] = (self._clock() + self._ttl, value)

    def get(self, key: str) -> str | None:
        item = self._data.get(key)
        if item is None:
            return None
        expires_at, value = item
        if self._clock() >= expires_at:
            del self._data[key]  # lazy eviction on read
            return None
        return value


def test_455_ttl_cache_injected_clock() -> None:
    now = [100.0]
    cache = TTLCache(ttl=60.0, clock=lambda: now[0])
    cache.set("k", "answer")
    assert cache.get("k") == "answer"
    now[0] = 159.9
    assert cache.get("k") == "answer"
    now[0] = 160.0  # exactly at expiry -> stale
    assert cache.get("k") is None
    assert cache.get("k") is None  # still gone, no error
    # No real time passed: the test is instant and deterministic


# AI Example 456: Disk cache with JSON files in tmp_path
class DiskCache:
    def __init__(self, root: Path) -> None:
        self.root = root
        self.root.mkdir(parents=True, exist_ok=True)

    def _path(self, key: str) -> Path:
        return self.root / f"{key}.json"

    def put(self, key: str, value: dict[str, Any]) -> None:
        self._path(key).write_text(json.dumps(value, sort_keys=True), encoding="utf-8")

    def get(self, key: str) -> dict[str, Any] | None:
        path = self._path(key)
        if not path.exists():
            return None
        return json.loads(path.read_text(encoding="utf-8"))


def test_456_disk_cache_json_files(tmp_path: Path) -> None:
    cache = DiskCache(tmp_path / "llm_cache")
    key = prompt_key("hello")
    assert cache.get(key) is None
    cache.put(key, {"text": "hi there", "tokens": 3})
    assert cache.get(key) == {"text": "hi there", "tokens": 3}
    # A brand-new instance sees the data: this is what survives process restarts
    assert DiskCache(tmp_path / "llm_cache").get(key) == {"text": "hi there", "tokens": 3}
    assert [p.name for p in (tmp_path / "llm_cache").iterdir()] == [f"{key}.json"]


# AI Example 457: Cache invalidation by prompt version
def versioned_key(template_version: str, prompt: str) -> str:
    """Include the prompt-template version in the key so edits invalidate old answers."""
    return prompt_key(f"{template_version}\x00{prompt}")


def test_457_invalidate_by_prompt_version() -> None:
    cache = DictCache()
    compute_v1 = lambda: "answer from v1 template"  # noqa: E731
    compute_v2 = lambda: "answer from v2 template"  # noqa: E731
    assert cache.get_or_compute(versioned_key("v1", "q"), compute_v1) == "answer from v1 template"
    assert cache.get_or_compute(versioned_key("v1", "q"), compute_v2) == "answer from v1 template"
    # Bumping the version misses the cache and recomputes -- no manual flush required
    assert cache.get_or_compute(versioned_key("v2", "q"), compute_v2) == "answer from v2 template"
    assert (cache.hits, cache.misses) == (1, 2)
    assert len(cache.store) == 2  # old entries linger until evicted, but are unreachable


# AI Example 458: LRU eviction with OrderedDict
class LRUCache:
    def __init__(self, capacity: int) -> None:
        if capacity < 1:
            raise ValueError("capacity must be >= 1")
        self.capacity = capacity
        self._data: OrderedDict[str, str] = OrderedDict()

    def get(self, key: str) -> str | None:
        if key not in self._data:
            return None
        self._data.move_to_end(key)  # mark as most recently used
        return self._data[key]

    def put(self, key: str, value: str) -> None:
        self._data[key] = value
        self._data.move_to_end(key)
        if len(self._data) > self.capacity:
            self._data.popitem(last=False)  # drop least recently used

    def keys(self) -> list[str]:
        return list(self._data)


def test_458_lru_eviction_ordereddict() -> None:
    cache = LRUCache(capacity=2)
    cache.put("a", "1")
    cache.put("b", "2")
    assert cache.get("a") == "1"  # touching "a" makes "b" the oldest
    cache.put("c", "3")  # evicts "b"
    assert cache.get("b") is None
    assert cache.keys() == ["a", "c"]
    with pytest.raises(ValueError):
        LRUCache(0)


# AI Example 459: Memoising embeddings by text
class EmbeddingCache:
    """Wrap an embedding function so each distinct text is embedded only once."""

    def __init__(self, embed: Callable[[str], NDArray[np.float64]]) -> None:
        self._embed = embed
        self._memo: dict[str, NDArray[np.float64]] = {}
        self.calls = 0

    def __call__(self, text: str) -> NDArray[np.float64]:
        if text not in self._memo:
            self.calls += 1
            self._memo[text] = self._embed(text)
        return self._memo[text]


def fake_embed(text: str) -> NDArray[np.float64]:
    """Deterministic fake embedding: seed an RNG from the text hash, return a unit vector."""
    seed = int.from_bytes(hashlib.sha256(text.encode("utf-8")).digest()[:4], "big")
    vec = np.random.default_rng(seed).normal(size=8)
    return vec / np.linalg.norm(vec)


def test_459_memoise_embeddings_by_text() -> None:
    embed = EmbeddingCache(fake_embed)
    first = embed("cat")
    again = embed("cat")
    embed("dog")
    assert embed.calls == 2
    assert first is again  # the very same array object comes back from the memo
    np.testing.assert_allclose(np.linalg.norm(first), 1.0)
    assert not np.allclose(first, embed("dog"))
    np.testing.assert_allclose(fake_embed("cat"), first)  # fake is deterministic


# AI Example 460: Content-addressed dataset manifest
def build_manifest(files: dict[str, bytes]) -> dict[str, str]:
    """Map file name -> sha256 of its content, plus a dataset-level digest."""
    manifest = {name: hashlib.sha256(data).hexdigest() for name, data in sorted(files.items())}
    manifest["__dataset__"] = request_key(manifest)  # hash of all per-file hashes
    return manifest


def test_460_content_addressed_dataset_manifest(tmp_path: Path) -> None:
    (tmp_path / "train.txt").write_bytes(b"cats\ndogs\n")
    (tmp_path / "val.txt").write_bytes(b"birds\n")
    files = {p.name: p.read_bytes() for p in tmp_path.iterdir()}
    m1 = build_manifest(files)
    assert m1 == build_manifest(dict(reversed(list(files.items()))))  # order-independent
    # Changing one byte changes that file's hash and the dataset digest, not the other file's
    m2 = build_manifest({**files, "val.txt": b"birdz\n"})
    assert m2["train.txt"] == m1["train.txt"]
    assert m2["val.txt"] != m1["val.txt"]
    assert m2["__dataset__"] != m1["__dataset__"]
