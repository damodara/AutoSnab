from typing import List, Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import QueryRecord


async def create_query_record(
    db: AsyncSession,
    cadastral_number: str,
    lat: float,
    lon: float,
    result: Optional[bool] = None,
    user_id: Optional[int] = None,
) -> QueryRecord:
    record = QueryRecord(
        cadastral_number=cadastral_number,
        latitude=lat,
        longitude=lon,
        result=result,
        user_id=user_id,
    )
    db.add(record)
    await db.commit()
    await db.refresh(record)
    return record


async def update_query_result(
    db: AsyncSession, record_id: int, result: bool
) -> QueryRecord:
    record = await db.get(QueryRecord, record_id)
    if record:
        record.result = result
        await db.commit()
        await db.refresh(record)
    return record


async def get_all_history(
    db: AsyncSession, user_id: Optional[int] = None
) -> List[QueryRecord]:
    query = select(QueryRecord)
    if user_id is not None:
        query = query.where(QueryRecord.user_id == user_id)
    query = query.order_by(QueryRecord.created_at.desc())
    result = await db.execute(query)
    return result.scalars().all()


async def get_history_by_cadastral(
    db: AsyncSession, cadastral_number: str, user_id: Optional[int] = None
) -> List[QueryRecord]:
    query = select(QueryRecord).where(QueryRecord.cadastral_number == cadastral_number)
    if user_id is not None:
        query = query.where(QueryRecord.user_id == user_id)
    query = query.order_by(QueryRecord.created_at.desc())
    result = await db.execute(query)
    return result.scalars().all()
