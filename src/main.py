#!/usr/bin/env python3
"""
SentinelAudit: An AI-powered penetration testing assistant
"""
import argparse
import sys
import yaml
import logging
import os
from typing import Dict

from scanner import Scanner
from analyzer import Analyzer
from reporter import Reporter
from database import DatabaseManager

# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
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


def main():
    parser = argparse.ArgumentParser(
        description="SentinelAudit: An AI-powered penetration testing assistant"
    )
    parser.add_argument(
        "command",
        choices=["scan"],
        help="Command to execute"
    )
    parser.add_argument(
        "target",
        help="Target IP range or host to scan (e.g., 192.168.1.0/24)"
    )
    parser.add_argument(
        "--deep",
        action="store_true",
        help="Run deep scan with additional tools"
    )
    parser.add_argument(
        "--config",
        default="config.yaml",
        help="Path to configuration file"
    )
    
    args = parser.parse_args()
    
    # Load configuration
    config = load_config(args.config)
    
    # Initialize database
    db_path = config.get('database', {}).get('path', 'data/findings.db')
    db_manager = DatabaseManager(db_path)
    
    if args.command == "scan":
        logger.info(f"Starting scan for {args.target}")
        
        # Insert initial scan record
        scan_type = "deep" if args.deep else "basic"
        scan_id = db_manager.insert_scan_record(args.target, scan_type, "running")
        
        # Initialize components
        scanner = Scanner(config)
        analyzer = Analyzer(config)
        reporter = Reporter(config)
        
        # Run Nmap scan
        logger.info("Running Nmap scan...")
        nmap_xml_output = scanner.run_nmap_scan(args.target, args.deep)
        
        if not nmap_xml_output:
            logger.error("Nmap scan failed, exiting")
            db_manager.update_scan_record(scan_id, "failed")
            sys.exit(1)
        
        # Parse Nmap results
        hosts = scanner.parse_nmap_results(nmap_xml_output)
        logger.info(f"Discovered {len(hosts)} hosts")
        
        # Analyze Nmap results with LLM
        logger.info("Analyzing Nmap results with LLM...")
        nmap_findings = analyzer.analyze_nmap_results(hosts)
        
        # Run Nikto scan on discovered web services
        logger.info("Running Nikto scan...")
        # For simplicity, we'll run Nikto on the target directly
        # In a more advanced implementation, we would identify web services from Nmap results
        nikto_output = scanner.run_nikto_scan(args.target)
        
        if nikto_output:
            # Analyze Nikto results with LLM
            logger.info("Analyzing Nikto results with LLM...")
            nikto_analysis = analyzer.analyze_nikto_results(nikto_output)
        else:
            logger.warning("Nikto scan failed or no web services found")
            nikto_analysis = {"analysis": "Nikto scan failed or no web services found"}
        
        # Update scan record with findings count
        findings_count = len(nmap_findings)
        db_manager.update_scan_record(scan_id, "completed", findings_count)
        
        # Generate report
        logger.info("Generating report...")
        markdown_report = reporter.generate_markdown_report(
            nmap_findings, 
            nikto_analysis, 
            args.target, 
            args.deep
        )
        
        # Save Markdown report
        md_filepath = reporter.save_markdown_report(markdown_report, args.target)
        if md_filepath:
            logger.info(f"Markdown report saved to {md_filepath}")
        
        # Generate PDF report
        pdf_filepath = reporter.generate_pdf_report(markdown_report, args.target)
        if pdf_filepath:
            logger.info(f"PDF report saved to {pdf_filepath}")
        
        logger.info("Scan completed successfully!")


if __name__ == "__main__":
    main()