"""
Basic tests for SentinelAudit
"""
import unittest
from unittest.mock import patch, MagicMock
import sys
import os

# Add src directory to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'src')))

from scanner import Scanner
from analyzer import Analyzer
from reporter import Reporter


class TestScanner(unittest.TestCase):
    """Test Scanner functionality"""
    
    def setUp(self):
        self.config = {
            'scanner': {
                'timeout': 30,
                'nmap_args': '-sV',
                'nikto_args': '-Plugins "robots"'
            }
        }
        self.scanner = Scanner(self.config)
    
    @patch('scanner.subprocess.run')
    def test_run_nmap_scan_success(self, mock_run):
        """Test successful Nmap scan"""
        mock_result = MagicMock()
        mock_result.returncode = 0
        mock_result.stdout = '<host><address addr="127.0.0.1"/></host>'
        mock_run.return_value = mock_result
        
        result = self.scanner.run_nmap_scan('127.0.0.1')
        self.assertIsNotNone(result)
        mock_run.assert_called_once()
    
    def test_parse_nmap_results(self):
        """Test parsing Nmap XML output"""
        xml_output = '''
        <nmaprun>
            <host>
                <address addr="192.168.1.1" addrtype="ipv4"/>
                <ports>
                    <port protocol="tcp" portid="80">
                        <state state="open"/>
                        <service name="http"/>
                    </port>
                </ports>
            </host>
        </nmaprun>
        '''
        
        hosts = self.scanner.parse_nmap_results(xml_output)
        self.assertEqual(len(hosts), 1)
        self.assertEqual(hosts[0]['ip'], '192.168.1.1')
        self.assertEqual(len(hosts[0]['ports']), 1)
        self.assertEqual(hosts[0]['ports'][0]['port'], '80')


class TestAnalyzer(unittest.TestCase):
    """Test Analyzer functionality"""
    
    def setUp(self):
        self.config = {
            'llm': {
                'provider': 'ollama',
                'model': 'llama2',
                'temperature': 0.7
            }
        }
    
    @patch('analyzer.Ollama')
    def test_analyzer_initialization(self, mock_ollama):
        """Test Analyzer initialization"""
        analyzer = Analyzer(self.config)
        self.assertIsNotNone(analyzer)
        mock_ollama.assert_called_once_with(model='llama2', temperature=0.7)


class TestReporter(unittest.TestCase):
    """Test Reporter functionality"""
    
    def setUp(self):
        self.config = {
            'output': {
                'directory': './test_reports',
                'filename_prefix': 'test_'
            }
        }
        self.reporter = Reporter(self.config)
    
    def test_generate_markdown_report(self):
        """Test generating Markdown report"""
        nmap_findings = [{
            'host': '192.168.1.1',
            'analysis': '- Vulnerability: Open port\n- Risk Rating: MEDIUM\n- Description: Port 80 is open\n- Remediation: Close if not needed'
        }]
        
        nikto_analysis = {
            'analysis': '- Critical Issues: None\n- High Issues: None\n- Medium Issues: Web server disclosure\n- Low Issues: Directory listing enabled\n- Remediation Summary: Disable directory listing, configure server headers'
        }
        
        report = self.reporter.generate_markdown_report(
            nmap_findings, 
            nikto_analysis, 
            '192.168.1.0/24'
        )
        
        self.assertIn('# SentinelAudit Report', report)
        self.assertIn('192.168.1.0/24', report)
        self.assertIn('Open port', report)


if __name__ == '__main__':
    unittest.main()