# Object-Oriented Programming in Python

Core OOP concepts explained with runnable Python examples. Examples use a small LLM-flavoured domain (models, messages, tools) so they carry over to AI work.

## Contents

1. Class and object
2. Attributes: instance vs class
3. Methods: instance, class, static
4. Encapsulation
5. Properties
6. Inheritance
7. Method resolution order and `super()`
8. Polymorphism
9. Abstraction and interfaces (ABC and Protocol)
10. Composition vs inheritance
11. Special (dunder) methods
12. Dataclasses
13. Common pitfalls
14. SOLID in brief
15. Exercises

---

## 1. Class and object

A **class** is a blueprint. An **object** (instance) is a concrete thing built from that blueprint.

```python
class Model:
    def __init__(self, name: str, temperature: float = 0.7) -> None:
        self.name = name
        self.temperature = temperature

    def describe(self) -> str:
        return f"{self.name} (temperature={self.temperature})"


m1 = Model("small")
m2 = Model("large", temperature=0.2)

print(m1.describe())              # small (temperature=0.7)
print(m2.describe())              # large (temperature=0.2)
print(type(m1), isinstance(m1, Model))
```

Key points:

- `__init__` is the initializer, called right after the object is created.
- `self` is the instance itself; Python passes it automatically as the first argument.
- Each object has its own state (`m1.name` differs from `m2.name`).
- Everything in Python is an object, including ints, functions, and classes.

---

## 2. Attributes: instance vs class

```python
class Counter:
    total_created = 0                     # class attribute: shared by all instances

    def __init__(self) -> None:
        self.count = 0                    # instance attribute: one per object
        Counter.total_created += 1

    def increment(self) -> None:
        self.count += 1


a, b = Counter(), Counter()
a.increment()
print(a.count, b.count)                   # 1 0
print(Counter.total_created)              # 2
```

Pitfall: mutable class attributes are shared.

```python
class Bad:
    items: list[str] = []                 # one list for ALL instances

class Good:
    def __init__(self) -> None:
        self.items: list[str] = []        # one list per instance
```

---

## 3. Methods: instance, class, static

```python
class Tokenizer:
    default_vocab_size = 50_000

    def __init__(self, vocab_size: int) -> None:
        self.vocab_size = vocab_size

    def encode(self, text: str) -> list[int]:                     # instance method
        return [hash(w) % self.vocab_size for w in text.split()]

    @classmethod
    def default(cls) -> "Tokenizer":                              # alternative constructor
        return cls(cls.default_vocab_size)

    @staticmethod
    def normalize(text: str) -> str:                              # no self/cls needed
        return " ".join(text.lower().split())


t = Tokenizer.default()
print(t.vocab_size)
print(Tokenizer.normalize("  Hello   WORLD "))
```

| Kind | First argument | Use for |
| --- | --- | --- |
| Instance method | `self` | Works with a particular object's state |
| `@classmethod` | `cls` | Alternative constructors, class-level behaviour |
| `@staticmethod` | none | Helper that logically belongs to the class |

---

## 4. Encapsulation

Encapsulation means bundling data with the methods that operate on it and controlling access to internals.

Python uses naming conventions rather than hard access control:

| Name | Meaning |
| --- | --- |
| `name` | Public |
| `_name` | "Protected" by convention: internal, do not touch from outside |
| `__name` | Name-mangled to `_ClassName__name`: avoids accidental clashes in subclasses |

```python
class Account:
    def __init__(self, owner: str, balance: float) -> None:
        self.owner = owner
        self._balance = balance           # internal state

    def deposit(self, amount: float) -> None:
        if amount <= 0:
            raise ValueError("amount must be positive")
        self._balance += amount

    def withdraw(self, amount: float) -> None:
        if amount > self._balance:
            raise ValueError("insufficient funds")
        self._balance -= amount

    @property
    def balance(self) -> float:           # read-only view
        return self._balance


acct = Account("Ada", 100)
acct.deposit(50)
print(acct.balance)                       # 150
# acct.balance = 0   -> AttributeError: property has no setter
```

Callers use the public methods, so the class can enforce its invariants (balance never negative).

---

## 5. Properties

`@property` lets you expose a computed or validated attribute with plain attribute syntax.

```python
class Temperature:
    def __init__(self, celsius: float) -> None:
        self.celsius = celsius            # goes through the setter

    @property
    def celsius(self) -> float:
        return self._celsius

    @celsius.setter
    def celsius(self, value: float) -> None:
        if value < -273.15:
            raise ValueError("below absolute zero")
        self._celsius = value

    @property
    def fahrenheit(self) -> float:        # computed, read-only
        return self._celsius * 9 / 5 + 32


t = Temperature(25)
print(t.fahrenheit)                       # 77.0
t.celsius = 30
```

Start with plain attributes. Switch to a property later if you need validation; callers do not change.

---

## 6. Inheritance

A subclass reuses and extends a base class. It models an **"is-a"** relationship.

```python
class Animal:
    def __init__(self, name: str) -> None:
        self.name = name

    def speak(self) -> str:
        return "..."

    def __repr__(self) -> str:
        return f"{type(self).__name__}({self.name!r})"


class Dog(Animal):
    def speak(self) -> str:               # override
        return "Woof"


class Cat(Animal):
    def __init__(self, name: str, indoor: bool = True) -> None:
        super().__init__(name)            # run the parent initializer
        self.indoor = indoor

    def speak(self) -> str:
        return "Meow"


pets = [Dog("Rex"), Cat("Tom")]
for p in pets:
    print(p, p.speak())

print(isinstance(pets[0], Animal))        # True
print(issubclass(Cat, Animal))            # True
```

Always call `super().__init__(...)` in a subclass `__init__` unless you deliberately skip parent setup.

### Multiple inheritance and mixins

```python
class JsonMixin:
    def to_json(self) -> str:
        import json
        return json.dumps(self.__dict__)


class Point(JsonMixin):
    def __init__(self, x: int, y: int) -> None:
        self.x, self.y = x, y


print(Point(1, 2).to_json())              # {"x": 1, "y": 2}
```

Use mixins for small, single-purpose behaviour that is added to many classes. Avoid deep or diamond-shaped hierarchies.

---

## 7. Method resolution order and `super()`

With multiple inheritance, Python decides which method wins using the **MRO** (C3 linearisation).

```python
class A:
    def hello(self) -> str:
        return "A"


class B(A):
    def hello(self) -> str:
        return "B>" + super().hello()


class C(A):
    def hello(self) -> str:
        return "C>" + super().hello()


class D(B, C):
    def hello(self) -> str:
        return "D>" + super().hello()


print(D().hello())                        # D>B>C>A
print([k.__name__ for k in D.__mro__])    # ['D', 'B', 'C', 'A', 'object']
```

`super()` means "next class in the MRO", not "the parent class". If every class in a hierarchy calls `super()`, each method runs exactly once.

---

## 8. Polymorphism

Different types respond to the same call in their own way. The caller does not need to know the concrete type.

```python
class Shape:
    def area(self) -> float:
        raise NotImplementedError


class Circle(Shape):
    def __init__(self, r: float) -> None:
        self.r = r

    def area(self) -> float:
        return 3.14159 * self.r**2


class Rect(Shape):
    def __init__(self, w: float, h: float) -> None:
        self.w, self.h = w, h

    def area(self) -> float:
        return self.w * self.h


def total_area(shapes: list[Shape]) -> float:
    return sum(s.area() for s in shapes)


print(total_area([Circle(1), Rect(2, 3)]))
```

### Duck typing

Python cares about what an object can do, not what it inherits from.

```python
class Duck:
    def quack(self) -> str:
        return "Quack"


class Robot:
    def quack(self) -> str:
        return "Beep-quack"


def make_it_quack(thing) -> str:          # anything with .quack() works
    return thing.quack()


print(make_it_quack(Duck()), make_it_quack(Robot()))
```

"If it walks like a duck and quacks like a duck, it is a duck."

---

## 9. Abstraction and interfaces

Python has no `interface` keyword. There are two idiomatic ways to define one.

### 9.1 Abstract base classes (nominal typing)

Subclasses must explicitly inherit and implement the abstract methods.

```python
from abc import ABC, abstractmethod


class LLMClient(ABC):
    @abstractmethod
    def complete(self, prompt: str) -> str:
        """Return the model's reply."""

    def shout(self, prompt: str) -> str:      # shared concrete behaviour
        return self.complete(prompt).upper()


class EchoClient(LLMClient):
    def complete(self, prompt: str) -> str:
        return f"echo: {prompt}"


# LLMClient()                  -> TypeError: can't instantiate abstract class
print(EchoClient().shout("hi"))  # ECHO: HI
```

Instantiating a subclass that forgets an abstract method also raises `TypeError`, so mistakes are caught early.

### 9.2 Protocols (structural typing)

Any class with matching methods satisfies the protocol, with no inheritance required. Checked by tools like `pyright` and `mypy`.

```python
from typing import Protocol, runtime_checkable


@runtime_checkable
class Embedder(Protocol):
    def embed(self, text: str) -> list[float]: ...


class LengthEmbedder:                     # no base class
    def embed(self, text: str) -> list[float]:
        return [float(len(text))]


def index(docs: list[str], model: Embedder) -> list[list[float]]:
    return [model.embed(d) for d in docs]


print(index(["a", "bb"], LengthEmbedder()))
print(isinstance(LengthEmbedder(), Embedder))   # True (runtime_checkable)
```

| | ABC | Protocol |
| --- | --- | --- |
| Must inherit | yes | no |
| Can provide shared code | yes | no (interface only) |
| Enforced at | instantiation | static type check |
| Good for | Your own class families | Third-party or duck-typed objects, easy mocking |

Both let you code against an abstraction and swap implementations, which is the key to testable AI code (real model vs fake model).

---

## 10. Composition vs inheritance

Inheritance is **"is-a"**. Composition is **"has-a"**: one object holds others and delegates to them.

```python
class Retriever:
    def __init__(self, docs: list[str]) -> None:
        self.docs = docs

    def search(self, query: str) -> list[str]:
        return [d for d in self.docs if query.lower() in d.lower()]


class Assistant:
    def __init__(self, client: LLMClient, retriever: Retriever) -> None:
        self.client = client                  # injected dependencies
        self.retriever = retriever

    def answer(self, question: str) -> str:
        context = "\n".join(self.retriever.search(question))
        return self.client.complete(f"Context:\n{context}\n\nQ: {question}")


bot = Assistant(EchoClient(), Retriever(["Python is great", "Java is fine"]))
print(bot.answer("python"))
```

Guidelines:

- Prefer composition: it is more flexible and easier to test.
- Use inheritance only for a genuine is-a relationship with shared behaviour.
- **Dependency injection** (passing `client` in) lets tests supply a fake.

---

## 11. Special (dunder) methods

Dunder methods let your objects work with Python syntax and built-ins.

```python
class Vector:
    def __init__(self, *xs: float) -> None:
        self.xs = tuple(xs)

    def __repr__(self) -> str:                    # unambiguous, for developers
        return f"Vector{self.xs}"

    def __str__(self) -> str:                     # friendly, for print()
        return "<" + ", ".join(map(str, self.xs)) + ">"

    def __len__(self) -> int:
        return len(self.xs)

    def __getitem__(self, i: int) -> float:
        return self.xs[i]

    def __iter__(self):
        return iter(self.xs)

    def __add__(self, other: "Vector") -> "Vector":
        return Vector(*(a + b for a, b in zip(self.xs, other.xs, strict=True)))

    def __mul__(self, k: float) -> "Vector":
        return Vector(*(a * k for a in self.xs))

    def __eq__(self, other: object) -> bool:
        return isinstance(other, Vector) and self.xs == other.xs

    def __hash__(self) -> int:
        return hash(self.xs)

    def __bool__(self) -> bool:
        return any(self.xs)


v = Vector(1, 2) + Vector(3, 4)
print(v, repr(v), len(v), v[0], list(v), v * 2, v == Vector(4, 6))
```

| Method | Triggered by |
| --- | --- |
| `__init__` | `Vector(...)` |
| `__repr__` / `__str__` | `repr(x)` / `print(x)` |
| `__eq__`, `__lt__` | `==`, `<` |
| `__hash__` | `hash(x)`, sets and dict keys |
| `__len__`, `__getitem__`, `__iter__`, `__contains__` | `len`, `x[i]`, `for`, `in` |
| `__add__`, `__mul__` | `+`, `*` |
| `__call__` | `x(...)` |
| `__enter__` / `__exit__` | `with x:` |
| `__bool__` | `if x:` |

If you define `__eq__`, also define `__hash__` (or set it to `None`) so that equal objects hash equally.

### Callable objects and context managers

```python
class Multiplier:
    def __init__(self, k: int) -> None:
        self.k = k

    def __call__(self, x: int) -> int:
        return x * self.k


triple = Multiplier(3)
print(triple(5))                              # 15


class Timer:
    def __enter__(self):
        import time
        self.start = time.perf_counter()
        return self

    def __exit__(self, exc_type, exc, tb) -> None:
        import time
        print(f"elapsed {time.perf_counter() - self.start:.4f}s")


with Timer():
    sum(range(100_000))
```

---

## 12. Dataclasses

For classes that mainly hold data, `@dataclass` generates `__init__`, `__repr__`, and `__eq__`.

```python
from dataclasses import dataclass, field


@dataclass(frozen=True)
class Message:
    role: str
    content: str


@dataclass
class Conversation:
    messages: list[Message] = field(default_factory=list)

    def add(self, role: str, content: str) -> None:
        self.messages.append(Message(role, content))


c = Conversation()
c.add("user", "hi")
print(c)
```

See `message.md` for a detailed walkthrough of this example.

---

## 13. Common pitfalls

- **Forgetting `self`:** `def method():` inside a class fails with "takes 0 positional arguments but 1 was given".
- **Mutable class attributes** shared by all instances (see section 2).
- **Mutable default arguments:** `def __init__(self, items=[])`. Use `None` and create the list inside.
- **Not calling `super().__init__()`** in subclasses.
- **Overusing inheritance:** deep hierarchies are brittle. Prefer composition.
- **Defining `__eq__` without `__hash__`:** the class becomes unhashable.
- **Treating `_private` as enforced:** it is only a convention.
- **Catching design problems late:** use ABCs or Protocols plus type checking so errors appear early.

---

## 14. SOLID in brief

| Principle | Meaning | Python hint |
| --- | --- | --- |
| **S**ingle responsibility | A class has one reason to change | Split `Retriever` from `Assistant` |
| **O**pen/closed | Open for extension, closed for modification | Add a new `LLMClient` subclass rather than editing `if` chains |
| **L**iskov substitution | Subclasses must work wherever the base class is used | Do not strengthen preconditions or break return types |
| **I**nterface segregation | Prefer small interfaces | Small `Protocol`s such as `Embedder` |
| **D**ependency inversion | Depend on abstractions | Inject `LLMClient`, do not hard-code a vendor |

---

## 15. Exercises

1. Write a `BankAccount` class with `deposit`, `withdraw`, and a read-only `balance` property. Raise `ValueError` on overdraft.
2. Create `Shape` as an ABC with `area()` and `perimeter()`. Implement `Circle` and `Rect`, then sort a list of shapes by area.
3. Define a `Protocol` named `Tool` with `name: str` and `run(self, arg: str) -> str`. Write two unrelated classes that satisfy it and a function that runs a list of tools.
4. Build `FakeClient(LLMClient)` that returns canned replies, and test `Assistant` with it (no network).
5. Implement `Matrix` with `__add__`, `__mul__` (scalar), `__eq__`, `__repr__`, and `__getitem__` for `m[i][j]`.
6. Write a mixin `ReprMixin` that gives any class a `__repr__` showing all its attributes. Apply it to two classes.
7. Predict the output of `D().hello()` in section 7 if `C` did not call `super().hello()`. Then run it.

## Summary

| Concept | One line |
| --- | --- |
| Class / object | Blueprint / instance with its own state |
| Encapsulation | Hide internals, expose a clear public API |
| Inheritance | "is-a" reuse via subclassing |
| Polymorphism | Same call, different behaviour per type |
| Abstraction | Program against ABCs or Protocols, not concrete classes |
| Composition | "has-a": build behaviour from collaborating objects |
| Dunder methods | Make objects work with Python syntax |
| Dataclass | Boilerplate-free data holders |
