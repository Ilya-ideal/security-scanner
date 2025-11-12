from fastapi import APIRouter, HTTPException
from typing import List, Dict, Any
from datetime import datetime
import psutil
import os

from ..services.metrics import metrics_collector
from ..models.scan import ScanResult, ThreatLevel

router = APIRouter()

# Глобальное хранилище для деталей сканирований (в продакшене заменить на БД)
scan_details_store = {}

@router.get("/scans")
async def get_scan_history(limit: int = 50):
    """Получение истории сканирований"""
    history = metrics_collector.get_scan_history(limit)
    return {
        "total_scans": len(history),
        "scans": history
    }

@router.get("/scans/stats")
async def get_scan_statistics():
    """Получение статистики сканирований"""
    history = metrics_collector.get_scan_history(1000)
    
    total_scans = len(history)
    if total_scans == 0:
        return {
            "total_scans": 0,
            "total_threats": 0,
            "average_duration": 0,
            "threat_distribution": {},
            "last_scan": None
        }
    
    total_threats = sum(scan.get('vulnerabilities_count', 0) for scan in history)
    avg_duration = sum(scan.get('duration', 0) for scan in history) / total_scans
    
    threat_distribution = {}
    for scan in history:
        threats = scan.get('threats', {})
        for level, count in threats.items():
            threat_distribution[level] = threat_distribution.get(level, 0) + count
    
    return {
        "total_scans": total_scans,
        "total_threats": total_threats,
        "average_duration": round(avg_duration, 2),
        "threat_distribution": threat_distribution,
        "last_scan": history[-1].get('timestamp') if history else None
    }

@router.get("/scans/{filename}")
async def get_file_scan_history(filename: str):
    """Получение истории сканирований конкретного файла"""
    history = metrics_collector.get_scan_history(1000)
    file_scans = [scan for scan in history if scan.get('filename') == filename]
    
    return {
        "filename": filename,
        "total_scans": len(file_scans),
        "scans": file_scans
    }

@router.get("/scan/{scan_id}")
async def get_scan_details(scan_id: str):
    """Получение детальной информации о сканировании"""
    if scan_id not in scan_details_store:
        raise HTTPException(status_code=404, detail="Scan not found")
    
    return scan_details_store[scan_id]

@router.get("/system/metrics")
async def get_system_metrics():
    """Получение системных метрик"""
    process = psutil.Process(os.getpid())
    memory_info = process.memory_info()
    
    return {
        "memory_usage_mb": round(memory_info.rss / 1024 / 1024, 2),
        "memory_percent": round(process.memory_percent(), 2),
        "cpu_percent": round(process.cpu_percent(), 2),
        "active_threads": process.num_threads(),
        "open_files": len(process.open_files()),
        "system_metrics": {
            "total_memory_gb": round(psutil.virtual_memory().total / 1024 / 1024 / 1024, 2),
            "available_memory_gb": round(psutil.virtual_memory().available / 1024 / 1024 / 1024, 2),
            "cpu_cores": psutil.cpu_count(),
            "disk_usage_percent": psutil.disk_usage('/').percent
        }
    }

@router.get("/threats/summary")
async def get_threats_summary():
    """Сводка по угрозам за все время"""
    history = metrics_collector.get_scan_history(10000)  # Все доступные сканирования
    
    total_threats = 0
    threat_distribution = {}
    files_with_threats = set()
    
    for scan in history:
        threats = scan.get('threats', {})
        vulnerabilities_count = scan.get('vulnerabilities_count', 0)
        
        if vulnerabilities_count > 0:
            files_with_threats.add(scan.get('filename'))
        
        total_threats += vulnerabilities_count
        
        for level, count in threats.items():
            threat_distribution[level] = threat_distribution.get(level, 0) + count
    
    return {
        "total_files_scanned": len(history),
        "files_with_threats": len(files_with_threats),
        "total_threats_found": total_threats,
        "threat_distribution": threat_distribution,
        "threat_levels": {
            level.value: level for level in ThreatLevel
        }
    }

def save_scan_details(scan_result: ScanResult):
    """Сохранение деталей сканирования"""
    scan_details_store[scan_result.scan_id] = {
        "scan_id": scan_result.scan_id,
        "filename": scan_result.filename,
        "file_size": scan_result.file_size,
        "scan_date": scan_result.scan_date.isoformat(),
        "scan_duration": scan_result.scan_duration,
        "threats_found": scan_result.threats_found,
        "vulnerabilities": [
            {
                "id": vuln.id,
                "name": vuln.name,
                "description": vuln.description,
                "threat_level": vuln.threat_level,
                "file_path": vuln.file_path,
                "line_number": vuln.line_number,
                "code_snippet": vuln.code_snippet,
                "cwe_id": vuln.cwe_id,
                "cvss_score": vuln.cvss_score
            }
            for vuln in scan_result.vulnerabilities
        ],
        "threat_summary": scan_result.threat_summary,
        "status": scan_result.status
    }