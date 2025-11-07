"""
Database operations for SentinelAudit
"""
import sqlite3
import logging
from typing import Dict, List, Any
from datetime import datetime

logger = logging.getLogger(__name__)


class DatabaseManager:
    """Manage database operations for SentinelAudit"""
    
    def __init__(self, db_path: str = "data/findings.db"):
        self.db_path = db_path
    
    def insert_scan_record(self, target: str, scan_type: str, status: str, findings_count: int = 0) -> int:
        """Insert a new scan record and return its ID"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute("""
                INSERT INTO scans (target, scan_type, status, findings_count)
                VALUES (?, ?, ?, ?)
            """, (target, scan_type, status, findings_count))
            
            scan_id = cursor.lastrowid
            conn.commit()
            conn.close()
            
            logger.info(f"Inserted scan record with ID {scan_id}")
            return scan_id
            
        except Exception as e:
            logger.error(f"Error inserting scan record: {e}")
            return -1
    
    def update_scan_record(self, scan_id: int, status: str, findings_count: int = 0):
        """Update an existing scan record"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute("""
                UPDATE scans
                SET status = ?, findings_count = ?
                WHERE id = ?
            """, (status, findings_count, scan_id))
            
            conn.commit()
            conn.close()
            
            logger.info(f"Updated scan record with ID {scan_id}")
            
        except Exception as e:
            logger.error(f"Error updating scan record: {e}")
    
    def insert_finding(self, scan_id: int, host: str, port: int = None, protocol: str = None,
                      service: str = None, vulnerability: str = None, risk_rating: str = None,
                      description: str = None, remediation: str = None, raw_output: str = None,
                      scan_type: str = None):
        """Insert a finding into the database"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute("""
                INSERT INTO findings (
                    host, port, protocol, service, vulnerability,
                    risk_rating, description, remediation, raw_output, scan_type
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (host, port, protocol, service, vulnerability,
                  risk_rating, description, remediation, raw_output, scan_type))
            
            finding_id = cursor.lastrowid
            conn.commit()
            conn.close()
            
            logger.debug(f"Inserted finding with ID {finding_id}")
            return finding_id
            
        except Exception as e:
            logger.error(f"Error inserting finding: {e}")
            return -1
    
    def get_scan_history(self, limit: int = 10) -> List[Dict]:
        """Retrieve recent scan history"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute("""
                SELECT id, timestamp, target, scan_type, status, findings_count
                FROM scans
                ORDER BY timestamp DESC
                LIMIT ?
            """, (limit,))
            
            rows = cursor.fetchall()
            conn.close()
            
            scans = []
            for row in rows:
                scans.append({
                    'id': row[0],
                    'timestamp': row[1],
                    'target': row[2],
                    'scan_type': row[3],
                    'status': row[4],
                    'findings_count': row[5]
                })
            
            return scans
            
        except Exception as e:
            logger.error(f"Error retrieving scan history: {e}")
            return []
    
    def get_findings_by_scan(self, scan_id: int) -> List[Dict]:
        """Retrieve findings for a specific scan"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute("""
                SELECT 
                    id, timestamp, host, port, protocol, service, vulnerability,
                    risk_rating, description, remediation
                FROM findings
                WHERE scan_id = ?
                ORDER BY risk_rating DESC, host
            """, (scan_id,))
            
            rows = cursor.fetchall()
            conn.close()
            
            findings = []
            for row in rows:
                findings.append({
                    'id': row[0],
                    'timestamp': row[1],
                    'host': row[2],
                    'port': row[3],
                    'protocol': row[4],
                    'service': row[5],
                    'vulnerability': row[6],
                    'risk_rating': row[7],
                    'description': row[8],
                    'remediation': row[9]
                })
            
            return findings
            
        except Exception as e:
            logger.error(f"Error retrieving findings: {e}")
            return []