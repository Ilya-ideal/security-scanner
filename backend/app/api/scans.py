from fastapi import APIRouter, HTTPException
from typing import List

from ..models.scan import ScanResult

router = APIRouter()

# In-memory storage for demo
scan_results = {}

@router.get("/", response_model=List[ScanResult])
async def get_scan_history():
    """Получение истории сканирований"""
    return list(scan_results.values())

@router.get("/{scan_id}", response_model=ScanResult)
async def get_scan_result(scan_id: str):
    """Получение результата конкретного сканирования"""
    if scan_id not in scan_results:
        raise HTTPException(status_code=404, detail="Scan not found")
    return scan_results[scan_id]