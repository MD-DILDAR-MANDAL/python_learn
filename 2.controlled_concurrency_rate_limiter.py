import asyncio

active_requests = 0


async def fetch(url: str, sem: asyncio.Semaphore) -> str:
    global active_requests
    async with sem:
        active_requests += 1
        print(f"current link:{url} active concurrent :{active_requests}")
        assert active_requests <= 3, "concurrency limit exceeded!"
        await asyncio.sleep(0.2)
        active_requests -= 1
        return f"current link fetch {url}"


async def bounded_fetch_all(urls: list[str], max_concurrency: int = 3) -> list[str]:
    sem = asyncio.Semaphore(max_concurrency)
    task = [fetch(url, sem) for url in urls]
    return await asyncio.gather(*task)


if __name__ == "__main__":
    url_list = [
        "https://api.service-c.internal/health1",
        "https://api.service-a.internal/health2",
        "https://api.service-c.internal/health3",
        "https://api.service-a.internal/health4",
        "https://api.broken-service.internal/health5",
        "https://api.service-c.internal/health6",
        "https://api.service-a.internal/health7",
        "https://api.broken-service.internal/health8",
        "https://api.service-c.internal/health9",
        "https://api.service-a.internal/health10",
        "https://api.broken-service.internal/health11",
        "https://api.service-c.internal/health12",
        "https://api.service-a.internal/health13",
        "https://api.broken-service.internal/health14",
        "https://api.service-c.internal/health15",
        "https://api.service-a.internal/health16",
        "https://api.broken-service.internal/health17",
        "https://api.service-c.internal/health18",
        "https://api.service-a.internal/health19",
        "https://api.broken-service.internal/health20",
    ]
    results = asyncio.run(bounded_fetch_all(url_list))
