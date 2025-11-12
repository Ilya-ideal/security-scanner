import hashlib
from datetime import datetime

def generate_scan_id(filename: str) -> str:
    """Генерация уникального ID для сканирования"""
    timestamp = datetime.utcnow().isoformat()
    return hashlib.md5(f"{filename}{timestamp}".encode()).hexdigest()

def format_duration(seconds: float) -> str:
    """Форматирование длительности в читаемый вид"""
    if seconds < 1:
        return f"{seconds * 1000:.0f}ms"
    return f"{seconds:.2f}s"