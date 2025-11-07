"""
Scanner module for SentinelAudit
Handles execution of security tools like Nmap and Nikto
"""
import subprocess
import logging
import xml.etree.ElementTree as ET
from typing import Dict, List, Optional

logger = logging.getLogger(__name__)


class Scanner:
    def __init__(self, config: Dict):
        self.config = config
        self.timeout = config.get('scanner', {}).get('timeout', 300)
    
    def run_nmap_scan(self, target: str, deep_scan: bool = False) -> Optional[str]:
        """Run Nmap scan on target"""
        try:
            nmap_args = self.config.get('scanner', {}).get('nmap_args', '-sV -sC')
            if deep_scan:
                nmap_args += ' -p-'
            
            cmd = f"nmap {nmap_args} {target} -oX -"
            logger.info(f"Running Nmap scan: {cmd}")
            
            result = subprocess.run(
                cmd.split(),
                capture_output=True,
                text=True,
                timeout=self.timeout
            )
            
            if result.returncode == 0:
                return result.stdout
            else:
                logger.error(f"Nmap scan failed: {result.stderr}")
                return None
                
        except subprocess.TimeoutExpired:
            logger.error(f"Nmap scan timed out after {self.timeout} seconds")
            return None
        except Exception as e:
            logger.error(f"Error running Nmap scan: {str(e)}")
            return None
    
    def run_nikto_scan(self, target: str) -> Optional[str]:
        """Run Nikto scan on target"""
        try:
            nikto_args = self.config.get('scanner', {}).get('nikto_args', '')
            cmd = f"nikto -h {target} {nikto_args}"
            logger.info(f"Running Nikto scan: {cmd}")
            
            result = subprocess.run(
                cmd.split(),
                capture_output=True,
                text=True,
                timeout=self.timeout
            )
            
            if result.returncode == 0:
                return result.stdout
            else:
                logger.error(f"Nikto scan failed: {result.stderr}")
                return None
                
        except subprocess.TimeoutExpired:
            logger.error(f"Nikto scan timed out after {self.timeout} seconds")
            return None
        except Exception as e:
            logger.error(f"Error running Nikto scan: {str(e)}")
            return None
    
    def parse_nmap_results(self, xml_output: str) -> List[Dict]:
        """Parse Nmap XML output into structured data"""
        try:
            root = ET.fromstring(xml_output)
            hosts = []
            
            for host in root.findall('host'):
                host_data = {
                    'ip': '',
                    'hostname': '',
                    'ports': [],
                    'os': ''
                }
                
                # Get IP address
                address_elem = host.find('address')
                if address_elem is not None:
                    host_data['ip'] = address_elem.get('addr', '')
                
                # Get hostname
                hostnames = host.find('hostnames')
                if hostnames is not None:
                    hostname_elem = hostnames.find('hostname')
                    if hostname_elem is not None:
                        host_data['hostname'] = hostname_elem.get('name', '')
                
                # Get ports
                ports = host.find('ports')
                if ports is not None:
                    for port in ports.findall('port'):
                        port_data = {
                            'port': port.get('portid', ''),
                            'protocol': port.get('protocol', ''),
                            'state': '',
                            'service': ''
                        }
                        
                        state_elem = port.find('state')
                        if state_elem is not None:
                            port_data['state'] = state_elem.get('state', '')
                        
                        service_elem = port.find('service')
                        if service_elem is not None:
                            port_data['service'] = service_elem.get('name', '')
                        
                        host_data['ports'].append(port_data)
                
                # Get OS information
                os_elem = host.find('os')
                if os_elem is not None:
                    os_match = os_elem.find('osmatch')
                    if os_match is not None:
                        host_data['os'] = os_match.get('name', '')
                
                hosts.append(host_data)
            
            return hosts
            
        except Exception as e:
            logger.error(f"Error parsing Nmap results: {str(e)}")
            return []