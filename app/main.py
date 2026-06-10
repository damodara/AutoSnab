from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.database import Base, engine
from app.routers import auth, ping, query

app = FastAPI(
    title="Cadastre Service",
    version="1.0",
    description="Service for handling cadastral queries with external service emulation",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


app.include_router(query.router)
app.include_router(ping.router)
app.include_router(auth.router)


@app.on_event("startup")
async def startup():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


@app.get("/", tags=["root"])
async def root():
    return {"message": "Cadastre service is running", "docs": "/docs", "version": "1.0"}
