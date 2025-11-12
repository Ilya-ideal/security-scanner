from pydantic import BaseModel
from typing import List, Optional, Dict, Any
from datetime import datetime
from enum import Enum

class ThreatLevel(str, Enum):
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"
    INFO = "info"

class Vulnerability(BaseModel):
    id: str
    name: str
    description: str
    threat_level: ThreatLevel
    file_path: str
    line_number: Optional[int] = None
    code_snippet: Optional[str] = None
    cwe_id: Optional[str] = None
    cvss_score: Optional[float] = None

class ScanResult(BaseModel):
    scan_id: str
    filename: str
    file_size: int
    scan_date: datetime
    scan_duration: float
    threats_found: int
    vulnerabilities: List[Vulnerability]
    threat_summary: Dict[ThreatLevel, int]
    status: str

class ScanRequest(BaseModel):
    filename: str
    auto_scan: bool = True

class ProjectScanSummary(BaseModel):
    total_files: int
    scanned_files: int
    total_threats: int
    threat_distribution: Dict[ThreatLevel, int]
    scan_duration: float
    last_scan: datetime