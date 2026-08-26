# Python Concurrency & Asynchronous Programming: 10 Coding Challenges

This workbook contains 10 progressive coding challenges covering:
*   asyncio basics & task orchestration (`create_task`, `gather`)
*   Concurrency control (`Semaphore`, `Queue`, timeouts, cancellation)
*   Bridging sync & async worlds (`asyncio.to_thread`, `run_in_executor`)
*   Multi-threading vs. Multi-processing (`concurrent.futures`)
*   Race conditions & synchronization (`threading.Lock`)
*   Hybrid I/O + CPU data pipelines

---

## Challenge 1: Concurrent Status Checker (`asyncio.gather`)

### Objective
Fetch health metrics from multiple external endpoints concurrently rather than sequentially, handling individual errors without failing the entire batch.

### Problem Statement
Write an async function `check_all_services(endpoints: list[str]) -> dict[str, str]` that:
1. Simulates pinging each endpoint with an async delay between 0.1 and 0.5 seconds.
2. If the URL contains "broken", simulate a connection failure by raising a `ConnectionError`.
3. Runs all checks concurrently using `asyncio.gather(..., return_exceptions=True)`.
4. Returns a dictionary mapping each URL to "UP", "DOWN: <error message>", or status.

### Solution

```python
import asyncio
import random

async def ping(url: str) -> str:
    # Simulate network latency
    await asyncio.sleep(random.uniform(0.1, 0.4))
    if "broken" in url:
        raise ConnectionError("Host unreachable")
    return "OK"

async def check_all_services(endpoints: list[str]) -> dict[str, str]:
    tasks = [ping(url) for url in endpoints]
    responses = await asyncio.gather(*tasks, return_exceptions=True)
    report = {}
    for url, resp in zip(endpoints, responses):
        if isinstance(resp, Exception):
            report[url] = f"DOWN: {resp}"
        else:
            report[url] = "UP"
    return report

# Verification
if __name__ == "__main__":
    urls = [
        "https://api.service-a.internal/health",
        "https://api.broken-service.internal/health",
        "https://api.service-c.internal/health",
    ]
    results = asyncio.run(check_all_services(urls))
    print(results)
```

**Key Concept:** `return_exceptions=True` prevents a single failing coroutine from aborting remaining concurrent tasks.

---

## Challenge 2: Controlled Concurrency Rate Limiter (`asyncio.Semaphore`)

### Objective
Prevent overwhelming downstream APIs by restricting the number of concurrent in-flight requests.

### Problem Statement
You have 20 URLs to download, but the target server throttles your IP if you exceed 3 concurrent requests. Write an async function `bounded_fetch_all(urls: list[str], max_concurrency: int = 3) -> list[str]` that:
1. Uses an `asyncio.Semaphore` to guarantee no more than `max_concurrency` tasks execute the download body simultaneously.
2. Tracks and logs the currently active worker count to prove the limit is never exceeded.

### Solution

```python
import asyncio

active_requests = 0

async def fetch_url(url: str, sem: asyncio.Semaphore) -> str:
    global active_requests
    async with sem:
        active_requests += 1
        print(f"Starting {url} (Active concurrent requests: {active_requests})")
        assert active_requests <= 3, "Concurrency limit exceeded!"
        await asyncio.sleep(0.2) # Simulating download
        active_requests -= 1
        return f"Content of {url}"

async def bounded_fetch_all(urls: list[str], max_concurrency: int = 3) -> list[str]:
    sem = asyncio.Semaphore(max_concurrency)
    tasks = [asyncio.create_task(fetch_url(u, sem)) for u in urls]
    return await asyncio.gather(*tasks)
```

**Key Concept:** `async with semaphore` automatically acquires and releases slots even if an exception occurs inside the block.

---

## Challenge 3: Timeout & Cancellation Cleanup (`asyncio.wait_for`)

### Objective
Enforce strict deadlines on external operations and clean up pending resources when tasks are cancelled.

### Problem Statement
Write a coroutine `fetch_with_sla(url: str, timeout_seconds: float)` that:
1. Calls a slow background task `download_heavy_data(url)`.
2. Cancels the task and raises a custom `ServiceTimeoutException` if it fails to finish within timeout seconds.
3. Ensures that any opened connection or buffer inside `download_heavy_data` executes its cleanup logic upon cancellation (`asyncio.CancelledError`).

### Solution

```python
import asyncio

class ServiceTimeoutException(Exception):
    pass

async def download_heavy_data(url: str) -> str:
    try:
        print(f"[Resource] Opening stream for {url}")
        await asyncio.sleep(2.0) # Simulates long payload transfer
        return "SUCCESS_DATA"
    except asyncio.CancelledError:
        print(f"[Resource] Cleaning up allocated stream for {url}")
        raise # Must re-raise to complete cancellation

async def fetch_with_sla(url: str, timeout_seconds: float) -> str:
    try:
        return await asyncio.wait_for(download_heavy_data(url), timeout=timeout_seconds)
    except asyncio.TimeoutError:
        raise ServiceTimeoutException(f"Request to {url} exceeded SLA of {timeout_seconds}s")
```

**Key Concept:** When `asyncio.wait_for` hits a timeout, it cancels the underlying task. Coroutines should use `try...finally` or catch `asyncio.CancelledError` to perform cleanup and re-raise.

---

## Challenge 4: Decoupled Producer-Consumer Pipeline (`asyncio.Queue`)

### Objective
Implement asynchronous buffering between fast data producers and slower downstream workers.

### Problem Statement
Build a data processing pipeline where:
1. `producer(queue: asyncio.Queue, id: int, item_count: int)` pushes items `{"producer": id, "item": i}` into the queue.
2. `consumer(queue: asyncio.Queue, id: int)` reads from the queue, processes each item with a delay, and calls `queue.task_done()`.
3. The main runner starts 2 producers and 3 consumers, waits for all items to be processed (`queue.join()`), and cleanly cancels idle consumer tasks.

### Solution

```python
import asyncio

async def producer(queue: asyncio.Queue, producer_id: int, item_count: int):
    for i in range(item_count):
        await asyncio.sleep(0.05)
        item = f"P{producer_id}-Item{i}"
        await queue.put(item)
        print(f"[Producer {producer_id}] Put: {item}")

async def consumer(queue: asyncio.Queue, consumer_id: int):
    while True:
        item = await queue.get()
        try:
            print(f"[Consumer {consumer_id}] Processing: {item}")
            await asyncio.sleep(0.1)
        finally:
            queue.task_done()

async def main():
    queue = asyncio.Queue(maxsize=10)
    consumers = [asyncio.create_task(consumer(queue, i)) for i in range(3)]
    producers = [asyncio.create_task(producer(queue, i, 5)) for i in range(2)]
    
    await asyncio.gather(*producers)
    await queue.join() # Blocks until all items are marked task_done()
    
    for c in consumers:
        c.cancel()
    await asyncio.gather(*consumers, return_exceptions=True)

if __name__ == "__main__":
    asyncio.run(main())
```

**Key Concept:** `queue.join()` waits until every `put()` item has a corresponding `task_done()`.

---

## Challenge 5: Offloading Blocking Synchronous I/O (`asyncio.to_thread`)

### Objective
Prevent legacy synchronous libraries (e.g., standard requests, sqlite3, or file writes) from freezing the asyncio event loop.

### Problem Statement
You are building an async microservice that needs to read a legacy configuration file and make a synchronous blocking HTTP call using `time.sleep`/standard blocking I/O. Write an async function `async_service_pipeline()` that:
1. Demonstrates that while a 1.0-second blocking sync function executes via `asyncio.to_thread()`, a separate lightweight async heartbeat task continues printing every 0.2 seconds without lag.

### Solution

```python
import asyncio
import time

def blocking_legacy_query(query_id: int) -> str:
    # Simulates blocking synchronous driver
    time.sleep(1.0)
    return f"Result for query {query_id}"

async def heartbeat():
    for _ in range(5):
        await asyncio.sleep(0.2)
        print("[Heartbeat] Event loop is responsive!")

async def async_service_pipeline():
    # Run the blocking operation in a background thread
    query_task = asyncio.create_task(asyncio.to_thread(blocking_legacy_query, 1))
    hb_task = asyncio.create_task(heartbeat())
    result, _ = await asyncio.gather(query_task, hb_task)
    print(f"[Done] {result}")

if __name__ == "__main__":
    asyncio.run(async_service_pipeline())
```

**Key Concept:** `asyncio.to_thread()` (Python 3.9+) dispatches the synchronous callable to a worker thread managed by the loop's default `ThreadPoolExecutor`.

---

## Challenge 6: Multi-Threaded I/O Batch Processing (`ThreadPoolExecutor`)

### Objective
Leverage `concurrent.futures.ThreadPoolExecutor` for synchronous multi-threaded network/disk operations where async syntax is unavailable.

### Problem Statement
Given a list of 10 simulated file paths:
1. Write a function `process_all_files(files: list[str], max_workers: int = 4) -> dict[str, int]` that reads file sizes using a thread pool.
2. Use `concurrent.futures.as_completed` to yield and aggregate results as soon as individual workers complete.

### Solution

```python
import time
import random
from concurrent.futures import ThreadPoolExecutor, as_completed

def read_and_count_words(file_path: str) -> tuple[str, int]:
    time.sleep(random.uniform(0.1, 0.3)) # Simulated file read latency
    if "corrupt" in file_path:
        raise IOError(f"Could not read {file_path}")
    return file_path, random.randint(100,500)

def process_all_files(files: list[str], max_workers: int = 4) -> dict[str, int]:
    results = {}
    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        future_to_file = {executor.submit(read_and_count_words, f): f for f in files}
        for future in as_completed(future_to_file):
            file_name = future_to_file[future]
            try:
                path, count = future.result()
                results[path] = count
            except Exception as exc:
                print(f"[Error] {file_name} generated an exception: {exc}")
                results[file_name] = -1
    return results
```

**Key Concept:** `as_completed` (futures) processes tasks out of order as they finish, minimizing overall pipeline latency.

---

## Challenge 7: Multi-Core CPU Parallelism (`ProcessPoolExecutor`)

### Objective
Bypass the Global Interpreter Lock (GIL) to execute heavy mathematical/cryptographic computations across multiple physical CPU cores.

### Problem Statement
1. Write a CPU-intensive function `calculate_factors(n: int) -> list[int]`.
2. Compare the execution time of computing factors for a batch of 8 large numbers using:
    * Sequential execution
    * `ThreadPoolExecutor` (max_workers = 4)
    * `ProcessPoolExecutor` (max_workers = 4)
3. Observe why `ProcessPoolExecutor` outperforms `ThreadPoolExecutor` for CPU-bound tasks in standard CPython.

### Solution

```python
import time
from concurrent.futures import ThreadPoolExecutor, ProcessPoolExecutor

def is_prime_heavy(n: int) -> bool:
    if n < 2: return False
    for i in range(2, int(n**0.5) + 1):
        if n % i == 0:
            return False
    return True

def count_primes_in_range(start_end: tuple[int, int]) -> int:
    start, end = start_end
    return sum(1 for i in range(start, end) if is_prime_heavy(i))

RANGES = [
    (10_000_000, 10_200_000),
    (10_200_000, 10_400_000),
    (10_400_000, 10_600_000),
    (10_600_000, 10_800_000),
]

if __name__ == "__main__":
    # 1. Sequential
    t0 = time.perf_counter()
    res_seq = [count_primes_in_range(r) for r in RANGES]
    t_seq = time.perf_counter() - t0
    print(f"Sequential Time: {t_seq:.2f}s")
    
    # 2. ThreadPool (Still blocked by GIL)
    t0 = time.perf_counter()
    with ThreadPoolExecutor(max_workers=4) as ex:
        res_thread = list(ex.map(count_primes_in_range, RANGES))
    t_thread = time.perf_counter() - t0
    print(f"ThreadPool Time: {t_thread:.2f}s (No speedup due to GIL)")
    
    # 3. ProcessPool (True multi-core parallelism)
    t0 = time.perf_counter()
    with ProcessPoolExecutor(max_workers=4) as ex:
        res_proc = list(ex.map(count_primes_in_range, RANGES))
    t_proc = time.perf_counter() - t0
    print(f"ProcessPool Time: {t_proc:.2f}s (True multi-core speedup)")
```

**Key Concept:** In CPython, threads share a single Python interpreter process and GIL, so CPU-bound threads do not run in true parallel. Separate OS processes spawned by `ProcessPoolExecutor` each have their own interpreter and GIL.

---

## Challenge 8: Identifying & Fixing Race Conditions (`threading.Lock`)

### Objective
Diagnose unsafe shared state access in multithreaded programs and synchronize mutations using mutual exclusion locks.

### Problem Statement
The following code manages a bank account balance across 10 concurrent customer deposit threads. Due to non-atomic `+=` operations in bytecode, the final balance is corrupted.
1. Run the code to observe the race condition.
2. Fix the `BankAccount` class using `threading.Lock` so the final balance is guaranteed to equal $10 * 100,000 = 1,000,000$.

### Solution

```python
import threading

class BankAccount:
    def __init__(self):
        self.balance = 0
        self._lock = threading.Lock()

    def deposit(self, amount: int):
        with self._lock:
            current = self.balance
            # In a real app, context switch can happen here
            self.balance = current + amount

def worker(account: BankAccount, iterations: int):
    for _ in range(iterations):
        account.deposit(1)

if __name__ == "__main__":
    account = BankAccount()
    threads = [threading.Thread(target=worker, args=(account, 100_000)) for _ in range(10)]
    for t in threads: t.start()
    for t in threads: t.join()
    print(f"Expected: 1,000,000 | Actual: {account.balance}")
```

**Key Concept:** `self.balance + amount` compiles to multiple bytecode instructions (`LOAD_FAST`, `BINARY_ADD`, `STORE_FAST`). Context switches between these instructions cause lost updates unless guarded by a Lock.

---

## Challenge 9: Asynchronous Generators & Streaming Data (`async for`)

### Objective
Stream continuous real-time data packets memory-efficiently using asynchronous generators.

### Problem Statement
Write an async generator `sensor_stream(sensor_id: str, count: int)` that yields temperature readings every 0.1s. Write a consumer function `monitor_sensors()` that reads from two sensor streams concurrently using an async iterator and triggers an alert if temperature exceeds 85.0°C.

### Solution

```python
import asyncio
import random

async def sensor_stream(sensor_id: str, count: int):
    for _ in range(count):
        await asyncio.sleep(0.05)
        temp = round(random.uniform(60.0, 95.0), 2)
        yield {"sensor": sensor_id, "temp": temp}

async def process_stream(stream):
    async for reading in stream:
        if reading["temp"] > 85.0:
            print(f"[ALERT] High Temp on {reading['sensor']}: {reading['temp']}°C")
        else:
            print(f"[OK] {reading['sensor']}: {reading['temp']}°C")

async def main():
    s1 = sensor_stream("Sensor-North", 5)
    s2 = sensor_stream("Sensor-South", 5)
    await asyncio.gather(process_stream(s1), process_stream(s2))

if __name__ == "__main__":
    asyncio.run(main())
```

**Key Concept:** `async def` with `yield` creates an async generator object consumed using `async for`, allowing non-blocking stream processing without buffering everything in memory.

---

## Challenge 10: Hybrid Architecture (Async I/O Fetch + Multi-Process Processing)

### Objective
Build a production architecture that uses asyncio for non-blocking network I/O and delegates heavy data transformations to a `ProcessPoolExecutor`.

### Problem Statement
1. Write an async function `download_raw_batch(batch_id: int) -> list[int]` that asynchronously simulates downloading raw data.
2. Write a synchronous CPU-heavy function `transform_and_hash(numbers: list[int]) -> int` that performs intensive calculations on the batch.
3. In `main()`, download 4 batches concurrently using asyncio, and immediately offload each downloaded batch to a shared `ProcessPoolExecutor` using `loop.run_in_executor()`.

### Solution

```python
import asyncio
import hashlib
from concurrent.futures import ProcessPoolExecutor

def heavy_transform(data: list[int]) -> str:
    # CPU bound: compute SHA-256 hash chains
    current = "".join(map(str, data)).encode()
    for _ in range(100_000):
        current = hashlib.sha256(current).digest()
    return current.hex()[:16]

async def download_data(batch_id: int) -> list[int]:
    print(f"[I/O] Starting download batch {batch_id}")
    await asyncio.sleep(0.3)
    print(f"[I/O] Finished download batch {batch_id}")
    return [batch_id * 1000 + i for i in range(1000)]

async def pipeline_worker(batch_id: int, pool: ProcessPoolExecutor) -> str:
    loop = asyncio.get_running_loop()
    # Step 1: Async I/O
    raw_data = await download_data(batch_id)
    # Step 2: Offload CPU to process pool without blocking event loop
    result = await loop.run_in_executor(pool, heavy_transform, raw_data)
    print(f"[CPU] Processed batch {batch_id} -> {result}")
    return result

async def process_pipeline():
    with ProcessPoolExecutor(max_workers=4) as pool:
        tasks = [pipeline_worker(i, pool) for i in range(4)]
        results = await asyncio.gather(*tasks)
        print("Final Results:", results)

if __name__ == "__main__":
    # Remember: ProcessPool needs main guard on Windows/macOS
    asyncio.run(process_pipeline())
```

**Key Concept:** This pattern combines the high-concurrency efficiency of asyncio for network calls with multi-core CPU scaling via `ProcessPoolExecutor`.

---

## Decision Matrix: When to Choose Which Tool

| Workload Type | Bottleneck | Recommended Tool | Why? |
| :--- | :--- | :--- | :--- |
| **High-concurrency Network / API I/O** | Network latency, idle sockets | `asyncio` (`httpx`, `aiofiles`) | Extremely lightweight; handles 10k+ concurrent connections in a single thread without OS thread overhead. |
