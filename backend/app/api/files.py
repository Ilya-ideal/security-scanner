from fastapi import APIRouter, UploadFile, File, HTTPException
import os
import uuid
from datetime import datetime

from ..services.scanner import SecurityScanner
from ..models.scan import ScanResult

router = APIRouter()
scanner = SecurityScanner()

UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

@router.post("/upload", response_model=ScanResult)
async def upload_file(file: UploadFile = File(...)):
    """Загрузка файла для сканирования"""
    try:
        # Генерация уникального имени файла
        file_extension = file.filename.split('.')[-1] if '.' in file.filename else ''
        unique_filename = f"{uuid.uuid4()}.{file_extension}"
        file_path = os.path.join(UPLOAD_DIR, unique_filename)
        
        # Сохранение файла
        with open(file_path, "wb") as buffer:
            content = await file.read()
            buffer.write(content)
        
        # Сканирование файла
        scan_result = await scanner.scan_file(file_path, file.filename)
        
        # Очистка временного файла
        os.remove(file_path)
        
        return scan_result
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing file: {str(e)}")