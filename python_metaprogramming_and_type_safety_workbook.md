# Python Metaprogramming & Type Safety Workbook
## 10 Progressive Coding Challenges: TypeVar, Generics, Protocols, ParamSpec, Dataclasses, & Pydantic

---

## Core Mechanics Quick Reference

| Concept | Primary Construct | How It Works | Key Use Case |
| :--- | :--- | :--- | :--- |
| **Generics & Bounds** | `TypeVar("T", bound=Parent)`, `Generic[T]` | Parameterizes classes and functions with dynamic types while retaining strict type safety | Reusable data structures, repositories, pipelines |
| **Callable Signatures** | `ParamSpec("P")`, `Concatenate[Self, P]` | Preserves exact parameter arguments and keyword arguments across decorator wrappers | Type-safe decorators, middleware, logging wrappers |
| **Structural Subtyping** | `typing.Protocol`, `@runtime_checkable` | Defines static interfaces via duck-typing without explicit class inheritance | Plugin systems, decoupled third-party integrations |
| **Function Signatures** | `@typing.overload` | Defines multiple type signatures for a single function implementation | Polymorphic return types depending on argument values |
| **Type Narrowing** | `typing.TypeGuard[T]`, `typing.TypeIs[T]` | Instructs type checkers (`mypy`, `pyright`) that a boolean check guarantees a narrower type | Validating heterogeneous JSON or `Any` inputs |
| **Data Validation** | `pydantic.BaseModel`, `field_validator` | Enforces runtime parsing, coercion, and validation alongside static types | API request/response parsing, configuration loading |

---

## Challenge 1: Type-Preserving Retry Decorator with `ParamSpec`

### 🎯 Objective
Create a parameterized decorator that preserves the exact function signature, positional/keyword argument types, and return type using `typing.ParamSpec` and `typing.TypeVar`.

### 📝 Problem Description
Write a parameterized decorator `@retry(max_attempts: int = 3, delay: float = 0.1, exceptions: tuple[type[Exception], ...] = (Exception,))`:
1. Wraps synchronous callables and attempts execution up to `max_attempts` when caught exceptions occur.
2. Uses `ParamSpec` and `TypeVar` so static type checkers (`mypy`, `pyright`) do not erase parameter names or replace return types with `Any`.
3. Re-raises the last caught exception if attempts are exhausted.

### 💻 Starter Template
```python
import functools
import time
from typing import Callable, ParamSpec, TypeVar

P = ParamSpec("P")
R = TypeVar("R")

def retry(
    max_attempts: int = 3,
    delay: float = 0.05,
    exceptions: tuple[type[Exception], ...] = (Exception,)
) -> Callable[[Callable[P, R]], Callable[P, R]]:
    # TODO: Implement type-safe decorator using functools.wraps
    pass

@retry(max_attempts=3, delay=0.01, exceptions=(ValueError,))
def parse_int_strict(val: str, base: int = 10) -> int:
    """Parses string to integer with retry."""
    return int(val, base)

if __name__ == "__main__":
    result = parse_int_strict("42", base=10)
    print(f"Result: {result} (type={type(result).__name__})")
```

### 💡 Hint
The outer function returns a callable that takes `Callable[P, R]` and returns `Callable[P, R]`. The inner wrapper must accept `*args: P.args, **kwargs: P.kwargs -> R`.

---

## Challenge 2: Method Decorator with `Concatenate` and `Self` Injection

### 🎯 Objective
Use `typing.Concatenate` and `ParamSpec` to build a method decorator that safely inspects the host class instance without corrupting caller type hints.

### 📝 Problem Description
Build a method decorator `@require_role(role: str)` for class methods:
1. The host instance must possess an attribute `self.current_user_role: str`.
2. If `self.current_user_role != role`, raise `PermissionError(f"User requires {role} role")`.
3. Use `Concatenate` to express that the decorated function is a method taking `self` as its first parameter, while exposing only `P` to external callers.

### 💻 Starter Template
```python
import functools
from typing import Callable, Concatenate, ParamSpec, TypeVar

P = ParamSpec("P")
R = TypeVar("R")
SelfT = TypeVar("SelfT")

def require_role(role: str):
    # TODO: Implement decorator using Concatenate[SelfT, P]
    pass

class AdminService:
    def __init__(self, current_user_role: str):
        self.current_user_role = current_user_role

    @require_role("ADMIN")
    def delete_database(self, db_name: str, force: bool = False) -> str:
        return f"Database '{db_name}' deleted (force={force})."

if __name__ == "__main__":
    admin_client = AdminService(current_user_role="ADMIN")
    guest_client = AdminService(current_user_role="GUEST")

    print(admin_client.delete_database("production_db", force=True))
    try:
        guest_client.delete_database("test_db")
    except PermissionError as e:
        print("Blocked guest execution:", e)
```

### 💡 Hint
The inner decorator signature is `Callable[[Callable[Concatenate[SelfT, P], R]], Callable[Concatenate[SelfT, P], R]]`.

---

## Challenge 3: Structural Subtyping with `@runtime_checkable` `Protocol`

### 🎯 Objective
Decouple interfaces from concrete implementations using `typing.Protocol` with static checking and runtime `isinstance` verification.

### 📝 Problem Description
You are building an extensible serialization subsystem:
1. Define a `@runtime_checkable` `Protocol` named `Serializable`:
   - Must declare a method `serialize(self) -> dict[str, str | int | float]`.
   - Must declare a property or attribute `version: int`.
2. Define a separate pipeline function `export_to_json(item: Serializable) -> str`.
3. Create two independent classes (`UserDto` and `AuditLog`) that satisfy this protocol implicitly **without** inheriting from `Serializable`.
4. Validate that `isinstance(item, Serializable)` evaluates to `True`.

### 💻 Starter Template
```python
import json
from typing import Protocol, runtime_checkable

@runtime_checkable
class Serializable(Protocol):
    # TODO: Define required methods and properties
    pass

class UserDto:
    def __init__(self, username: str, user_id: int):
        self.username = username
        self.user_id = user_id
        self.version = 1

    def serialize(self) -> dict[str, str | int | float]:
        return {"username": self.username, "user_id": self.user_id}

def export_to_json(item: Serializable) -> str:
    if not isinstance(item, Serializable):
        raise TypeError(f"{type(item).__name__} does not conform to Serializable protocol")
    data = item.serialize()
    data["_v"] = item.version
    return json.dumps(data)

if __name__ == "__main__":
    user = UserDto("alice", 101)
    print("Exported JSON:", export_to_json(user))
    print("Runtime Check:", isinstance(user, Serializable))
```

### 💡 Hint
In a `Protocol` class body, declare methods with standard signatures and properties using `@property` without implementation bodies (`...`).

---

## Challenge 4: Generic In-Memory Repository with `TypeVar` and `Generic[T]`

### 🎯 Objective
Create a strongly typed abstract entity store using `typing.Generic` and bounded `TypeVar` that prevents mixing entity types.

### 📝 Problem Description
1. Create an abstract base entity `BaseEntity` with an `id: str` attribute.
2. Implement a `GenericRepository[T: BaseEntity]` (or `Generic[T]` where `T = TypeVar("T", bound=BaseEntity)`):
   - `add(entity: T) -> None`
   - `get_by_id(id: str) -> T | None`
   - `list_all() -> list[T]`
   - `filter(predicate: Callable[[T], bool]) -> list[T]`
3. Instantiating `GenericRepository[Customer]` must only store and return `Customer` instances with full IDE type hinting.

### 💻 Starter Template
```python
from dataclasses import dataclass
from typing import Callable, Generic, TypeVar

class BaseEntity:
    id: str

T = TypeVar("T", bound=BaseEntity)

class GenericRepository(Generic[T]):
    def __init__(self) -> None:
        self._storage: dict[str, T] = {}

    def add(self, entity: T) -> None:
        # TODO: Store entity by id
        pass

    def get_by_id(self, entity_id: str) -> T | None:
        # TODO: Retrieve entity by id
        pass

    def filter(self, predicate: Callable[[T], bool]) -> list[T]:
        # TODO: Return all entities matching predicate
        pass

@dataclass
class Customer(BaseEntity):
    id: str
    email: str
    tier: str

if __name__ == "__main__":
    repo: GenericRepository[Customer] = GenericRepository()
    repo.add(Customer(id="c_01", email="a@x.com", tier="gold"))
    repo.add(Customer(id="c_02", email="b@x.com", tier="silver"))

    gold_customers = repo.filter(lambda c: c.tier == "gold")
    print(f"Found {len(gold_customers)} gold customer(s): {gold_customers[0].email}")
```

### 💡 Hint
Subclass `Generic[T]` in your repository class definition. Type checkers will replace `T` with the concrete type provided during annotation.

---

## Challenge 5: Strict Polymorphic Signatures with `@typing.overload`

### 🎯 Objective
Use `@overload` signatures paired with `Literal` types to guarantee that the return type is statically inferred based on a parameter's literal value.

### 📝 Problem Description
Write a configuration loader function `load_config`:
- If `mode="raw"`, it returns `str`.
- If `mode="json"`, it returns `dict[str, object]`.
- If `mode="lines"`, it returns `list[str]`.
- Provide precise `@overload` declarations before the main function body so type checkers infer the correct return type without manual casting (`as dict`, etc.).

### 💻 Starter Template
```python
import json
from typing import Any, Literal, overload

# TODO: Add @overload signatures for 'raw', 'json', and 'lines'

def load_config(content: str, mode: Literal["raw", "json", "lines"] = "json") -> str | dict[str, Any] | list[str]:
    if mode == "raw":
        return content
    elif mode == "json":
        return json.loads(content)
    elif mode == "lines":
        return [line.strip() for line in content.strip().splitlines()]
    raise ValueError(f"Unknown mode: {mode}")

if __name__ == "__main__":
    sample_json = '{"port": 8080, "host": "127.0.0.1"}'
    
    cfg_dict = load_config(sample_json, mode="json")   # Inferred statically as dict[str, Any]
    cfg_raw = load_config(sample_json, mode="raw")      # Inferred statically as str
    
    print("Parsed JSON port:", cfg_dict.get("port"))
    print("Raw string length:", len(cfg_raw))
```

### 💡 Hint
Each `@overload` definition has the decorator `@overload`, the exact header signature, and `...` as its entire body. The actual implementation function follows without `@overload`.

---

## Challenge 6: Custom Type Narrowing with `TypeGuard`

### 🎯 Objective
Create a user-defined type guard function using `typing.TypeGuard` to safely narrow untyped dictionaries into strongly-typed mappings within conditional branches.

### 📝 Problem Description
You receive arbitrary JSON payloads `dict[str, object]`:
1. Define a `TypedDict` named `UserPayload` with fields `id: int`, `username: str`, and `is_active: bool`.
2. Implement a `TypeGuard` function `is_valid_user_payload(data: dict[str, object]) -> TypeGuard[UserPayload]` that verifies all required keys exist and match their expected types.
3. Demonstrate that within an `if is_valid_user_payload(data):` block, the data is treated as `UserPayload`.

### 💻 Starter Template
```python
from typing import Any, TypedDict, TypeGuard

class UserPayload(TypedDict):
    id: int
    username: str
    is_active: bool

def is_valid_user_payload(data: dict[str, Any]) -> TypeGuard[UserPayload]:
    # TODO: Implement runtime verification of keys and types
    pass

def process_raw_data(data: dict[str, Any]) -> str:
    if is_valid_user_payload(data):
        # Statically recognized as UserPayload here
        return f"User {data['username']} (ID: {data['id']}, Active: {data['is_active']})"
    return "Invalid payload structure"

if __name__ == "__main__":
    valid_raw = {"id": 1, "username": "dildar", "is_active": True}
    invalid_raw = {"id": "one", "username": 123}

    print("Valid:", process_raw_data(valid_raw))
    print("Invalid:", process_raw_data(invalid_raw))
```

### 💡 Hint
A `TypeGuard` function must return a boolean. Returning `True` informs the type checker that the argument matches the guarded type (`UserPayload`).

---

## Challenge 7: Production Dataclass with Slots, Immutability, and Post-Init Validation

### 🎯 Objective
Leverage modern Python dataclass mechanics (`slots=True`, `frozen=True`, `kw_only=True`, `field(default_factory=...)`) and `__post_init__` for rigid domain models.

### 📝 Problem Description
Construct an immutable domain model `ServerNode`:
- Fields:
  - `hostname: str`
  - `ip_address: str`
  - `port: int` (default = `8000`, must be in range `1..65535`)
  - `tags: tuple[str, ...]` (default = empty tuple, keyword-only)
  - `slug: str` (derived automatically in post-init as `f"{hostname}:{port}"`)
- Constraints:
  - `frozen=True`, `slots=True`, `kw_only=True`.
  - Validate that `hostname` is non-empty and `port` is valid inside `__post_init__`.

### 💻 Starter Template
```python
from dataclasses import dataclass, field

@dataclass(frozen=True, slots=True, kw_only=True)
class ServerNode:
    hostname: str
    ip_address: str
    port: int = 8000
    tags: tuple[str, ...] = field(default_factory=tuple)
    slug: str = field(init=False)

    def __post_init__(self) -> None:
        # TODO: Validate port/hostname and set slug on frozen instance using object.__setattr__
        pass

if __name__ == "__main__":
    node = ServerNode(hostname="primary.api", ip_address="192.168.1.50", port=9000, tags=("eu-west", "db"))
    print("Created node:", node)
    print("Computed slug:", node.slug)
```

### 💡 Hint
Because the dataclass is `frozen=True`, mutating `self.slug = ...` in `__post_init__` raises a `FrozenInstanceError`. Use `object.__setattr__(self, "slug", ...)` instead.

---

## Challenge 8: Dynamic Model Validation via Class Decorator & Type Annotations

### 🎯 Objective
Use runtime metaprogramming and `typing.get_type_hints()` inside a class decorator to validate runtime instance assignments against type annotations.

### 📝 Problem Description
Write a class decorator `@strict_types`:
1. Inspects all typed attributes defined on the class via `typing.get_type_hints(cls)`.
2. Intercepts the generated `__setattr__` or `__init__` method.
3. If any assigned attribute value does not match the annotated type at runtime, raise `TypeError(f"Attribute '{attr}' expects type {expected}, got {type(val)}")`.

### 💻 Starter Template
```python
import functools
from typing import Any, get_type_hints

def strict_types(cls: type) -> type:
    hints = get_type_hints(cls)
    original_init = cls.__init__

    @functools.wraps(original_init)
    def wrapped_init(self: Any, *args: Any, **kwargs: Any) -> None:
        # TODO: Execute original init and validate all annotated attribute types
        pass

    cls.__init__ = wrapped_init
    return cls

@strict_types
class InventoryItem:
    name: str
    quantity: int
    unit_price: float

    def __init__(self, name: str, quantity: int, unit_price: float):
        self.name = name
        self.quantity = quantity
        self.unit_price = unit_price

if __name__ == "__main__":
    item = InventoryItem("Mechanical Keyboard", 5, 129.99)
    print("Valid instance created:", item.name)

    try:
        invalid_item = InventoryItem("Mousepad", "TEN", 19.99)  # quantity is str instead of int
    except TypeError as e:
        print("Caught type mismatch at runtime:", e)
```

### 💡 Hint
Iterate through `hints.items()` inside `wrapped_init` after calling `original_init(self, *args, **kwargs)` and verify `isinstance(getattr(self, attr), expected_type)`.

---

## Challenge 9: Pydantic v2 Model with Field and Model Validators

### 🎯 Objective
Implement schema modeling, custom validators, and cross-field normalization using modern Pydantic v2 patterns (`field_validator`, `model_validator`).

### 📝 Problem Description
Build a Pydantic v2 `DatabaseConfig` model:
- `host: str` (must not contain scheme prefixes like `http://`)
- `port: int` (must be between `1024` and `65535`)
- `username: str`
- `password: str` (minimum 8 characters)
- `db_name: str`
- `connection_uri: str` (derived computed field / model-level validator: `f"postgresql://{username}:{password}@{host}:{port}/{db_name}"`)
- Implement a `@field_validator('host')` to strip whitespace and forbid `://`.
- Implement a `@model_validator(mode='after')` to verify that `username != password`.

### 💻 Starter Template
```python
from pydantic import BaseModel, Field, field_validator, model_validator

class DatabaseConfig(BaseModel):
    host: str
    port: int = Field(default=5432, ge=1024, le=65535)
    username: str = Field(min_length=3)
    password: str = Field(min_length=8)
    db_name: str

    @field_validator("host")
    @classmethod
    def validate_host(cls, v: str) -> str:
        # TODO: Strip whitespace and reject URLs containing ://
        pass

    @model_validator(mode="after")
    def check_credentials_different(self) -> "DatabaseConfig":
        # TODO: Ensure username != password
        pass

    @property
    def connection_uri(self) -> str:
        return f"postgresql://{self.username}:***@{self.host}:{self.port}/{self.db_name}"

if __name__ == "__main__":
    cfg = DatabaseConfig(
        host="  db.internal.network ",
        port=5432,
        username="dbadmin",
        password="super_secure_password",
        db_name="analytics"
    )
    print("Parsed Host:", repr(cfg.host))
    print("Safe URI:", cfg.connection_uri)
```

### 💡 Hint
In Pydantic v2, `@field_validator` takes `@classmethod`. For `@model_validator(mode='after')`, `self` is the initialized model instance; return `self`.

---

## Challenge 10: Capstone Project — Type-Safe CQRS Command Dispatcher

### 🎯 Objective
Combine `Protocol`, bounded `TypeVar`, `Generic`, and strict typing to construct a decoupled Command Query Responsibility Segregation (CQRS) mediator/dispatcher.

### 📝 Problem Description
Design a type-safe Command Bus:
1. `Command[R]`: Base generic command carrying a phantom return type `R`.
2. `CommandHandler[C, R](Protocol)`: A protocol defining `handle(self, command: C) -> R`.
3. `CommandBus`:
   - `register(command_type: type[C], handler: CommandHandler[C, R]) -> None`
   - `dispatch(command: Command[R]) -> R`
4. The dispatcher must route incoming commands to their registered handler while preserving the exact static return type `R` returned by that command.

### 💻 Starter Template
```python
from typing import Any, Callable, Generic, Protocol, TypeVar

R = TypeVar("R", covariant=True)
R_out = TypeVar("R_out")

class Command(Generic[R]):
    pass

C = TypeVar("C", bound=Command[Any])

class CommandHandler(Protocol[C, R]):
    def handle(self, command: C) -> R:
        ...

class CommandBus:
    def __init__(self) -> None:
        self._handlers: dict[type[Command[Any]], CommandHandler[Any, Any]] = {}

    def register(self, command_type: type[C], handler: CommandHandler[C, R_out]) -> None:
        # TODO: Store handler mapped to command type
        pass

    def dispatch(self, command: Command[R_out]) -> R_out:
        # TODO: Look up handler, execute, and return result
        pass

# Domain Commands
class CreateUserCommand(Command[int]):  # Returns user_id (int)
    def __init__(self, username: str, email: str):
        self.username = username
        self.email = email

class UserCreationHandler:
    def handle(self, command: CreateUserCommand) -> int:
        print(f"Creating user {command.username}...")
        return 42

if __name__ == "__main__":
    bus = CommandBus()
    bus.register(CreateUserCommand, UserCreationHandler())

    cmd = CreateUserCommand("johndoe", "john@example.com")
    new_id: int = bus.dispatch(cmd)
    print(f"Dispatched command successfully! Generated ID: {new_id}")
```

---

## 📖 Complete Reference Solutions & Explanations

<details>
<summary><strong>Click to expand Solutions for Challenges 1 to 10</strong></summary>

### Solution 1: Parameterized Retry Decorator with `ParamSpec`
```python
import functools
import time
from typing import Callable, ParamSpec, TypeVar

P = ParamSpec("P")
R = TypeVar("R")

def retry(
    max_attempts: int = 3,
    delay: float = 0.05,
    exceptions: tuple[type[Exception], ...] = (Exception,)
) -> Callable[[Callable[P, R]], Callable[P, R]]:
    def decorator(func: Callable[P, R]) -> Callable[P, R]:
        @functools.wraps(func)
        def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
            last_err: Exception | None = None
            for attempt in range(1, max_attempts + 1):
                try:
                    return func(*args, **kwargs)
                except exceptions as e:
                    last_err = e
                    if attempt < max_attempts:
                        time.sleep(delay)
            if last_err is not None:
                raise last_err
            raise RuntimeError("Exhausted retries without exception")
        return wrapper
    return decorator
```

---

### Solution 2: Method Decorator with `Concatenate`
```python
import functools
from typing import Any, Callable, Concatenate, ParamSpec, TypeVar

P = ParamSpec("P")
R = TypeVar("R")
SelfT = TypeVar("SelfT")

def require_role(role: str) -> Callable[[Callable[Concatenate[SelfT, P], R]], Callable[Concatenate[SelfT, P], R]]:
    def decorator(func: Callable[Concatenate[SelfT, P], R]) -> Callable[Concatenate[SelfT, P], R]:
        @functools.wraps(func)
        def wrapper(self: SelfT, *args: P.args, **kwargs: P.kwargs) -> R:
            user_role = getattr(self, "current_user_role", None)
            if user_role != role:
                raise PermissionError(f"Access denied: requires role '{role}', current role is '{user_role}'")
            return func(self, *args, **kwargs)
        return wrapper
    return decorator
```

---

### Solution 3: Structural Subtyping with `Protocol`
```python
import json
from typing import Any, Protocol, runtime_checkable

@runtime_checkable
class Serializable(Protocol):
    version: int

    def serialize(self) -> dict[str, Any]:
        ...

class UserDto:
    def __init__(self, username: str, user_id: int):
        self.username = username
        self.user_id = user_id
        self.version = 1

    def serialize(self) -> dict[str, Any]:
        return {"username": self.username, "user_id": self.user_id}

def export_to_json(item: Serializable) -> str:
    if not isinstance(item, Serializable):
        raise TypeError(f"{type(item).__name__} does not conform to Serializable protocol")
    data = item.serialize()
    data["_v"] = item.version
    return json.dumps(data)
```

---

### Solution 4: Generic Repository with `Generic[T]`
```python
from dataclasses import dataclass
from typing import Callable, Generic, TypeVar

class BaseEntity:
    id: str

T = TypeVar("T", bound=BaseEntity)

class GenericRepository(Generic[T]):
    def __init__(self) -> None:
        self._storage: dict[str, T] = {}

    def add(self, entity: T) -> None:
        self._storage[entity.id] = entity

    def get_by_id(self, entity_id: str) -> T | None:
        return self._storage.get(entity_id)

    def list_all(self) -> list[T]:
        return list(self._storage.values())

    def filter(self, predicate: Callable[[T], bool]) -> list[T]:
        return [entity for entity in self._storage.values() if predicate(entity)]
```

---

### Solution 5: Polymorphic Overloading with `@overload`
```python
import json
from typing import Any, Literal, overload

@overload
def load_config(content: str, mode: Literal["raw"]) -> str: ...

@overload
def load_config(content: str, mode: Literal["json"] = "json") -> dict[str, Any]: ...

@overload
def load_config(content: str, mode: Literal["lines"]) -> list[str]: ...

def load_config(content: str, mode: Literal["raw", "json", "lines"] = "json") -> str | dict[str, Any] | list[str]:
    if mode == "raw":
        return content
    elif mode == "json":
        return json.loads(content)
    elif mode == "lines":
        return [line.strip() for line in content.strip().splitlines()]
    raise ValueError(f"Unknown mode: {mode}")
```

---

### Solution 6: Custom Type Narrowing with `TypeGuard`
```python
from typing import Any, TypedDict, TypeGuard

class UserPayload(TypedDict):
    id: int
    username: str
    is_active: bool

def is_valid_user_payload(data: dict[str, Any]) -> TypeGuard[UserPayload]:
    return (
        isinstance(data, dict)
        and "id" in data
        and isinstance(data["id"], int)
        and "username" in data
        and isinstance(data["username"], str)
        and "is_active" in data
        and isinstance(data["is_active"], bool)
    )
```

---

### Solution 7: Production Dataclass with Frozen Slots
```python
from dataclasses import dataclass, field

@dataclass(frozen=True, slots=True, kw_only=True)
class ServerNode:
    hostname: str
    ip_address: str
    port: int = 8000
    tags: tuple[str, ...] = field(default_factory=tuple)
    slug: str = field(init=False)

    def __post_init__(self) -> None:
        if not self.hostname.strip():
            raise ValueError("Hostname cannot be empty")
        if not (1 <= self.port <= 65535):
            raise ValueError(f"Port must be between 1 and 65535 (got {self.port})")
        
        computed_slug = f"{self.hostname.lower()}:{self.port}"
        object.__setattr__(self, "slug", computed_slug)
```

---

### Solution 8: Dynamic Type Validation Decorator
```python
import functools
from typing import Any, get_type_hints

def strict_types(cls: type) -> type:
    hints = get_type_hints(cls)
    original_init = cls.__init__

    @functools.wraps(original_init)
    def wrapped_init(self: Any, *args: Any, **kwargs: Any) -> None:
        original_init(self, *args, **kwargs)
        for attr, expected_type in hints.items():
            if hasattr(self, attr):
                val = getattr(self, attr)
                if not isinstance(val, expected_type):
                    raise TypeError(
                        f"Attribute '{attr}' expects type '{expected_type.__name__}', got '{type(val).__name__}'"
                    )

    cls.__init__ = wrapped_init
    return cls
```

---

### Solution 9: Pydantic v2 Validator Configuration
```python
from pydantic import BaseModel, Field, field_validator, model_validator

class DatabaseConfig(BaseModel):
    host: str
    port: int = Field(default=5432, ge=1024, le=65535)
    username: str = Field(min_length=3)
    password: str = Field(min_length=8)
    db_name: str

    @field_validator("host")
    @classmethod
    def validate_host(cls, v: str) -> str:
        clean = v.strip()
        if "://" in clean:
            raise ValueError("Host must not contain scheme/protocols (e.g., 'http://')")
        return clean

    @model_validator(mode="after")
    def check_credentials_different(self) -> "DatabaseConfig":
        if self.username == self.password:
            raise ValueError("Password cannot match username")
        return self

    @property
    def connection_uri(self) -> str:
        return f"postgresql://{self.username}:***@{self.host}:{self.port}/{self.db_name}"
```

---

### Solution 10: Capstone Solution — Type-Safe Command Dispatcher
```python
from typing import Any, Generic, Protocol, TypeVar

R = TypeVar("R", covariant=True)
R_out = TypeVar("R_out")

class Command(Generic[R]):
    pass

C = TypeVar("C", bound=Command[Any])

class CommandHandler(Protocol[C, R]):
    def handle(self, command: C) -> R:
        ...

class CommandBus:
    def __init__(self) -> None:
        self._handlers: dict[type[Command[Any]], CommandHandler[Any, Any]] = {}

    def register(self, command_type: type[C], handler: CommandHandler[C, R_out]) -> None:
        self._handlers[command_type] = handler

    def dispatch(self, command: Command[R_out]) -> R_out:
        cmd_type = type(command)
        if cmd_type not in self._handlers:
            raise KeyError(f"No handler registered for command: {cmd_type.__name__}")
        handler = self._handlers[cmd_type]
        return handler.handle(command)
```
</details>
