import asyncio
from typing import Optional

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app import crud, external_client, schemas
from app.database import get_db
from app.dependencies import get_current_user  # опционально

router = APIRouter(prefix="/query", tags=["query"])


@router.post("/", response_model=schemas.QueryResponse)
async def submit_query(
    query: schemas.QueryRequest,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db),
    current_user: Optional[dict] = Depends(
        get_current_user
    ),  # если авторизация включена
):
    # 1. Сохраняем запрос в БД с result = None
    user_id = current_user.get("user_id") if current_user else None
    record = await crud.create_query_record(
        db,
        query.cadastral_number,
        query.latitude,
        query.longitude,
        result=None,
        user_id=user_id,
    )

    try:
        result = await external_client.call_external_service()
    except Exception as e:
        result = False
    updated = await crud.update_query_result(db, record.id, result)
    return schemas.QueryResponse(result=result, request_id=updated.id)


@router.get("/history", response_model=list[schemas.HistoryRecord])
async def get_history(
    cadastral_number: Optional[str] = None,
    db: AsyncSession = Depends(get_db),
    current_user: Optional[dict] = Depends(get_current_user),
):
    user_id = current_user.get("user_id") if current_user else None
    if cadastral_number:
        records = await crud.get_history_by_cadastral(db, cadastral_number, user_id)
    else:
        records = await crud.get_all_history(db, user_id)
    return records
