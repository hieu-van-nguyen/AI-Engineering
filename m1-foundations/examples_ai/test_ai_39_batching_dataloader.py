"""Batching and data loading: batch iterators, shuffling, Dataset protocol, collate, cycling, accumulation, streaming.

AI Examples 381-390.

Run with: pytest m1-foundations/examples_ai/test_ai_39_batching_dataloader.py -q
"""

import itertools
import json
from collections.abc import Iterable, Iterator
from pathlib import Path

import numpy as np
import pytest
from numpy.typing import NDArray

IntArray = NDArray[np.int64]


# AI Example 381: Batch iterator generator with a partial last batch and drop_last
def iter_batches[T](items: list[T], batch_size: int, drop_last: bool = False) -> Iterator[list[T]]:
    """Yield consecutive slices of `items`; the final one may be shorter unless drop_last."""
    for start in range(0, len(items), batch_size):
        batch = items[start : start + batch_size]
        if drop_last and len(batch) < batch_size:
            return
        yield batch


def test_381_batch_iterator_partial_and_drop_last() -> None:
    data = list(range(10))
    batches = list(iter_batches(data, 4))
    assert [len(b) for b in batches] == [4, 4, 2]  # last partial batch is kept
    assert [x for b in batches for x in b] == data  # nothing lost or duplicated
    dropped = list(iter_batches(data, 4, drop_last=True))
    assert [len(b) for b in dropped] == [4, 4]  # fixed shapes, e.g. for BatchNorm / compiled graphs
    assert list(iter_batches([], 4)) == []


# AI Example 382: Shuffle every epoch with a seeded RNG
def epoch_orders(n: int, epochs: int, seed: int) -> list[IntArray]:
    """One permutation per epoch drawn from a single seeded generator."""
    rng = np.random.default_rng(seed)
    return [rng.permutation(n) for _ in range(epochs)]


def test_382_shuffling_each_epoch_with_seeded_rng() -> None:
    orders = epoch_orders(20, epochs=3, seed=42)
    for order in orders:
        np.testing.assert_array_equal(np.sort(order), np.arange(20))  # each epoch sees every sample
    # The order changes between epochs (otherwise shuffling would be pointless)
    assert not np.array_equal(orders[0], orders[1])
    assert not np.array_equal(orders[1], orders[2])
    # But the whole run is reproducible from the seed
    again = epoch_orders(20, epochs=3, seed=42)
    for a, b in zip(orders, again, strict=True):
        np.testing.assert_array_equal(a, b)


# AI Example 383: A Dataset-like class with __len__ and __getitem__
class ArrayDataset:
    """Map-style dataset (the same protocol as torch.utils.data.Dataset)."""

    def __init__(self, features: NDArray[np.float64], labels: IntArray) -> None:
        if len(features) != len(labels):
            raise ValueError("features and labels must have the same length")
        self.features = features
        self.labels = labels

    def __len__(self) -> int:
        return len(self.features)

    def __getitem__(self, idx: int) -> tuple[NDArray[np.float64], int]:
        return self.features[idx], int(self.labels[idx])


def test_383_dataset_like_class_len_getitem() -> None:
    ds = ArrayDataset(np.arange(12.0).reshape(6, 2), np.array([0, 1, 0, 1, 1, 0]))
    assert len(ds) == 6
    x, y = ds[3]
    np.testing.assert_array_equal(x, [6.0, 7.0])
    assert y == 1
    # __len__ + __getitem__ is enough for iteration via the legacy sequence protocol
    assert [label for _, label in ds] == [0, 1, 0, 1, 1, 0]
    assert ds[-1][1] == 0  # negative indices work because the numpy backing store supports them
    with pytest.raises(ValueError, match="same length"):
        ArrayDataset(np.zeros((3, 2)), np.zeros(2, dtype=np.int64))


# AI Example 384: Collate variable-length sequences by padding
def pad_collate(seqs: list[list[int]], pad_id: int = 0) -> tuple[IntArray, IntArray]:
    """Pad to the longest sequence in the batch; return (padded ids, attention mask)."""
    longest = max(len(s) for s in seqs)
    ids = np.full((len(seqs), longest), pad_id, dtype=np.int64)
    mask = np.zeros((len(seqs), longest), dtype=np.int64)
    for row, seq in enumerate(seqs):
        ids[row, : len(seq)] = seq
        mask[row, : len(seq)] = 1
    return ids, mask


def test_384_collate_pads_variable_length_sequences() -> None:
    ids, mask = pad_collate([[5, 6, 7], [8], [9, 10]])
    assert ids.shape == (3, 3)
    np.testing.assert_array_equal(ids, [[5, 6, 7], [8, 0, 0], [9, 10, 0]])
    np.testing.assert_array_equal(mask, [[1, 1, 1], [1, 0, 0], [1, 1, 0]])
    np.testing.assert_array_equal(mask.sum(axis=1), [3, 1, 2])  # recovers the true lengths
    ids2, _ = pad_collate([[1], [2, 3]], pad_id=-1)
    np.testing.assert_array_equal(ids2, [[1, -1], [2, 3]])


# AI Example 385: Infinite cycling iterator with itertools
def test_385_infinite_cycle_iterator() -> None:
    batches = [["a", "b"], ["c", "d"], ["e"]]
    stream = itertools.cycle(batches)  # restarts forever: handy for step-based (not epoch-based) training
    first_seven = list(itertools.islice(stream, 7))  # islice caps the otherwise infinite stream
    assert first_seven == batches + batches + [batches[0]]
    # next() keeps working past the end of the underlying list
    stream2 = itertools.cycle(range(3))
    assert [next(stream2) for _ in range(8)] == [0, 1, 2, 0, 1, 2, 0, 1]


# AI Example 386: Epoch loop counting steps
def count_steps(n_samples: int, batch_size: int, epochs: int, drop_last: bool) -> int:
    total = 0
    for _ in range(epochs):
        total += sum(1 for _ in iter_batches(list(range(n_samples)), batch_size, drop_last))
    return total


def test_386_epoch_loop_counts_steps() -> None:
    # 10 samples, batch 4 -> ceil(10/4) = 3 steps per epoch
    assert count_steps(10, 4, epochs=5, drop_last=False) == 15
    # drop_last -> floor(10/4) = 2 steps per epoch
    assert count_steps(10, 4, epochs=5, drop_last=True) == 10
    assert count_steps(10, 4, epochs=1, drop_last=False) == -(-10 // 4)  # ceil via negative floor
    assert count_steps(10, 4, epochs=1, drop_last=True) == 10 // 4


# AI Example 387: Gradient accumulation step counting
def accumulation_schedule(n_micro_batches: int, accum_steps: int) -> list[int]:
    """Micro-batch indices after which an optimizer step happens (flush a partial group at the end)."""
    steps = [i for i in range(n_micro_batches) if (i + 1) % accum_steps == 0]
    if n_micro_batches % accum_steps != 0:
        steps.append(n_micro_batches - 1)
    return steps


def test_387_gradient_accumulation_step_counting() -> None:
    # 8 micro-batches of 4, accumulate 2 -> 4 optimizer steps with effective batch size 8
    assert accumulation_schedule(8, 2) == [1, 3, 5, 7]
    # Leftover micro-batches still trigger one final step
    assert accumulation_schedule(7, 3) == [2, 5, 6]
    assert len(accumulation_schedule(8, 1)) == 8  # no accumulation: one step per micro-batch
    micro, accum = 4, 2
    assert micro * accum == 8  # effective batch size = micro-batch size * accumulation steps


# AI Example 388: Prefetch via a simple generator pipeline
def read_source(n: int, log: list[str]) -> Iterator[int]:
    for i in range(n):
        log.append(f"read{i}")
        yield i


def preprocess(src: Iterable[int], log: list[str]) -> Iterator[int]:
    for x in src:
        log.append(f"proc{x}")
        yield x * 10


def test_388_prefetch_generator_pipeline() -> None:
    log: list[str] = []
    pipeline = preprocess(read_source(3, log), log)
    assert log == []  # generators are lazy: nothing runs until we pull
    assert next(pipeline) == 0
    assert log == ["read0", "proc0"]  # exactly one item flowed through the stages
    assert list(pipeline) == [10, 20]
    # Items are interleaved stage by stage, never fully buffered in memory
    assert log == ["read0", "proc0", "read1", "proc1", "read2", "proc2"]


# AI Example 389: Stream a JSONL file in batches
def stream_jsonl_batches(path: Path, batch_size: int) -> Iterator[list[dict[str, int]]]:
    """Read a JSON-lines file lazily so huge datasets never have to fit in memory."""
    batch: list[dict[str, int]] = []
    with path.open(encoding="utf-8") as fh:
        for line in fh:
            if not line.strip():
                continue  # tolerate blank lines
            batch.append(json.loads(line))
            if len(batch) == batch_size:
                yield batch
                batch = []
    if batch:
        yield batch


def test_389_stream_jsonl_in_batches(tmp_path: Path) -> None:
    path = tmp_path / "data.jsonl"
    rows = [{"id": i, "label": i % 2} for i in range(7)]
    lines = [json.dumps(r) for r in rows]
    lines.insert(3, "")  # a blank line in the middle
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    batches = list(stream_jsonl_batches(path, batch_size=3))
    assert [len(b) for b in batches] == [3, 3, 1]
    assert [r for b in batches for r in b] == rows


# AI Example 390: Batches are deterministic given a seed
def seeded_batches(n: int, batch_size: int, seed: int) -> list[list[int]]:
    order = np.random.default_rng(seed).permutation(n).tolist()
    return list(iter_batches(order, batch_size))


def test_390_batch_determinism_given_seed() -> None:
    a = seeded_batches(23, 5, seed=7)
    b = seeded_batches(23, 5, seed=7)
    c = seeded_batches(23, 5, seed=8)
    assert a == b  # same seed -> identical batches (reproducible experiments)
    assert a != c  # different seed -> different order
    assert sorted(x for batch in a for x in batch) == list(range(23))
    assert [len(batch) for batch in a] == [5, 5, 5, 5, 3]
