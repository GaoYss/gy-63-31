from fastapi import APIRouter, HTTPException

from app.modules.admin.models import ResetRequest, StoreInfo, StoreStatus
from app.modules.admin.service import (
    get_store_info,
    get_store_status,
    reset_data,
    save_data,
    switch_store_type,
)

router = APIRouter()


@router.get("/status", response_model=StoreStatus)
def status() -> StoreStatus:
    return get_store_status()


@router.get("/info", response_model=StoreInfo)
def info() -> StoreInfo:
    return get_store_info()


@router.post("/reset", response_model=StoreStatus)
def reset(payload: ResetRequest) -> StoreStatus:
    try:
        return reset_data(payload)
    except FileNotFoundError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/save", response_model=StoreStatus)
def save() -> StoreStatus:
    return save_data()


@router.post("/switch", response_model=StoreInfo)
def switch(
    store_type: str,
    dataset: str | None = None,
    data_file: str | None = None,
) -> StoreInfo:
    if store_type not in ("memory", "json"):
        raise HTTPException(
            status_code=400,
            detail="Invalid store_type. Must be 'memory' or 'json'",
        )
    try:
        return switch_store_type(
            new_type=store_type, dataset=dataset, data_file=data_file
        )
    except FileNotFoundError as e:
        raise HTTPException(status_code=400, detail=str(e))
