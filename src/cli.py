"""
Command-line interface for SentinelAudit
"""
import argparse
import sys
import yaml
import logging
from typing import Dict
from database import DatabaseManager

logger = logging.getLogger(__name__)


def load_config(config_path: str = "config.yaml") -> Dict:
    """Load configuration from YAML file"""
    try:
        with open(config_path, 'r') as f:
            return yaml.safe_load(f)
    except FileNotFoundError:
        logger.warning(f"Config file {config_path} not found, using defaults")
        return {}
    except Exception as e:
        logger.error(f"Error loading config: {e}")
        return {}

def show_scan_history(limit: int = 10):
    """Show scan history"""
    config = load_config()
    db_path = config.get('database', {}).get('path', 'data/findings.db')
    db_manager = DatabaseManager(db_path)
    
    scans = db_manager.get_scan_history(limit)
    
    if not scans:
        print("No scan history found.")
        return
    
    print(f"{'ID':<5} {'Timestamp':<20} {'Target':<20} {'Type':<10} {'Status':<10} {'Findings':<10}")
    print("-" * 80)
    
    for scan in scans:
        print(f"{scan['id']:<5} {scan['timestamp']:<20} {scan['target']:<20} {scan['scan_type']:<10} {scan['status']:<10} {scan['findings_count']:<10}")

def show_scan_details(scan_id: int):
    """Show details of a specific scan"""
    config = load_config()
    db_path = config.get('database', {}).get('path', 'data/findings.db')
    db_manager = DatabaseManager(db_path)
    
    findings = db_manager.get_findings_by_scan(scan_id)
    
    if not findings:
        print(f"No findings found for scan ID {scan_id}.")
        return
    
    print(f"\nFindings for scan ID {scan_id}:\n")
    print(f"{'ID':<5} {'Host':<15} {'Port':<6} {'Risk':<10} {'Vulnerability':<30}")
    print("-" * 70)
    
    for finding in findings:
        # Truncate long vulnerability names
        vuln = finding['vulnerability'][:27] + "..." if len(finding['vulnerability']) > 30 else finding['vulnerability']
        print(f"{finding['id']:<5} {finding['host']:<15} {finding['port'] or 'N/A':<6} {finding['risk_rating']:<10} {vuln:<30}")

def main():
    parser = argparse.ArgumentParser(
        description="SentinelAudit CLI: View scan history and details"
    )
    subparsers = parser.add_subparsers(dest="command", help="Available commands")
    
    # History command
    history_parser = subparsers.add_parser("history", help="Show scan history")
    history_parser.add_argument(
        "--limit",
        type=int,
        default=10,
        help="Number of recent scans to show (default: 10)"
    )
    
    # Details command
    details_parser = subparsers.add_parser("details", help="Show scan details")
    details_parser.add_argument(
        "scan_id",
        type=int,
        help="ID of the scan to show details for"
    )
    
    args = parser.parse_args()
    
    if args.command == "history":
        show_scan_history(args.limit)
    elif args.command == "details":
        show_scan_details(args.scan_id)
    else:
        parser.print_help()

if __name__ == "__main__":
    main()