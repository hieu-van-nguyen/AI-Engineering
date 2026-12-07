# Python Core for FAANG Technical Interviews

Goal: the Python syntax, built-in types, standard-library tools, and algorithm templates you need to write correct, idiomatic code fast on a whiteboard or in a shared editor.

## How to use this guide

- Skim sections 1–4 as a syntax refresher, then drill sections 5–9 until the templates are automatic.
- Type every snippet from memory at least once.
- Always state time and space complexity out loud after writing a solution.

---

## 1. Interview ground rules

- Use Python 3. Write clean function signatures with type hints when it does not slow you down.
- Clarify inputs first: size limits, duplicates, negatives, empty input, sorted or not, mutable or not.
- Talk through brute force, then optimise, then code, then test with 2–3 cases (empty, single element, typical, edge).
- Prefer standard library over hand-rolling: `collections`, `heapq`, `bisect`, `itertools`, `functools`, `math`.

---

## 2. Built-in types and syntax

### Numbers

```python
7 // 2        # 3     floor division
-7 // 2       # -4    floors toward negative infinity
7 % 3         # 1
-7 % 3        # 2     result takes the sign of the divisor
divmod(7, 3)  # (2, 1)
2 ** 10       # 1024
7 / 2         # 3.5   always float

int("42"), str(42), float("3.14"), bool(0)
int(-3.7)     # -3    truncates toward zero
round(2.5)    # 2     banker's rounding
abs(-3), pow(2, 10, 1000)   # modular exponentiation: 24
```

Integers have unbounded precision, so there is no overflow. Simulate 32-bit limits with constants:

```python
INT_MAX = 2**31 - 1
INT_MIN = -(2**31)
inf = float("inf")          # or math.inf
```

Compare floats with `math.isclose(a, b)`.

### Strings (immutable)

```python
s = "hello world"
s[0], s[-1], s[2:5], s[::-1]     # 'h' 'd' 'llo' 'dlrow olleh'
s.split(), s.split(",", 1)
" ".join(["a", "b"])
s.upper(), s.lower(), s.title(), s.strip()
s.find("o")       # 4, or -1 if missing
s.index("o")      # 4, raises ValueError if missing
s.count("l")      # 3
s.replace("l", "L", 1)
s.startswith("he"), s.endswith("ld")
s.isalpha(), s.isdigit(), s.isalnum(), s.isspace()

ord("a"), chr(97)                # 97, 'a'
ord(c) - ord("a")                # alphabet index 0..25
f"{x:05d} {y:.2f} {z:>8}"
```

Build strings with a list and `join`, not repeated `+=` in a loop:

```python
parts: list[str] = []
for ch in "abc":
    parts.append(ch.upper())
result = "".join(parts)
```

### Lists

```python
a = [3, 1, 2]
a.append(4)           # O(1) amortised
a.pop()               # O(1) from end
a.pop(0)              # O(n): use deque instead
a.insert(0, 9)        # O(n)
a.extend([5, 6])
a.remove(1)           # O(n), first occurrence
a.index(2)            # O(n)
a.sort()              # in place, stable, O(n log n)
sorted(a, reverse=True)   # new list
a.reverse()
a[::2], a[::-1], a[1:-1]
a[:] == a.copy()      # shallow copy

grid = [[0] * 3 for _ in range(2)]   # correct 2D init
bad = [[0] * 3] * 2                  # WRONG: rows share one list
```

### Tuples, sets, dicts

```python
t = (1, 2)
x, y = t
x, y = y, x                         # swap

s = {1, 2, 3}
s.add(4); s.discard(9)              # discard never raises
s & {2, 3}, s | {7}, s - {1}, s ^ {1, 9}
2 in s                              # O(1) average

d = {"a": 1}
d.get("z", 0)
d.setdefault("k", []).append(1)
d.pop("a", None)
for k, v in d.items(): ...
sorted(d.items(), key=lambda kv: (-kv[1], kv[0]))
{v: k for k, v in d.items()}        # invert
```

Dict keys must be hashable: ints, strings, tuples of hashables, frozensets. Lists and dicts are not.

### Truthiness and identity

```python
if not items: ...          # empty list/str/dict/set/0/None are falsy
x is None                  # identity
a == b                     # equality
a if cond else b           # ternary
x = y or "default"
```

### Control flow

```python
for i in range(n): ...
for i in range(n - 1, -1, -1): ...      # reverse
for i, v in enumerate(a, start=1): ...
for x, y in zip(a, b): ...
for ch in reversed(s): ...

while lo < hi: ...
for ... else: ...          # else runs if the loop was not broken

match cmd:                 # 3.10+
    case "go": ...
    case _: ...
```

Walrus operator:

```python
if (n := len(a)) > 10:
    print(n)
```

### Comprehensions and unpacking

```python
[x * x for x in a if x % 2 == 0]
{x: i for i, x in enumerate(a)}
{x % 3 for x in a}
(x for x in a)                       # generator

first, *middle, last = [1, 2, 3, 4]
print(*a, sep=", ")
merged = {**d1, **d2}
a, b = b, a + b                      # tuple assignment
```

### Functions and lambdas

```python
def f(a: int, b: int = 0, *args: int, key: str = "", **kw: int) -> int: ...

sorted(words, key=lambda w: (len(w), w))
max(words, key=len)
min(a, default=None)
sum(x for x in a)
any(...), all(...)
list(map(int, "1 2 3".split()))
list(filter(None, [0, 1, "", "a"]))
```

---

## 3. Time complexity cheat sheet

| Operation | list | dict / set | deque | heap (`heapq`) | sorted list (`bisect`) |
| --- | --- | --- | --- | --- | --- |
| Access by index | O(1) | n/a | O(n) middle | n/a | O(1) |
| Append / push | O(1) | O(1) avg | O(1) | O(log n) | O(n) insert |
| Pop end | O(1) | n/a | O(1) | n/a | O(1) |
| Pop front | O(n) | n/a | O(1) | O(log n) smallest | O(n) |
| Search `in` | O(n) | O(1) avg | O(n) | O(n) | O(log n) |
| Min | O(n) | n/a | O(n) | O(1) | O(1) |
| Sort | O(n log n) | n/a | n/a | n/a | n/a |

Other costs:

- Slicing `a[i:j]` costs O(j - i) and copies.
- String concatenation in a loop is O(n²); use `join`.
- `s in str` substring search is O(n·m) worst case.
- `len`, `append`, `pop()`, set/dict lookup: O(1).
- `sorted` and `list.sort` use Timsort: O(n log n), stable.
- Recursion depth defaults to about 1000. For deep recursion either convert to iteration or call `sys.setrecursionlimit(10**6)`.

---

## 4. Standard library essentials

### `collections`

```python
from collections import Counter, defaultdict, deque, OrderedDict

Counter("aabbbc").most_common(2)       # [('b', 3), ('a', 2)]
c = Counter(a); c[x] += 1
Counter("abc") == Counter("cba")       # anagram check

graph: defaultdict[int, list[int]] = defaultdict(list)
graph[1].append(2)
counts: defaultdict[str, int] = defaultdict(int)

q: deque[int] = deque([1, 2])
q.append(3); q.appendleft(0)
q.pop(); q.popleft()                   # both O(1)

# LRU building block
od: OrderedDict[int, int] = OrderedDict()
od.move_to_end(1)
od.popitem(last=False)                 # remove oldest
```

### `heapq` (min-heap)

```python
import heapq

h: list[int] = []
heapq.heappush(h, 5)
heapq.heappop(h)
heapq.heapify(a)                       # O(n)
h[0]                                   # peek smallest
heapq.nlargest(3, a)
heapq.nsmallest(3, a, key=lambda x: x)

# Max-heap: negate values
heapq.heappush(h, -x)
-heapq.heappop(h)

# Tuples compare element by element: (priority, tiebreaker, payload)
heapq.heappush(h2, (dist, node))
```

Top-K pattern: keep a min-heap of size K; push, and pop when `len(h) > k`. O(n log k).

### `bisect`

```python
from bisect import bisect_left, bisect_right, insort

a = [1, 2, 4, 4, 7]
bisect_left(a, 4)      # 2: first index where a[i] >= 4
bisect_right(a, 4)     # 4: first index where a[i] > 4
insort(a, 5)           # insert keeping order
```

### `itertools`

```python
import itertools as it

list(it.permutations([1, 2, 3]))           # 6 tuples
list(it.combinations([1, 2, 3], 2))        # (1,2) (1,3) (2,3)
list(it.product("ab", repeat=2))           # aa ab ba bb
list(it.accumulate([1, 2, 3]))             # prefix sums: [1, 3, 6]
list(it.chain([1], [2, 3]))
it.groupby(sorted(words, key=len), key=len)
list(it.pairwise([1, 2, 3]))               # (1,2) (2,3)
list(it.zip_longest("ab", "c", fillvalue="-"))
```

### `functools`, `math`, `operator`

```python
from functools import cache, lru_cache, reduce, cmp_to_key
import math

@cache
def fib(n: int) -> int:
    return n if n < 2 else fib(n - 1) + fib(n - 2)

reduce(lambda a, b: a * b, [1, 2, 3, 4])   # 24

def cmp(a: str, b: str) -> int:             # custom comparator
    return -1 if a + b > b + a else 1
sorted(["3", "30", "34"], key=cmp_to_key(cmp))

math.gcd(12, 18), math.lcm(4, 6)
math.isqrt(17)                              # 4, exact integer sqrt
math.ceil(2.1), math.floor(2.9)
math.comb(5, 2), math.factorial(5)
math.log2(8), math.inf
```

### `sys`, `random`, I/O

```python
import sys, random

data = sys.stdin.read().split()
line = sys.stdin.readline().strip()
random.randint(1, 6); random.choice(a); random.shuffle(a); random.sample(a, 2)
```

---

## 5. Type hints and data structure classes

```python
from typing import Optional

class ListNode:
    def __init__(self, val: int = 0, next: Optional["ListNode"] = None) -> None:
        self.val = val
        self.next = next

class TreeNode:
    def __init__(
        self,
        val: int = 0,
        left: Optional["TreeNode"] = None,
        right: Optional["TreeNode"] = None,
    ) -> None:
        self.val = val
        self.left = left
        self.right = right
```

Common signatures you will see (LeetCode style):

```python
def f(nums: list[int], target: int) -> list[int]: ...
def g(grid: list[list[str]]) -> int: ...
def h(root: TreeNode | None) -> int: ...
def k(graph: dict[int, list[int]]) -> bool: ...
def m(intervals: list[list[int]]) -> list[list[int]]: ...
```

Python 3.9+ allows `list[int]`; before that, import `List` from `typing`.

---

## 6. OOP and design-question syntax

```python
from dataclasses import dataclass, field

class LRUCache:
    """O(1) get/put using OrderedDict."""

    def __init__(self, capacity: int) -> None:
        self.cap = capacity
        self.od: OrderedDict[int, int] = OrderedDict()

    def get(self, key: int) -> int:
        if key not in self.od:
            return -1
        self.od.move_to_end(key)
        return self.od[key]

    def put(self, key: int, value: int) -> None:
        self.od[key] = value
        self.od.move_to_end(key)
        if len(self.od) > self.cap:
            self.od.popitem(last=False)

@dataclass(order=True)
class Task:
    priority: int
    name: str = field(compare=False)
```

Know these dunders: `__init__`, `__repr__`, `__eq__`, `__hash__`, `__lt__` (for heaps and sorting), `__len__`, `__iter__`, `__next__`, `__getitem__`, `__contains__`.

Define `__lt__` on a class when you push custom objects into `heapq`:

```python
class Node:
    def __init__(self, dist: int) -> None:
        self.dist = dist

    def __lt__(self, other: "Node") -> bool:
        return self.dist < other.dist
```

Abstract classes and interfaces:

```python
from abc import ABC, abstractmethod

class Shape(ABC):
    @abstractmethod
    def area(self) -> float: ...
```

---

## 7. Algorithm patterns with Python templates

### 7.1 Hash map: two sum

```python
def two_sum(nums: list[int], target: int) -> list[int]:
    seen: dict[int, int] = {}
    for i, x in enumerate(nums):
        if target - x in seen:
            return [seen[target - x], i]
        seen[x] = i
    return []
```

O(n) time, O(n) space.

### 7.2 Two pointers

```python
def is_palindrome(s: str) -> bool:
    l, r = 0, len(s) - 1
    while l < r:
        while l < r and not s[l].isalnum():
            l += 1
        while l < r and not s[r].isalnum():
            r -= 1
        if s[l].lower() != s[r].lower():
            return False
        l += 1
        r -= 1
    return True
```

### 7.3 Sliding window

```python
def longest_unique_substring(s: str) -> int:
    last: dict[str, int] = {}
    best = start = 0
    for i, ch in enumerate(s):
        if ch in last and last[ch] >= start:
            start = last[ch] + 1
        last[ch] = i
        best = max(best, i - start + 1)
    return best
```

### 7.4 Binary search

```python
def binary_search(a: list[int], target: int) -> int:
    lo, hi = 0, len(a) - 1
    while lo <= hi:
        mid = (lo + hi) // 2
        if a[mid] == target:
            return mid
        if a[mid] < target:
            lo = mid + 1
        else:
            hi = mid - 1
    return -1

def min_feasible(lo: int, hi: int, ok) -> int:     # binary search on the answer
    while lo < hi:
        mid = (lo + hi) // 2
        if ok(mid):
            hi = mid
        else:
            lo = mid + 1
    return lo
```

### 7.5 Prefix sums and subarray sum equals K

```python
def subarray_sum(nums: list[int], k: int) -> int:
    count = total = 0
    seen: defaultdict[int, int] = defaultdict(int)
    seen[0] = 1
    for x in nums:
        total += x
        count += seen[total - k]
        seen[total] += 1
    return count
```

### 7.6 Monotonic stack: next greater element

```python
def next_greater(nums: list[int]) -> list[int]:
    res = [-1] * len(nums)
    stack: list[int] = []                 # indices with decreasing values
    for i, x in enumerate(nums):
        while stack and nums[stack[-1]] < x:
            res[stack.pop()] = x
        stack.append(i)
    return res
```

### 7.7 Linked list: reverse

```python
def reverse_list(head: ListNode | None) -> ListNode | None:
    prev = None
    while head:
        head.next, prev, head = prev, head, head.next
    return prev
```

Fast and slow pointers for cycle detection:

```python
def has_cycle(head: ListNode | None) -> bool:
    slow = fast = head
    while fast and fast.next:
        slow, fast = slow.next, fast.next.next
        if slow is fast:
            return True
    return False
```

### 7.8 Trees: DFS and BFS

```python
def max_depth(root: TreeNode | None) -> int:
    if not root:
        return 0
    return 1 + max(max_depth(root.left), max_depth(root.right))

def level_order(root: TreeNode | None) -> list[list[int]]:
    if not root:
        return []
    out: list[list[int]] = []
    q = deque([root])
    while q:
        level = []
        for _ in range(len(q)):
            node = q.popleft()
            level.append(node.val)
            if node.left:
                q.append(node.left)
            if node.right:
                q.append(node.right)
        out.append(level)
    return out

def inorder(root: TreeNode | None) -> list[int]:        # iterative
    res, stack, cur = [], [], root
    while cur or stack:
        while cur:
            stack.append(cur)
            cur = cur.left
        cur = stack.pop()
        res.append(cur.val)
        cur = cur.right
    return res
```

### 7.9 Graphs: BFS shortest path, DFS, topological sort

```python
def bfs_shortest(graph: dict[int, list[int]], src: int, dst: int) -> int:
    q = deque([(src, 0)])
    seen = {src}
    while q:
        node, d = q.popleft()
        if node == dst:
            return d
        for nxt in graph.get(node, []):
            if nxt not in seen:
                seen.add(nxt)
                q.append((nxt, d + 1))
    return -1

def num_islands(grid: list[list[str]]) -> int:
    rows, cols = len(grid), len(grid[0])

    def dfs(r: int, c: int) -> None:
        if not (0 <= r < rows and 0 <= c < cols) or grid[r][c] != "1":
            return
        grid[r][c] = "0"
        for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            dfs(r + dr, c + dc)

    count = 0
    for r in range(rows):
        for c in range(cols):
            if grid[r][c] == "1":
                dfs(r, c)
                count += 1
    return count

def topo_sort(n: int, edges: list[tuple[int, int]]) -> list[int]:
    adj: defaultdict[int, list[int]] = defaultdict(list)
    indeg = [0] * n
    for a, b in edges:
        adj[a].append(b)
        indeg[b] += 1
    q = deque(i for i in range(n) if indeg[i] == 0)
    order = []
    while q:
        u = q.popleft()
        order.append(u)
        for v in adj[u]:
            indeg[v] -= 1
            if indeg[v] == 0:
                q.append(v)
    return order if len(order) == n else []      # empty means a cycle
```

### 7.10 Dijkstra

```python
def dijkstra(graph: dict[int, list[tuple[int, int]]], src: int) -> dict[int, int]:
    dist = {src: 0}
    h = [(0, src)]
    while h:
        d, u = heapq.heappop(h)
        if d > dist.get(u, math.inf):
            continue
        for v, w in graph.get(u, []):
            nd = d + w
            if nd < dist.get(v, math.inf):
                dist[v] = nd
                heapq.heappush(h, (nd, v))
    return dist
```

O((V + E) log V).

### 7.11 Union-Find

```python
class UnionFind:
    def __init__(self, n: int) -> None:
        self.parent = list(range(n))
        self.rank = [0] * n
        self.components = n

    def find(self, x: int) -> int:
        while self.parent[x] != x:
            self.parent[x] = self.parent[self.parent[x]]     # path compression
            x = self.parent[x]
        return x

    def union(self, a: int, b: int) -> bool:
        ra, rb = self.find(a), self.find(b)
        if ra == rb:
            return False
        if self.rank[ra] < self.rank[rb]:
            ra, rb = rb, ra
        self.parent[rb] = ra
        if self.rank[ra] == self.rank[rb]:
            self.rank[ra] += 1
        self.components -= 1
        return True
```

### 7.12 Backtracking

```python
def subsets(nums: list[int]) -> list[list[int]]:
    res: list[list[int]] = []
    path: list[int] = []

    def go(i: int) -> None:
        if i == len(nums):
            res.append(path[:])          # copy!
            return
        go(i + 1)                        # skip
        path.append(nums[i])
        go(i + 1)                        # take
        path.pop()

    go(0)
    return res

def permutations(nums: list[int]) -> list[list[int]]:
    res, used, path = [], [False] * len(nums), []

    def go() -> None:
        if len(path) == len(nums):
            res.append(path[:])
            return
        for i, x in enumerate(nums):
            if used[i]:
                continue
            used[i] = True
            path.append(x)
            go()
            path.pop()
            used[i] = False

    go()
    return res
```

### 7.13 Dynamic programming

Top-down:

```python
def climb(n: int) -> int:
    @cache
    def go(i: int) -> int:
        if i <= 1:
            return 1
        return go(i - 1) + go(i - 2)
    return go(n)
```

Bottom-up, coin change:

```python
def coin_change(coins: list[int], amount: int) -> int:
    dp = [0] + [math.inf] * amount
    for a in range(1, amount + 1):
        for c in coins:
            if c <= a:
                dp[a] = min(dp[a], dp[a - c] + 1)
    return -1 if dp[amount] == math.inf else int(dp[amount])
```

2D DP, longest common subsequence:

```python
def lcs(a: str, b: str) -> int:
    dp = [[0] * (len(b) + 1) for _ in range(len(a) + 1)]
    for i in range(1, len(a) + 1):
        for j in range(1, len(b) + 1):
            if a[i - 1] == b[j - 1]:
                dp[i][j] = dp[i - 1][j - 1] + 1
            else:
                dp[i][j] = max(dp[i - 1][j], dp[i][j - 1])
    return dp[-1][-1]
```

Kadane, maximum subarray:

```python
def max_subarray(nums: list[int]) -> int:
    best = cur = nums[0]
    for x in nums[1:]:
        cur = max(x, cur + x)
        best = max(best, cur)
    return best
```

### 7.14 Intervals

```python
def merge_intervals(intervals: list[list[int]]) -> list[list[int]]:
    out: list[list[int]] = []
    for s, e in sorted(intervals):
        if out and s <= out[-1][1]:
            out[-1][1] = max(out[-1][1], e)
        else:
            out.append([s, e])
    return out
```

### 7.15 Heap: top K frequent and merge K lists

```python
def top_k_frequent(nums: list[int], k: int) -> list[int]:
    return [x for x, _ in Counter(nums).most_common(k)]

def merge_k_sorted(lists: list[list[int]]) -> list[int]:
    h = [(l[0], i, 0) for i, l in enumerate(lists) if l]
    heapq.heapify(h)
    out = []
    while h:
        val, i, j = heapq.heappop(h)
        out.append(val)
        if j + 1 < len(lists[i]):
            heapq.heappush(h, (lists[i][j + 1], i, j + 1))
    return out
```

### 7.16 Trie

```python
class Trie:
    def __init__(self) -> None:
        self.root: dict[str, dict] = {}

    def insert(self, word: str) -> None:
        node = self.root
        for ch in word:
            node = node.setdefault(ch, {})
        node["$"] = {}

    def starts_with(self, prefix: str) -> bool:
        node = self.root
        for ch in prefix:
            if ch not in node:
                return False
            node = node[ch]
        return True
```

### 7.17 Bit manipulation

```python
x & 1                 # odd check
x >> 1, x << 1
x & (x - 1)           # clear lowest set bit; x & (x-1) == 0 means power of two (x > 0)
x ^ x == 0            # XOR cancels pairs: single number
bin(x).count("1")     # popcount, or x.bit_count() on 3.10+
1 << k                # 2**k
```

---

## 8. Python-specific gotchas interviewers probe

- **Mutable default arguments:** `def f(a=[])` shares one list across calls. Use `None`.
- **Shared rows:** `[[0] * n] * m` aliases rows; use a comprehension.
- **Copying:** `b = a` aliases; `a[:]` or `a.copy()` is shallow; `copy.deepcopy` for nested.
- **Appending a reference:** `res.append(path)` stores a reference; append `path[:]`.
- **Late binding in closures:** `[lambda: i for i in range(3)]` all see the last `i`.
- **Integer division and modulo with negatives** differ from C/Java (`-7 // 2 == -4`).
- **`is` vs `==`:** small ints and interned strings may make `is` look right; do not rely on it.
- **Modifying a collection while iterating** raises errors or skips items; iterate over a copy.
- **Dict ordering:** insertion-ordered since 3.7, but sets are unordered.
- **`sort()` returns `None`:** `a = a.sort()` destroys your list.
- **Recursion limit:** about 1000 frames by default.
- **`float("inf")` in DP arrays** mixes int and float; convert at the end.
- **Global state:** use `nonlocal` for inner functions mutating an outer variable.

```python
def outer() -> int:
    count = 0
    def inc() -> None:
        nonlocal count
        count += 1
    inc()
    return count
```

---

## 9. Concurrency and system-design-adjacent Python

Interviewers at FAANG sometimes ask for a short concurrency snippet.

```python
import threading
from concurrent.futures import ThreadPoolExecutor

lock = threading.Lock()
counter = 0

def inc() -> None:
    global counter
    for _ in range(1000):
        with lock:
            counter += 1

with ThreadPoolExecutor(max_workers=4) as pool:
    futures = [pool.submit(inc) for _ in range(4)]
    for f in futures:
        f.result()
```

Concepts to be able to explain:

- The GIL: only one thread executes Python bytecode at a time. Threads help I/O-bound work; use `multiprocessing` or native extensions for CPU-bound work.
- `asyncio` for many concurrent I/O operations in one thread.
- `queue.Queue` for producer/consumer; `threading.Event` for signalling.
- Generators and iterators for streaming large data without loading it all into memory.

Rate limiter (token bucket) sketch:

```python
import time

class TokenBucket:
    def __init__(self, rate: float, capacity: int) -> None:
        self.rate, self.capacity = rate, capacity
        self.tokens = float(capacity)
        self.ts = time.monotonic()

    def allow(self) -> bool:
        now = time.monotonic()
        self.tokens = min(self.capacity, self.tokens + (now - self.ts) * self.rate)
        self.ts = now
        if self.tokens >= 1:
            self.tokens -= 1
            return True
        return False
```

---

## 10. Pattern recognition table

| Signal in the problem | Try this |
| --- | --- |
| Sorted array, find a value or boundary | Binary search |
| Pair or triple with a target sum | Hash map or sort plus two pointers |
| Longest or shortest contiguous subarray or substring | Sliding window |
| Subarray sum or count queries | Prefix sums plus hash map |
| Next greater or smaller element, histogram | Monotonic stack |
| Top K, K-th largest, streaming median | Heap |
| Shortest path, unweighted | BFS |
| Shortest path, weighted non-negative | Dijkstra |
| Dependencies, ordering, cycle in directed graph | Topological sort |
| Connected components, merging groups | Union-Find or DFS |
| All combinations, permutations, subsets | Backtracking |
| Optimal substructure with overlapping subproblems | DP |
| Prefix lookup, autocomplete, word search | Trie |
| Intervals | Sort by start, sweep |
| Single missing or duplicated number | XOR, math, or cyclic placement |
| Design a cache or data structure with O(1) ops | Hash map plus linked list (`OrderedDict`) |

---

## 11. Practice plan

| Day | Focus | Problems (LeetCode style) |
| --- | --- | --- |
| 1 | Arrays and hashing | Two Sum, Group Anagrams, Top K Frequent, Product of Array Except Self |
| 2 | Two pointers and sliding window | 3Sum, Container With Most Water, Longest Substring Without Repeating, Minimum Window Substring |
| 3 | Stack, binary search | Valid Parentheses, Daily Temperatures, Search in Rotated Array, Koko Eating Bananas |
| 4 | Linked lists and trees | Reverse List, Merge Two Lists, Max Depth, Validate BST, Level Order |
| 5 | Heaps, intervals, tries | Kth Largest, Merge K Lists, Merge Intervals, Implement Trie |
| 6 | Graphs | Number of Islands, Course Schedule, Clone Graph, Network Delay Time |
| 7 | Backtracking and DP | Subsets, Combination Sum, Climbing Stairs, Coin Change, LCS |

For each problem:

1. Code it in under 25 minutes with no editor help.
2. State complexity.
3. Write 3 test cases, including an edge case.
4. Re-solve it from scratch one week later.

## 12. Final checklist

- [ ] I know the complexity of every list, dict, set, deque, and heap operation.
- [ ] I can write BFS, DFS, binary search, sliding window, and union-find without looking.
- [ ] I can write the LRU cache and a trie from memory.
- [ ] I know the gotchas in section 8 and can explain why each one happens.
- [ ] I can convert recursion to iteration and handle the recursion limit.
- [ ] I narrate trade-offs: time vs space, simplicity vs speed.
