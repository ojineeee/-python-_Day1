"""
asyncio + httpx 기반 비동기 데이터 수집기.
Open-Meteo / countries.dev / ip-api 3개 API를 asyncio.gather()로 동시에 수집한다.
"""

import asyncio

import httpx

WEATHER_URL = (
    "https://api.open-meteo.com/v1/forecast"
    "?latitude=37.5665&longitude=126.9780"
    "&hourly=temperature_2m,precipitation_probability"
    "&forecast_days=3&timezone=Asia/Seoul"
)
COUNTRY_URL = "https://countries.dev/alpha/KOR"
IP_URL = "http://ip-api.com/json/8.8.8.8"

API_URLS = {
    "weather": WEATHER_URL,
    "country": COUNTRY_URL,
    "ip": IP_URL,
}


async def fetch_json(client: httpx.AsyncClient, name: str, url: str):
    """단일 API를 호출해 (name, data, error) 튜플을 반환한다.
    네트워크/HTTP 오류는 여기서 흡수한다.
    """
    try:
        response = await client.get(url, timeout=10.0)
        response.raise_for_status()
        return name, response.json(), None
    except httpx.HTTPError as e:
        return name, None, str(e)


async def collect_all() -> dict:
    """3개 API를 asyncio.gather()로 동시 호출하여 {name: (data, error)} 딕셔너리를 반환한다."""
    async with httpx.AsyncClient() as client:
        tasks = [fetch_json(client, name, url) for name, url in API_URLS.items()]
        results = await asyncio.gather(*tasks)
    return {name: (data, error) for name, data, error in results}
