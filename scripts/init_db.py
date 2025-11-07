"""
Database initialization script for SentinelAudit
"""
import sqlite3
import os

def init_database(db_path: str = "data/findings.db"):
    """Initialize the SQLite database with required tables"""
    
    # Create data directory if it doesn't exist
    os.makedirs(os.path.dirname(db_path), exist_ok=True)
    
    # Connect to database
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # Create findings table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS findings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
            host TEXT NOT NULL,
            port INTEGER,
            protocol TEXT,
            service TEXT,
            vulnerability TEXT,
            risk_rating TEXT,
            description TEXT,
            remediation TEXT,
            raw_output TEXT,
            scan_type TEXT
        )
    """)
    
    # Create scans table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS scans (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
            target TEXT NOT NULL,
            scan_type TEXT,
            status TEXT,
            findings_count INTEGER DEFAULT 0
        )
    """)
    
    # Create index for faster queries
    cursor.execute("""
        CREATE INDEX IF NOT EXISTS idx_findings_host ON findings(host)
    """)
    
    cursor.execute("""
        CREATE INDEX IF NOT EXISTS idx_findings_risk ON findings(risk_rating)
    """)
    
    # Commit changes and close connection
    conn.commit()
    conn.close()
    
    print(f"Database initialized at {db_path}")

if __name__ == "__main__":
    init_database()