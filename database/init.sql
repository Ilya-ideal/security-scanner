CREATE TABLE scans (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    filename VARCHAR(255) NOT NULL,
    file_size BIGINT,
    scan_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    scan_duration FLOAT,
    threats_found INTEGER DEFAULT 0,
    status VARCHAR(50) DEFAULT 'pending',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE vulnerabilities (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    scan_id UUID REFERENCES scans(id),
    name VARCHAR(255) NOT NULL,
    description TEXT,
    threat_level VARCHAR(20) NOT NULL,
    file_path VARCHAR(500),
    line_number INTEGER,
    code_snippet TEXT,
    cwe_id VARCHAR(20),
    cvss_score FLOAT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_scans_date ON scans(scan_date);
CREATE INDEX idx_vulnerabilities_scan ON vulnerabilities(scan_id);
CREATE INDEX idx_vulnerabilities_level ON vulnerabilities(threat_level);