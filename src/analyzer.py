"""
Analyzer module for SentinelAudit
Processes scan results using LLM to identify vulnerabilities and generate insights
"""
import logging
from typing import Dict, List, Any
from langchain.llms import Ollama
from langchain.prompts import PromptTemplate
from langchain.chains import LLMChain

logger = logging.getLogger(__name__)


class Analyzer:
    def __init__(self, config: Dict):
        self.config = config
        self.llm_provider = config.get('llm', {}).get('provider', 'ollama')
        self.model = config.get('llm', {}).get('model', 'llama2')
        self.temperature = config.get('llm', {}).get('temperature', 0.7)
        
        # Initialize LLM
        if self.llm_provider == 'ollama':
            self.llm = Ollama(model=self.model, temperature=self.temperature)
        else:
            # For other providers like OpenAI, implement accordingly
            raise NotImplementedError(f"LLM provider {self.llm_provider} not implemented")
    
    def analyze_nmap_results(self, hosts: List[Dict]) -> List[Dict]:
        """Analyze Nmap results to identify potential vulnerabilities"""
        try:
            findings = []
            
            # Create prompt template for vulnerability analysis
            prompt_template = PromptTemplate(
                input_variables=["host_info"],
                template="""
                Analyze the following network scan results and identify potential security vulnerabilities.
                Provide a risk rating (CRITICAL/HIGH/MEDIUM/LOW/INFO) and remediation suggestions.
                
                Host Information:
                {host_info}
                
                Response format:
                - Vulnerability: [Brief description]
                - Risk Rating: [CRITICAL/HIGH/MEDIUM/LOW/INFO]
                - Description: [Detailed explanation]
                - Remediation: [How to fix]
                """
            )
            
            chain = LLMChain(llm=self.llm, prompt=prompt_template)
            
            for host in hosts:
                host_str = f"IP: {host.get('ip', 'N/A')}\n"
                host_str += f"Hostname: {host.get('hostname', 'N/A')}\n"
                host_str += f"OS: {host.get('os', 'N/A')}\n"
                host_str += "Ports:\n"
                
                for port in host.get('ports', []):
                    host_str += f"  - {port.get('port')}/{port.get('protocol')}: {port.get('service')} ({port.get('state')})\n"
                
                try:
                    response = chain.run(host_info=host_str)
                    findings.append({
                        'host': host.get('ip'),
                        'analysis': response.strip()
                    })
                except Exception as e:
                    logger.error(f"Error analyzing host {host.get('ip')}: {str(e)}")
                    findings.append({
                        'host': host.get('ip'),
                        'analysis': f"Error during analysis: {str(e)}"
                    })
            
            return findings
            
        except Exception as e:
            logger.error(f"Error in analyze_nmap_results: {str(e)}")
            return []
    
    def analyze_nikto_results(self, nikto_output: str) -> Dict[str, Any]:
        """Analyze Nikto scan results"""
        try:
            prompt_template = PromptTemplate(
                input_variables=["nikto_output"],
                template="""
                Analyze the following web server scan results from Nikto and summarize key findings.
                Group findings by risk level and provide remediation suggestions.
                
                Nikto Output:
                {nikto_output}
                
                Response format:
                - Critical Issues: [List]
                - High Issues: [List]
                - Medium Issues: [List]
                - Low Issues: [List]
                - Remediation Summary: [Key recommendations]
                """
            )
            
            chain = LLMChain(llm=self.llm, prompt=prompt_template)
            response = chain.run(nikto_output=nikto_output)
            
            return {
                'raw_output': nikto_output,
                'analysis': response.strip()
            }
            
        except Exception as e:
            logger.error(f"Error analyzing Nikto results: {str(e)}")
            return {
                'raw_output': nikto_output,
                'analysis': f"Error during analysis: {str(e)}"
            }