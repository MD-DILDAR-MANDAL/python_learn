import asyncio
import random


async def ping(url: str) -> str:
    await asyncio.sleep(random.uniform(0.1, 0.4))
    if "broken" in url:
        raise ConnectionError("Host unreachable")
    return "OK"


async def check_all_services(endpoints: list[str]) -> dict[str, str]:
    tasks = [ping(url) for url in endpoints]
    responses = await asyncio.gather(*tasks, return_exceptions=True)
    report = {}
    for url, res in zip(endpoints, responses):
        if isinstance(res, Exception):
            report[url] = f"DOWN: {res}"
        else:
            report[url] = "UP"

    return report


if __name__ == "__main__":
    urls_list = [
        "https://api.service-a.internal/health",
        "https://api.broken-service.internal/health",
        "https://api.service-c.internal/health",
    ]
    results = asyncio.run(check_all_services(urls_list))
    print(results)
