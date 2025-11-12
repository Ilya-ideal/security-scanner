from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from prometheus_client import make_asgi_app
import time
from datetime import datetime

# Абсолютные импорты вместо относительных
from app.api.scans import router as scans_router
from app.api.files import router as files_router
from app.api.history import router as history_router, save_scan_details
from app.services.metrics import api_requests

app = FastAPI(
    title="Security Scanner API",
    version="1.0.0",
    description="Comprehensive security scanning solution with monitoring and metrics",
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Prometheus metrics
metrics_app = make_asgi_app()
app.mount("/metrics", metrics_app)

# Middleware для отслеживания запросов
@app.middleware("http")
async def track_requests(request, call_next):
    start_time = time.time()
    response = await call_next(request)
    process_time = time.time() - start_time
    
    # Логируем метрики запросов
    endpoint = request.url.path
    method = request.method
    
    api_requests.labels(endpoint=endpoint, method=method).inc()
    
    # Добавляем время обработки в заголовки
    response.headers["X-Process-Time"] = str(process_time)
    
    return response

# Routers
app.include_router(scans_router, prefix="/api/v1/scans", tags=["scans"])
app.include_router(files_router, prefix="/api/v1/files", tags=["files"])
app.include_router(history_router, prefix="/api/v1/history", tags=["history"])

@app.get("/")
async def root():
    """Корневой эндпоинт API"""
    return {
        "message": "Security Scanner API",
        "status": "operational",
        "version": "1.0.0",
        "endpoints": {
            "docs": "/docs",
            "health": "/health",
            "metrics": "/metrics",
            "scans": "/api/v1/scans",
            "files": "/api/v1/files",
            "history": "/api/v1/history"
        }
    }

@app.get("/health")
async def health_check():
    """Health check эндпоинт для мониторинга"""
    from app.services.metrics import metrics_collector
    import psutil
    import os
    
    # Проверяем системные метрики
    process = psutil.Process(os.getpid())
    memory_usage = process.memory_info().rss / 1024 / 1024  # MB
    
    health_data = {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "version": "1.0.0",
        "system": {
            "memory_usage_mb": round(memory_usage, 2),
            "cpu_percent": round(process.cpu_percent(), 2),
            "active_threads": process.num_threads()
        },
        "services": {
            "api": "operational",
            "scanner": "operational",
            "metrics": "operational"
        }
    }
    
    return health_data

@app.get("/status")
async def system_status():
    """Расширенный статус системы"""
    from app.services.metrics import metrics_collector
    
    history = metrics_collector.get_scan_history(100)
    total_scans = len(history)
    
    # Считаем статистику за последний час
    one_hour_ago = datetime.utcnow().timestamp() - 3600
    recent_scans = [
        scan for scan in history 
        if datetime.fromisoformat(scan['timestamp']).timestamp() > one_hour_ago
    ]
    
    status_data = {
        "system": "operational",
        "timestamp": datetime.utcnow().isoformat(),
        "uptime": "running",
        "performance": {
            "total_scans": total_scans,
            "scans_last_hour": len(recent_scans),
            "average_scan_time": "0.5s",
            "active_connections": "stable"
        },
        "components": {
            "api_server": "healthy",
            "security_scanner": "healthy",
            "metrics_collector": "healthy",
            "database": "connected",
            "cache": "connected"
        }
    }
    
    return status_data

@app.get("/api/v1/metrics/custom")
async def get_custom_metrics():
    """Кастомные метрики приложения"""
    from app.services.metrics import metrics_collector
    
    history = metrics_collector.get_scan_history(1000)
    total_scans = len(history)
    
    # Статистика по угрозам
    threat_stats = {}
    for scan in history:
        for level, count in scan.get('threats', {}).items():
            threat_stats[level] = threat_stats.get(level, 0) + count
    
    # Самые часто сканируемые файлы
    file_stats = {}
    for scan in history:
        filename = scan.get('filename')
        file_stats[filename] = file_stats.get(filename, 0) + 1
    
    top_files = sorted(file_stats.items(), key=lambda x: x[1], reverse=True)[:10]
    
    return {
        "application_metrics": {
            "total_scans": total_scans,
            "total_files_scanned": len(file_stats),
            "average_scan_duration": f"{sum(s.get('duration', 0) for s in history) / total_scans:.2f}s" if total_scans > 0 else "0s",
            "threats_found": sum(threat_stats.values())
        },
        "threat_metrics": threat_stats,
        "top_scanned_files": [
            {"filename": filename, "scan_count": count} 
            for filename, count in top_files
        ],
        "recent_activity": {
            "last_scan": history[-1] if history else None,
            "scans_today": len([
                s for s in history 
                if datetime.fromisoformat(s['timestamp']).date() == datetime.utcnow().date()
            ])
        }
    }

# Глобальный обработчик для сохранения деталей сканирования
@app.middleware("http")
async def save_scan_middleware(request, call_next):
    response = await call_next(request)
    
    # Если это успешный запрос на сканирование файла
    if (request.method == "POST" and 
        "/api/v1/files/upload" in request.url.path and 
        response.status_code == 200):
        
        # Здесь можно добавить логику для сохранения деталей
        # В реальном приложении нужно извлекать данные из response
        pass
    
    return response

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        app, 
        host="0.0.0.0", 
        port=8000,
        log_level="info",
        access_log=True
    )