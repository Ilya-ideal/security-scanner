from prometheus_client import Counter, Histogram, Gauge, Summary
from datetime import datetime

# Метрики для сканирований
scans_total = Counter('security_scanner_scans_total', 'Total number of file scans')
scan_duration = Histogram('security_scanner_scan_duration_seconds', 'Scan duration in seconds')
threats_found = Counter('security_scanner_threats_found_total', 'Total threats found', ['level'])
files_processed = Counter('security_scanner_files_processed_total', 'Total files processed')
active_scans = Gauge('security_scanner_active_scans', 'Number of currently active scans')

# Метрики для системы
memory_usage = Gauge('security_scanner_memory_usage_bytes', 'Memory usage in bytes')
cpu_usage = Gauge('security_scanner_cpu_usage_percent', 'CPU usage percentage')
api_requests = Counter('security_scanner_api_requests_total', 'Total API requests', ['endpoint', 'method'])

class MetricsCollector:
    def __init__(self):
        self.scan_history = []
    
    def record_scan(self, filename: str, duration: float, threats: dict, vulnerabilities_count: int):
        """Запись метрик сканирования"""
        scan_data = {
            'timestamp': datetime.utcnow().isoformat(),
            'filename': filename,
            'duration': duration,
            'threats': threats,
            'vulnerabilities_count': vulnerabilities_count
        }
        self.scan_history.append(scan_data)
        
        # Обновляем Prometheus метрики
        scans_total.inc()
        scan_duration.observe(duration)
        
        for level, count in threats.items():
            threats_found.labels(level=level).inc(count)
    
    def get_scan_history(self, limit: int = 100):
        """Получение истории сканирований"""
        return self.scan_history[-limit:]
    
    def get_scan_details(self, scan_id: str):
        """Получение деталей конкретного сканирования"""
        for scan in self.scan_history:
            # Здесь нужно связать с данными из базы или хранилища
            pass

metrics_collector = MetricsCollector()