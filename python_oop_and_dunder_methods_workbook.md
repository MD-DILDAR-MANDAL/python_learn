# Python Advanced OOP & Dunder Methods Workbook
## 10 Progressive Coding Challenges: Iterators, Context Managers, & Descriptors

---

## Core Mechanics Quick Reference

| Protocol | Required Dunder Methods | Key Rules | Common Use Cases |
| :--- | :--- | :--- | :--- |
| **Iterator Protocol** | `__iter__()`, `__next__()` | `__iter__` must return `self`; `__next__` must return the next item or raise `StopIteration`. | Streaming data, chunking, custom traversal sequences. |
| **Context Manager Protocol** | `__enter__()`, `__exit__()` | `__enter__` returns the `as` target; `__exit__` catches `(exc_type, exc_val, exc_tb)` and suppresses errors if it returns `True`. | Resource cleanup, transaction rollbacks, scoped state mutation. |
| **Descriptor Protocol** | `__get__()`, `__set__()`, `__delete__()`, `__set_name__()` | Defined on the **class** level; `__set_name__` captures variable name; `__set__` turns it into a *Data Descriptor* (overrides instance `__dict__`). | Type validation, lazy evaluation, ORM fields, access control. |

---

## Challenge 1: Sliding Window Batch Iterator

### 🎯 Objective
Implement a custom iterator that chunks any sequence into sliding or fixed-size batches using `__iter__` and `__next__` without loading duplicate slices into memory.

### 📝 Problem Description
Write a class `WindowedBatchIterator` that takes an iterable data source, a `window_size`, and a `step`:
1. When iterated over with a `for` loop, it yields consecutive slices/lists of length `window_size`.
2. After each yield, advance the sequence index by `step`.
3. Raise `StopIteration` cleanly when there are not enough elements to form a complete window (or when data is exhausted).

### 💻 Starter Template
```python
class WindowedBatchIterator:
    def __init__(self, data: list, window_size: int, step: int = 1):
        self.data = data
        self.window_size = window_size
        self.step = step
        self.index = 0

    def __iter__(self):
        # TODO: Reset or return the iterator instance
        pass

    def __next__(self) -> list:
        # TODO: Compute window, increment self.index by step, raise StopIteration when done
        pass

if __name__ == "__main__":
    items = [1, 2, 3, 4, 5, 6, 7]
    iterator = WindowedBatchIterator(items, window_size=3, step=2)
    
    # Expected output: [1, 2, 3], [3, 4, 5], [5, 6, 7]
    for batch in iterator:
        print(batch)
```

### 💡 Hint
Check if `self.index + self.window_size > len(self.data)`. If true, raise `StopIteration`.

---

## Challenge 2: Reversible Circular Ring Buffer

### 🎯 Objective
Create an iterable container that supports bidirectional iteration (`__iter__` and `__reversed__`) over a fixed-capacity ring buffer.

### 📝 Problem Description
Implement a fixed-size `RingBuffer(capacity: int)`:
- `append(item)`: Adds an item. If buffer is full, overwrites oldest element.
- `__iter__()`: Yields elements in chronological order (oldest to newest).
- `__reversed__()`: Yields elements in reverse chronological order (newest to oldest).
- `__len__()`: Returns current number of valid elements stored.

### 💻 Starter Template
```python
class RingBuffer:
    def __init__(self, capacity: int):
        self.capacity = capacity
        self._buffer = [None] * capacity
        self._head = 0  # Points to write position
        self._size = 0

    def append(self, item) -> None:
        # TODO: Add item to circular buffer, update head and size
        pass

    def __len__(self) -> int:
        return self._size

    def __iter__(self):
        # TODO: Yield elements from oldest to newest
        pass

    def __reversed__(self):
        # TODO: Yield elements from newest to oldest
        pass

if __name__ == "__main__":
    rb = RingBuffer(3)
    for i in [10, 20, 30, 40]:  # 10 is overwritten by 40
        rb.append(i)

    print("Chronological:", list(rb))            # Expected: [20, 30, 40]
    print("Reversed:", list(reversed(rb)))        # Expected: [40, 30, 20]
```

### 💡 Hint
The oldest item's index is `(self._head - self._size) % self.capacity`. Iterate `self._size` times using modulo arithmetic.

---

## Challenge 3: Transactional State Rollback Context Manager

### 🎯 Objective
Implement an atomic state dictionary context manager using `__enter__` and `__exit__` with selective exception suppression.

### 📝 Problem Description
Create a class `AtomicDictTransaction`:
1. `__enter__`: Takes a target dictionary, creates an isolated working copy, and returns it to the `with ... as` block.
2. `__exit__`:
   - If the block finishes without error, commit all modifications to the target dictionary.
   - If an exception occurs, abandon the working copy and leave the original dictionary untouched.
   - If the exception is `ValueError`, suppress it (return `True`); any other exception should propagate normally (return `False`).

### 💻 Starter Template
```python
import copy

class AtomicDictTransaction:
    def __init__(self, target_dict: dict):
        self.target = target_dict
        self._backup = None
        self._working_copy = None

    def __enter__(self) -> dict:
        # TODO: Prepare isolated state and return working copy
        pass

    def __exit__(self, exc_type, exc_val, exc_tb) -> bool:
        # TODO: Commit if exc_type is None; discard if error; suppress ValueError
        pass

if __name__ == "__main__":
    config = {"host": "localhost", "port": 8080}
    
    # Case 1: Successful Transaction
    with AtomicDictTransaction(config) as tx:
        tx["port"] = 9000
        tx["env"] = "prod"
    print("Post-Success Config:", config)  # Expected: {"host": "localhost", "port": 9000, "env": "prod"}

    # Case 2: Failed Transaction with Handled/Suppressed Exception
    try:
        with AtomicDictTransaction(config) as tx:
            tx["port"] = 3000
            raise ValueError("Invalid configuration detected")
    except ValueError:
        print("This should NOT print because ValueError is suppressed")

    print("Post-Rollback Config:", config)  # Expected: unchanged from previous step
```

### 💡 Hint
Return `True` explicitly in `__exit__` when `exc_type is ValueError` to signal Python that the error has been handled.

---

## Challenge 4: Hierarchical Profiler with Dynamic Context Inspection

### 🎯 Objective
Build a nested code execution timer that tracks runtime metrics, supports nesting depth indentation, and exposes live metadata to the active block.

### 📝 Problem Description
Create a context manager `CodeProfiler(name: str)`:
1. Measures precise wall-clock execution time of the enclosed block.
2. Tracks nest level globally (e.g., if a profiler runs inside another profiler, indent child outputs by 2 spaces).
3. Allows the caller to query `profiler.elapsed` dynamically inside or after the block.

### 💻 Starter Template
```python
import time

class CodeProfiler:
    _current_depth = 0  # Class variable to track nesting depth across instances

    def __init__(self, label: str):
        self.label = label
        self.start_time = 0.0
        self.end_time = 0.0
        self.elapsed = 0.0

    def __enter__(self):
        # TODO: Update depth, record start time, return self
        pass

    def __exit__(self, exc_type, exc_val, exc_tb):
        # TODO: Calculate elapsed, decrement depth, print indented runtime log
        pass

if __name__ == "__main__":
    with CodeProfiler("Outer Pipeline") as outer:
        time.sleep(0.1)
        with CodeProfiler("Inner Extraction"):
            time.sleep(0.2)
        with CodeProfiler("Inner Transformation"):
            time.sleep(0.1)
    print(f"Total recorded outer duration: {outer.elapsed:.4f}s")
```

### 💡 Hint
Increment `CodeProfiler._current_depth` on entry and decrement it inside a `finally` or at the end of `__exit__`.

---

## Challenge 5: Asynchronous Resource Lease Manager

### 🎯 Objective
Implement an asynchronous context manager using `__aenter__` and `__aexit__` to manage concurrent lease locks on limited mock resources.

### 📝 Problem Description
Write an async context manager `ResourceLease(resource_id: str, lock: asyncio.Lock)`:
1. `__aenter__`: Acquires the async lock, simulates async connection handshake (`asyncio.sleep(0.05)`), and returns an active lease token.
2. `__aexit__`: Simulates async flush/teardown and releases the lock safely even if the enclosed coroutine fails.

### 💻 Starter Template
```python
import asyncio

class ResourceLease:
    def __init__(self, resource_id: str, lock: asyncio.Lock):
        self.resource_id = resource_id
        self.lock = lock

    async def __aenter__(self) -> str:
        # TODO: Acquire lock asynchronously, simulate setup, return token
        pass

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        # TODO: Simulate async teardown and release lock safely
        pass

async def worker(worker_id: int, lease_mgr: ResourceLease):
    async with lease_mgr as token:
        print(f"Worker {worker_id} acquired {token}")
        await asyncio.sleep(0.1)
        print(f"Worker {worker_id} finished work")

async def main():
    shared_lock = asyncio.Lock()
    manager = ResourceLease("DB_POOL_PRIMARY", shared_lock)
    await asyncio.gather(*(worker(i, manager) for i in range(3)))

if __name__ == "__main__":
    asyncio.run(main())
```

### 💡 Hint
Remember that `await self.lock.acquire()` and `self.lock.release()` are standard patterns; always ensure release occurs in `__aexit__`.

---

## Challenge 6: Validated String Field Descriptor with `__set_name__`

### 🎯 Objective
Master the Descriptor protocol (`__get__`, `__set__`, `__set_name__`) to implement transparent, reusable attribute validation without hardcoded private variable names.

### 📝 Problem Description
Build a descriptor class `ValidatedString`:
- Accept constraints: `min_len: int = 1`, `max_len: int = 255`, `regex: str | None = None`.
- Use `__set_name__(self, owner, name)` to automatically determine the private storage key (`f"_{name}"`).
- In `__set__`: Ensure the assigned value is a string and satisfies length/regex boundaries before storing it in `instance.__dict__`. Raise `TypeError` or `ValueError` on failure.
- In `__get__`: Return the stored value when accessed via an instance, or return the descriptor instance itself when accessed via the class.

### 💻 Starter Template
```python
import re

class ValidatedString:
    def __init__(self, min_len: int = 1, max_len: int = 50, pattern: str | None = None):
        self.min_len = min_len
        self.max_len = max_len
        self.pattern = re.compile(pattern) if pattern else None
        self.storage_name = ""

    def __set_name__(self, owner, name):
        # TODO: Set dynamic private variable storage name
        pass

    def __get__(self, instance, owner):
        # TODO: Return self if accessed from class; return private value if accessed from instance
        pass

    def __set__(self, instance, value):
        # TODO: Validate type, length, and regex pattern, then assign to instance
        pass

class UserAccount:
    username = ValidatedString(min_len=3, max_len=15, pattern=r"^[a-zA-Z0-9_]+$")
    email = ValidatedString(min_len=5, max_len=50, pattern=r"^[^@]+@[^@]+\.[^@]+$")

    def __init__(self, username: str, email: str):
        self.username = username
        self.email = email

if __name__ == "__main__":
    user = UserAccount("john_doe", "john@example.com")
    print(f"Created user: {user.username} - {user.email}")
    
    try:
        user.username = "ab"  # Too short! Should raise ValueError
    except ValueError as e:
        print("Validation caught error:", e)
```

### 💡 Hint
When `instance is None` in `__get__`, return `self`. Store values inside `instance.__dict__[self.storage_name]` to avoid infinite recursion.

---

## Challenge 7: Custom Lazy Evaluated Property Descriptor (`@LazyProperty`)

### 🎯 Objective
Implement an efficient, non-data descriptor that mimics a cached property: computes its value once on first access and stores it directly on the instance.

### 📝 Problem Description
Create a descriptor decorator class `LazyProperty`:
1. Wraps a nullary method (like standard `@property`).
2. When accessed for the first time on an instance (`instance.attr`), it executes the wrapped function, stores the computed value directly into `instance.__dict__`, and returns the result.
3. On subsequent accesses, Python's attribute lookup rules will find the value in `instance.__dict__` first, bypassing the descriptor computation completely.

### 💻 Starter Template
```python
import time

class LazyProperty:
    def __init__(self, func):
        self.func = func
        self.name = func.__name__

    def __get__(self, instance, owner):
        # TODO: Handle class vs instance access; compute, store in instance dict, and return
        pass

class DatasetAnalyzer:
    def __init__(self, data: list[int]):
        self.data = data

    @LazyProperty
    def variance(self) -> float:
        print("⚡ Calculating variance (heavy computation)...")
        time.sleep(0.5)
        mean = sum(self.data) / len(self.data)
        return sum((x - mean) ** 2 for x in self.data) / len(self.data)

if __name__ == "__main__":
    analyzer = DatasetAnalyzer([10, 20, 30, 40, 50])
    
    print("Access 1:", analyzer.variance)  # Should trigger computation
    print("Access 2:", analyzer.variance)  # Instantaneous, no re-computation
```

### 💡 Hint
Since `LazyProperty` only defines `__get__` (and not `__set__`), it is a **Non-Data Descriptor**. Setting `instance.__dict__[self.name] = value` ensures future lookups hit the instance dictionary directly.

---

## Challenge 8: Bounded Numerical Range Descriptor with WeakKeyDictionary

### 🎯 Objective
Learn how to build descriptors for classes where mutating `instance.__dict__` directly is discouraged or prevented (e.g., classes using `__slots__` or immutable wrappers) using `weakref.WeakKeyDictionary`.

### 📝 Problem Description
Write a descriptor `BoundedNumber(min_value: float, max_value: float)`:
1. Store instance values in a `weakref.WeakKeyDictionary` internal to the descriptor instance.
2. In `__set__`: Enforce that the number is within `[min_value, max_value]`.
3. In `__delete__`: Remove the instance's entry from the internal weak dictionary.
4. Ensure garbage collection of host instances is not blocked by the descriptor holding references.

### 💻 Starter Template
```python
import weakref

class BoundedNumber:
    def __init__(self, min_value: float, max_value: float):
        self.min_value = min_value
        self.max_value = max_value
        self._values = weakref.WeakKeyDictionary()

    def __get__(self, instance, owner):
        # TODO: Handle class access and retrieve instance state
        pass

    def __set__(self, instance, value: float):
        # TODO: Validate bounds and update weak dict
        pass

    def __delete__(self, instance):
        # TODO: Delete instance key from weak dict
        pass

class GameCharacter:
    health = BoundedNumber(0.0, 100.0)
    mana = BoundedNumber(0.0, 50.0)

    def __init__(self, health: float, mana: float):
        self.health = health
        self.mana = mana

if __name__ == "__main__":
    hero = GameCharacter(90.0, 40.0)
    print(f"Hero stats: HP={hero.health}, Mana={hero.mana}")
    
    try:
        hero.health = 150.0  # Out of bounds!
    except ValueError as e:
        print("Correctly caught out-of-bounds assignment:", e)
```

### 💡 Hint
`self._values[instance] = value` automatically uses the instance as a weak key.

---

## Challenge 9: Immutable Value Object via Dunder Metaprogramming

### 🎯 Objective
Build a frozen, hashable data container from scratch without `@dataclass(frozen=True)` by overriding `__setattr__`, `__delattr__`, `__eq__`, `__hash__`, and `__repr__`.

### 📝 Problem Description
Implement a class `FrozenRecord`:
1. `__init__(**kwargs)`: Sets initial dynamic attributes.
2. `__setattr__` and `__delattr__`: Once initialized, any attempt to set or delete attributes raises `TypeError("Cannot modify immutable FrozenRecord")`.
3. `__eq__`: Two records are equal if their internal key-value attributes are identical.
4. `__hash__`: Deterministically computed so `FrozenRecord` instances can be used as keys in sets and dictionaries.
5. `__repr__`: Returns a clean string representation, e.g., `FrozenRecord(x=10, y=20)`.

### 💻 Starter Template
```python
class FrozenRecord:
    def __init__(self, **kwargs):
        # TODO: Initialize attributes safely before freezing
        pass

    def __setattr__(self, key, value):
        # TODO: Allow writing during initialization, block thereafter
        pass

    def __delattr__(self, key):
        # TODO: Block attribute deletion
        pass

    def __eq__(self, other) -> bool:
        # TODO: Compare internal attribute dictionaries
        pass

    def __hash__(self) -> int:
        # TODO: Return hash of sorted immutable tuple of items
        pass

    def __repr__(self) -> str:
        # TODO: Format representation
        pass

if __name__ == "__main__":
    rec1 = FrozenRecord(id=1, name="Asset_Alpha")
    rec2 = FrozenRecord(id=1, name="Asset_Alpha")
    
    print("Equality check:", rec1 == rec2)           # Expected: True
    print("Hash check in set:", len({rec1, rec2}))     # Expected: 1
    
    try:
        rec1.name = "Asset_Beta"                      # Should raise TypeError
    except TypeError as e:
        print("Caught mutation error:", e)
```

### 💡 Hint
Use `super().__setattr__('_is_frozen', False)` during `__init__` so you can populate `self.__dict__` before setting `_is_frozen = True`.

---

## Challenge 10: Capstone Project — Lightweight Schema Engine & Transactional Model

### 🎯 Objective
Combine descriptors (`Field` type-checkers), dunder metadata (`__init_subclass__`), custom iterators (`__iter__`), and context managers (`__enter__`/`__exit__`) into a standalone mini-ORM record engine.

### 📝 Problem Description
Build a model system:
1. **Descriptor Layer**: A `Field(expected_type)` descriptor that validates types on assignment and captures attribute names.
2. **Class Registration**: A base class `Model` that uses `__init_subclass__` to gather all declared `Field` descriptors into a class-level dictionary `_fields`.
3. **Iterator Protocol**: Iterating over a `Model` instance (`for field, val in instance:`) yields `(field_name, field_value)` tuples.
4. **Context Manager Protocol**: `instance.transaction()` returns a context manager that allows mutating fields; if an exception is raised, it rolls back all field values to their pre-transaction state.

### 💻 Starter Template
```python
class Field:
    def __init__(self, expected_type: type):
        self.expected_type = expected_type
        self.name = ""

    def __set_name__(self, owner, name):
        self.name = name

    def __get__(self, instance, owner):
        if instance is None:
            return self
        return instance.__dict__.get(self.name)

    def __set__(self, instance, value):
        if not isinstance(value, self.expected_type):
            raise TypeError(f"Field '{self.name}' must be of type {self.expected_type.__name__}")
        instance.__dict__[self.name] = value

class Model:
    def __init_subclass__(cls, **kwargs):
        super().__init_subclass__(**kwargs)
        # TODO: Scan cls and collect all Field descriptors into cls._fields dict
        pass

    def __init__(self, **kwargs):
        # TODO: Assign kwargs to attributes
        pass

    def __iter__(self):
        # TODO: Yield (field_name, getattr(self, field_name)) for all defined fields
        pass

    def transaction(self):
        # TODO: Return a context manager that provides rollback protection
        pass

# Example usage class
class Product(Model):
    title = Field(str)
    price = Field(float)
    stock = Field(int)

if __name__ == "__main__":
    p = Product(title="Laptop", price=999.99, stock=10)
    print("Initial attributes:", dict(p))

    # Test Rollback
    try:
        with p.transaction():
            p.price = 799.99
            p.stock = -5  # Let's say this triggers an application rule
            raise ValueError("Negative stock is not permitted!")
    except ValueError:
        print("Transaction failed as expected.")

    print("Post-rollback price:", p.price)  # Expected: 999.99
```

---

## 📖 Complete Reference Solutions & Explanations

<details>
<summary><strong>Click to expand Solutions for Challenges 1 to 10</strong></summary>

### Solution 1: Sliding Window Batch Iterator
```python
class WindowedBatchIterator:
    def __init__(self, data: list, window_size: int, step: int = 1):
        self.data = data
        self.window_size = window_size
        self.step = step
        self.index = 0

    def __iter__(self):
        self.index = 0  # Reset on new iteration
        return self

    def __next__(self) -> list:
        if self.index + self.window_size > len(self.data):
            raise StopIteration
        window = self.data[self.index : self.index + self.window_size]
        self.index += self.step
        return window
```

---

### Solution 2: Reversible Circular Ring Buffer
```python
class RingBuffer:
    def __init__(self, capacity: int):
        self.capacity = capacity
        self._buffer = [None] * capacity
        self._head = 0
        self._size = 0

    def append(self, item) -> None:
        self._buffer[self._head] = item
        self._head = (self._head + 1) % self.capacity
        if self._size < self.capacity:
            self._size += 1

    def __len__(self) -> int:
        return self._size

    def __iter__(self):
        start_idx = (self._head - self._size) % self.capacity
        for i in range(self._size):
            yield self._buffer[(start_idx + i) % self.capacity]

    def __reversed__(self):
        for i in range(1, self._size + 1):
            yield self._buffer[(self._head - i) % self.capacity]
```

---

### Solution 3: Transactional State Rollback Context Manager
```python
class AtomicDictTransaction:
    def __init__(self, target_dict: dict):
        self.target = target_dict
        self._working_copy = None

    def __enter__(self) -> dict:
        self._working_copy = self.target.copy()
        return self._working_copy

    def __exit__(self, exc_type, exc_val, exc_tb) -> bool:
        if exc_type is None:
            self.target.clear()
            self.target.update(self._working_copy)
            return False
        
        # Discard working copy on error
        if exc_type is ValueError:
            return True  # Suppress ValueError
        return False     # Let other exceptions propagate
```

---

### Solution 4: Hierarchical Profiler Context Manager
```python
import time

class CodeProfiler:
    _current_depth = 0

    def __init__(self, label: str):
        self.label = label
        self.start_time = 0.0
        self.elapsed = 0.0

    def __enter__(self):
        self.start_time = time.perf_counter()
        CodeProfiler._current_depth += 1
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.elapsed = time.perf_counter() - self.start_time
        CodeProfiler._current_depth -= 1
        indent = "  " * CodeProfiler._current_depth
        print(f"{indent}⏱ [{self.label}] took {self.elapsed:.6f}s")
        return False
```

---

### Solution 5: Asynchronous Resource Lease Manager
```python
import asyncio

class ResourceLease:
    def __init__(self, resource_id: str, lock: asyncio.Lock):
        self.resource_id = resource_id
        self.lock = lock

    async def __aenter__(self) -> str:
        await self.lock.acquire()
        await asyncio.sleep(0.02)  # Simulate handshake
        return f"LEASE_TOKEN_FOR_{self.resource_id}"

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        try:
            await asyncio.sleep(0.01)  # Simulate flush
        finally:
            self.lock.release()
        return False
```

---

### Solution 6: Validated String Field Descriptor
```python
import re

class ValidatedString:
    def __init__(self, min_len: int = 1, max_len: int = 50, pattern: str | None = None):
        self.min_len = min_len
        self.max_len = max_len
        self.pattern = re.compile(pattern) if pattern else None
        self.storage_name = ""

    def __set_name__(self, owner, name):
        self.storage_name = f"_{name}"

    def __get__(self, instance, owner):
        if instance is None:
            return self
        return instance.__dict__.get(self.storage_name)

    def __set__(self, instance, value):
        if not isinstance(value, str):
            raise TypeError(f"Expected str, got {type(value).__name__}")
        if not (self.min_len <= len(value) <= self.max_len):
            raise ValueError(f"Length {len(value)} must be between {self.min_len} and {self.max_len}")
        if self.pattern and not self.pattern.match(value):
            raise ValueError(f"Value '{value}' does not match pattern {self.pattern.pattern}")
        instance.__dict__[self.storage_name] = value
```

---

### Solution 7: Custom Lazy Property Descriptor
```python
class LazyProperty:
    def __init__(self, func):
        self.func = func
        self.name = func.__name__

    def __get__(self, instance, owner):
        if instance is None:
            return self
        value = self.func(instance)
        instance.__dict__[self.name] = value  # Cache result directly on instance
        return value
```

---

### Solution 8: Bounded Numerical Range Descriptor with WeakKeyDictionary
```python
import weakref

class BoundedNumber:
    def __init__(self, min_value: float, max_value: float):
        self.min_value = min_value
        self.max_value = max_value
        self._values = weakref.WeakKeyDictionary()

    def __get__(self, instance, owner):
        if instance is None:
            return self
        return self._values.get(instance, self.min_value)

    def __set__(self, instance, value: float):
        if not isinstance(value, (int, float)):
            raise TypeError("Value must be a numeric type")
        if not (self.min_value <= value <= self.max_value):
            raise ValueError(f"Value {value} out of bounds [{self.min_value}, {self.max_value}]")
        self._values[instance] = float(value)

    def __delete__(self, instance):
        if instance in self._values:
            del self._values[instance]
```

---

### Solution 9: Immutable Value Object via Dunder Metaprogramming
```python
class FrozenRecord:
    def __init__(self, **kwargs):
        for k, v in kwargs.items():
            super().__setattr__(k, v)
        super().__setattr__("_is_frozen", True)

    def __setattr__(self, key, value):
        if getattr(self, "_is_frozen", False):
            raise TypeError("Cannot modify immutable FrozenRecord")
        super().__setattr__(key, value)

    def __delattr__(self, key):
        if getattr(self, "_is_frozen", False):
            raise TypeError("Cannot delete attribute from immutable FrozenRecord")
        super().__delattr__(key)

    def __eq__(self, other) -> bool:
        if not isinstance(other, FrozenRecord):
            return False
        return self.__dict__ == other.__dict__

    def __hash__(self) -> int:
        items = tuple(sorted((k, v) for k, v in self.__dict__.items() if k != "_is_frozen"))
        return hash(items)

    def __repr__(self) -> str:
        attrs = ", ".join(f"{k}={v!r}" for k, v in self.__dict__.items() if k != "_is_frozen")
        return f"FrozenRecord({attrs})"
```

---

### Solution 10: Capstone Solution — Schema Engine with Transactions
```python
class ModelTransaction:
    def __init__(self, model_instance):
        self.instance = model_instance
        self._backup = {}

    def __enter__(self):
        self._backup = self.instance.__dict__.copy()
        return self.instance

    def __exit__(self, exc_type, exc_val, exc_tb):
        if exc_type is not None:
            self.instance.__dict__.clear()
            self.instance.__dict__.update(self._backup)
        return False

class Model:
    def __init_subclass__(cls, **kwargs):
        super().__init_subclass__(**kwargs)
        cls._fields = {}
        for key, value in cls.__dict__.items():
            if isinstance(value, Field):
                cls._fields[key] = value

    def __init__(self, **kwargs):
        for k, v in kwargs.items():
            setattr(self, k, v)

    def __iter__(self):
        for field_name in self._fields:
            yield field_name, getattr(self, field_name)

    def transaction(self):
        return ModelTransaction(self)
```
</details>
