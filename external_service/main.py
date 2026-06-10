import asyncio
import os
import random

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI(title="External Cadastre Emulator")

DELAY_MAX_SECONDS = int(os.getenv("DELAY_MAX_SECONDS", 60))


class DummyRequest(BaseModel):
    dummy: bool = True


@app.post("/result")
async def external_result(request: DummyRequest):
    # Эмулируем задержку от 0 до 60 секунд
    delay = random.uniform(0, DELAY_MAX_SECONDS)
    await asyncio.sleep(delay)
    result = random.choice([True, False])
    return {"result": result}
