import os
import hashlib
from typing import List, Dict, Any
from datetime import datetime
import aiofiles
import re
import magic

from app.models.scan import Vulnerability, ThreatLevel, ScanResult
from app.services.metrics import metrics_collector
from app.api.history import save_scan_details

class SecurityScanner:
    def __init__(self):
        self.security_patterns = self._load_security_patterns()
        self.mime = magic.Magic(mime=True)
        
    def _load_security_patterns(self) -> Dict[str, Dict[str, Any]]:
        """Загрузка паттернов безопасности для обнаружения угроз"""
        return {
            'sql_injection': {
                'patterns': [
                    r"select\s+\*",
                    r"union\s+select",
                    r"insert\s+into",
                    r"drop\s+table",
                    r"delete\s+from",
                    r"update\s+\w+\s+set",
                    r"or\s+'1'='1'",
                    r"'\s+or\s+''='"
                ],
                'level': ThreatLevel.HIGH,
                'name': 'SQL Injection',
                'description': 'Potential SQL injection vulnerability detected',
                'cwe_id': 'CWE-89'
            },
            'xss': {
                'patterns': [
                    r"<script>",
                    r"javascript:",
                    r"onerror=",
                    r"onload=",
                    r"onclick=",
                    r"onmouseover=",
                    r"alert\(",
                    r"document\.cookie",
                    r"window\.location"
                ],
                'level': ThreatLevel.HIGH,
                'name': 'XSS Vulnerability',
                'description': 'Potential Cross-Site Scripting vulnerability',
                'cwe_id': 'CWE-79'
            },
            'hardcoded_secrets': {
                'patterns': [
                    r"password\s*=\s*['\"][^'\"]+['\"]",
                    r"api_key\s*=\s*['\"][^'\"]+['\"]",
                    r"api_secret\s*=\s*['\"][^'\"]+['\"]",
                    r"secret\s*=\s*['\"][^'\"]+['\"]",
                    r"token\s*=\s*['\"][^'\"]+['\"]",
                    r"auth_key\s*=\s*['\"][^'\"]+['\"]",
                    r"private_key\s*=\s*['\"][^'\"]+['\"]"
                ],
                'level': ThreatLevel.MEDIUM,
                'name': 'Hardcoded Secret',
                'description': 'Potential hardcoded secret or credential found',
                'cwe_id': 'CWE-798'
            },
            'dangerous_functions': {
                'patterns': [
                    r"eval\s*\(",
                    r"exec\s*\(",
                    r"system\s*\(",
                    r"shell_exec\s*\(",
                    r"passthru\s*\(",
                    r"popen\s*\(",
                    r"proc_open\s*\(",
                    r"assert\s*\(",
                    r"preg_replace\s*\([^)]*\/e[^)]*\)"
                ],
                'level': ThreatLevel.HIGH,
                'name': 'Dangerous Function',
                'description': 'Potentially dangerous function call detected',
                'cwe_id': 'CWE-94'
            },
            'file_inclusion': {
                'patterns': [
                    r"include\s*\(\s*[\"']?\$",
                    r"require\s*\(\s*[\"']?\$",
                    r"include_once\s*\(\s*[\"']?\$",
                    r"require_once\s*\(\s*[\"']?\$"
                ],
                'level': ThreatLevel.HIGH,
                'name': 'File Inclusion',
                'description': 'Potential file inclusion vulnerability',
                'cwe_id': 'CWE-98'
            },
            'command_injection': {
                'patterns': [
                    r"\.\s*\\$",
                    r";\s*\\$",
                    r"\|\s*\\$",
                    r"&\s*\\$",
                    r"`[^`]*\\$[^`]*`"
                ],
                'level': ThreatLevel.CRITICAL,
                'name': 'Command Injection',
                'description': 'Potential command injection vulnerability',
                'cwe_id': 'CWE-78'
            },
            'information_disclosure': {
                'patterns': [
                    r"phpinfo\s*\(",
                    r"var_dump\s*\(",
                    r"print_r\s*\(",
                    r"display_errors\s*=\s*1",
                    r"error_reporting\s*\([^)]*E_ALL"
                ],
                'level': ThreatLevel.MEDIUM,
                'name': 'Information Disclosure',
                'description': 'Potential information disclosure vulnerability',
                'cwe_id': 'CWE-200'
            }
        }
    
    async def scan_file(self, file_path: str, original_filename: str) -> ScanResult:
        """Сканирование файла на угрозы"""
        start_time = datetime.now()
        scan_id = hashlib.md5(f"{original_filename}{start_time}".encode()).hexdigest()
        
        vulnerabilities = []
        
        try:
            # Анализ размера файла
            file_size = os.path.getsize(file_path)
            
            # Определение типа файла
            file_type = self.mime.from_file(file_path)
            
            # Чтение содержимого для анализа
            async with aiofiles.open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                content = await f.read()
            
            # Анализ на уязвимости
            vulnerabilities.extend(self._analyze_content(content, original_filename))
            
            # Дополнительные проверки для конкретных типов файлов
            vulnerabilities.extend(self._perform_file_specific_checks(content, original_filename, file_type))
            
            # Проверка на подозрительные конструкции
            vulnerabilities.extend(self._check_suspicious_patterns(content, original_filename))
            
        except Exception as e:
            # В случае ошибки создаем запись об ошибке
            vulnerability = Vulnerability(
                id="scan_error",
                name="Scan Error",
                description=f"Error during file scanning: {str(e)}",
                threat_level=ThreatLevel.INFO,
                file_path=original_filename
            )
            vulnerabilities.append(vulnerability)
        
        # Подсчет угроз по уровням
        threat_summary = self._summarize_threats(vulnerabilities)
        
        scan_duration_val = (datetime.now() - start_time).total_seconds()
        
        # Создаем результат сканирования
        scan_result = ScanResult(
            scan_id=scan_id,
            filename=original_filename,
            file_size=file_size,
            scan_date=start_time,
            scan_duration=scan_duration_val,
            threats_found=len([v for v in vulnerabilities if v.threat_level in [ThreatLevel.CRITICAL, ThreatLevel.HIGH, ThreatLevel.MEDIUM]]),
            vulnerabilities=vulnerabilities,
            threat_summary=threat_summary,
            status="completed"
        )
        
        # Записываем метрики
        metrics_collector.record_scan(
            filename=original_filename,
            duration=scan_duration_val,
            threats=threat_summary,
            vulnerabilities_count=len(vulnerabilities)
        )
        
        # Сохраняем детали сканирования
        save_scan_details(scan_result)
        
        return scan_result
    
    def _analyze_content(self, content: str, filename: str) -> List[Vulnerability]:
        """Анализ содержимого файла на уязвимости"""
        vulnerabilities = []
        lines = content.split('\n')
        
        for i, line in enumerate(lines, 1):
            line_processed = False
            
            for category, pattern_info in self.security_patterns.items():
                if line_processed:
                    break
                    
                for pattern in pattern_info['patterns']:
                    if re.search(pattern, line, re.IGNORECASE):
                        # Получаем контекст кода (3 строки вокруг)
                        start_line = max(0, i - 2)
                        end_line = min(len(lines), i + 2)
                        code_context = '\n'.join(lines[start_line:end_line])
                        
                        vuln = Vulnerability(
                            id=f"{category}_{i}_{hash(pattern)}",
                            name=pattern_info['name'],
                            description=pattern_info['description'],
                            threat_level=pattern_info['level'],
                            file_path=filename,
                            line_number=i,
                            code_snippet=code_context[:500],  # Ограничиваем длину
                            cwe_id=pattern_info.get('cwe_id'),
                            cvss_score=self._calculate_cvss_score(pattern_info['level'])
                        )
                        vulnerabilities.append(vuln)
                        line_processed = True
                        break
        
        return vulnerabilities
    
    def _perform_file_specific_checks(self, content: str, filename: str, file_type: str) -> List[Vulnerability]:
        """Дополнительные проверки для конкретных типов файлов"""
        vulnerabilities = []
        
        # Проверка для PHP файлов
        if file_type == 'text/x-php' or filename.endswith('.php'):
            php_vulns = self._check_php_specific(content, filename)
            vulnerabilities.extend(php_vulns)
        
        # Проверка для JavaScript файлов
        elif file_type == 'application/javascript' or filename.endswith('.js'):
            js_vulns = self._check_javascript_specific(content, filename)
            vulnerabilities.extend(js_vulns)
        
        # Проверка для Python файлов
        elif file_type == 'text/x-python' or filename.endswith('.py'):
            py_vulns = self._check_python_specific(content, filename)
            vulnerabilities.extend(py_vulns)
        
        # Проверка для конфигурационных файлов
        elif filename.endswith('.env') or filename.endswith('.config'):
            config_vulns = self._check_configuration_files(content, filename)
            vulnerabilities.extend(config_vulns)
        
        return vulnerabilities
    
    def _check_php_specific(self, content: str, filename: str) -> List[Vulnerability]:
        """PHP-специфичные проверки"""
        vulnerabilities = []
        lines = content.split('\n')
        
        for i, line in enumerate(lines, 1):
            # Проверка на нефильтрованные суперглобальные переменные
            if re.search(r'\$_(GET|POST|REQUEST|COOKIE)\[', line):
                if not re.search(r'htmlspecialchars|strip_tags|filter_var|mysqli_real_escape_string', line):
                    vuln = Vulnerability(
                        id=f"php_unsanitized_{i}",
                        name="Unsanitized User Input",
                        description="User input used without proper sanitization",
                        threat_level=ThreatLevel.HIGH,
                        file_path=filename,
                        line_number=i,
                        code_snippet=line.strip(),
                        cwe_id="CWE-20"
                    )
                    vulnerabilities.append(vuln)
        
        return vulnerabilities
    
    def _check_javascript_specific(self, content: str, filename: str) -> List[Vulnerability]:
        """JavaScript-специфичные проверки"""
        vulnerabilities = []
        lines = content.split('\n')
        
        for i, line in enumerate(lines, 1):
            # Проверка на innerHTML без санитизации
            if re.search(r'innerHTML\s*=', line):
                vuln = Vulnerability(
                    id=f"js_innerhtml_{i}",
                    name="Unsafe DOM Manipulation",
                    description="innerHTML used without proper sanitization",
                    threat_level=ThreatLevel.MEDIUM,
                    file_path=filename,
                    line_number=i,
                    code_snippet=line.strip(),
                    cwe_id="CWE-79"
                )
                vulnerabilities.append(vuln)
        
        return vulnerabilities
    
    def _check_python_specific(self, content: str, filename: str) -> List[Vulnerability]:
        """Python-специфичные проверки"""
        vulnerabilities = []
        lines = content.split('\n')
        
        for i, line in enumerate(lines, 1):
            # Проверка на небезопасные десериализации
            if re.search(r'pickle\.loads|yaml\.load', line):
                vuln = Vulnerability(
                    id=f"py_deserialization_{i}",
                    name="Unsafe Deserialization",
                    description="Potentially unsafe deserialization detected",
                    threat_level=ThreatLevel.HIGH,
                    file_path=filename,
                    line_number=i,
                    code_snippet=line.strip(),
                    cwe_id="CWE-502"
                )
                vulnerabilities.append(vuln)
        
        return vulnerabilities
    
    def _check_configuration_files(self, content: str, filename: str) -> List[Vulnerability]:
        """Проверки для конфигурационных файлов"""
        vulnerabilities = []
        lines = content.split('\n')
        
        for i, line in enumerate(lines, 1):
            # Проверка на открытые пароли в .env файлах
            if re.search(r'^(PASSWORD|SECRET|KEY|TOKEN)=[^\\s]+', line, re.IGNORECASE):
                vuln = Vulnerability(
                    id=f"config_exposed_secret_{i}",
                    name="Exposed Secret in Config",
                    description="Potential secret exposed in configuration file",
                    threat_level=ThreatLevel.CRITICAL,
                    file_path=filename,
                    line_number=i,
                    code_snippet=line.strip(),
                    cwe_id="CWE-798"
                )
                vulnerabilities.append(vuln)
        
        return vulnerabilities
    
    def _check_suspicious_patterns(self, content: str, filename: str) -> List[Vulnerability]:
        """Проверка на подозрительные паттерны"""
        vulnerabilities = []
        lines = content.split('\n')
        
        suspicious_patterns = [
            (r'base64_decode\(', 'Base64 Decoding', ThreatLevel.LOW, 'CWE-798'),
            (r'gzinflate\(', 'GZIP Inflation', ThreatLevel.LOW, 'CWE-798'),
            (r'str_rot13\(', 'ROT13 Encoding', ThreatLevel.LOW, 'CWE-798'),
            (r'@\w+', 'Error Suppression', ThreatLevel.LOW, 'CWE-398'),
        ]
        
        for i, line in enumerate(lines, 1):
            for pattern, name, level, cwe in suspicious_patterns:
                if re.search(pattern, line):
                    vuln = Vulnerability(
                        id=f"suspicious_{hash(pattern)}_{i}",
                        name=f"Suspicious Pattern: {name}",
                        description=f"Potentially suspicious pattern detected: {name}",
                        threat_level=level,
                        file_path=filename,
                        line_number=i,
                        code_snippet=line.strip(),
                        cwe_id=cwe
                    )
                    vulnerabilities.append(vuln)
                    break
        
        return vulnerabilities
    
    def _summarize_threats(self, vulnerabilities: List[Vulnerability]) -> Dict[ThreatLevel, int]:
        """Суммаризация угроз по уровням"""
        summary = {level: 0 for level in ThreatLevel}
        for vuln in vulnerabilities:
            summary[vuln.threat_level] += 1
        return summary
    
    def _calculate_cvss_score(self, threat_level: ThreatLevel) -> float:
        """Расчет CVSS score на основе уровня угрозы"""
        scores = {
            ThreatLevel.CRITICAL: 9.5,
            ThreatLevel.HIGH: 7.5,
            ThreatLevel.MEDIUM: 5.0,
            ThreatLevel.LOW: 3.0,
            ThreatLevel.INFO: 0.0
        }
        return scores.get(threat_level, 0.0)
    
    async def scan_project_directory(self, directory_path: str) -> Dict[str, Any]:
        """Сканирование всей директории проекта"""
        scan_results = []
        total_files = 0
        total_threats = 0
        
        for root, dirs, files in os.walk(directory_path):
            for file in files:
                file_path = os.path.join(root, file)
                
                # Пропускаем бинарные файлы и большие файлы
                if self._should_skip_file(file_path):
                    continue
                
                try:
                    result = await self.scan_file(file_path, file)
                    scan_results.append(result)
                    total_files += 1
                    total_threats += result.threats_found
                except Exception as e:
                    print(f"Error scanning {file_path}: {e}")
        
        # Суммируем статистику по угрозам
        threat_summary = {level: 0 for level in ThreatLevel}
        for result in scan_results:
            for level, count in result.threat_summary.items():
                threat_summary[level] += count
        
        return {
            "project_path": directory_path,
            "total_files_scanned": total_files,
            "total_threats_found": total_threats,
            "threat_summary": threat_summary,
            "scan_results": scan_results,
            "scan_date": datetime.now().isoformat()
        }
    
    def _should_skip_file(self, file_path: str) -> bool:
        """Проверка, нужно ли пропускать файл"""
        # Пропускаем бинарные файлы, изображения и большие файлы
        skip_extensions = {'.exe', '.dll', '.so', '.jpg', '.png', '.gif', '.pdf', '.zip'}
        file_ext = os.path.splitext(file_path)[1].lower()
        
        if file_ext in skip_extensions:
            return True
        
        # Пропускаем файлы больше 10MB
        try:
            if os.path.getsize(file_path) > 10 * 1024 * 1024:
                return True
        except:
            pass
        
        return False