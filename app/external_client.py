import asyncio

import httpx

from app.config import settings


async def call_external_service() -> bool:
    async with httpx.AsyncClient(timeout=65.0) as client:
        try:
            response = await client.post(
                settings.EXTERNAL_SERVICE_URL, json={"dummy": True}
            )
            response.raise_for_status()
            data = response.json()
            return data.get("result", False)
        except httpx.TimeoutException:
            raise Exception("External service timeout")
