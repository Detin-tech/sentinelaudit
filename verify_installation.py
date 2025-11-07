"""
Verification script for SentinelAudit installation
"""
import sys
import os
import importlib.util

def check_python_version():
    """Check if Python version is sufficient"""
    if sys.version_info < (3, 8):
        print("❌ Python 3.8+ is required")
        return False
    else:
        print("✅ Python version OK")
        return True

def check_required_files():
    """Check if required files exist"""
    required_files = [
        "src/main.py",
        "src/scanner.py",
        "src/analyzer.py",
        "src/reporter.py",
        "src/database.py",
        "src/cli.py",
        "requirements.txt",
        "config.example.yaml",
        "README.md",
        "LICENSE"
    ]
    
    missing_files = []
    for file in required_files:
        if not os.path.exists(file):
            missing_files.append(file)
    
    if missing_files:
        print(f"❌ Missing files: {missing_files}")
        return False
    else:
        print("✅ All required files present")
        return True

def check_dependencies():
    """Check if dependencies can be imported"""
    dependencies = [
        "yaml",
        "sqlite3",
        "logging",
        "argparse",
        "subprocess",
        "xml.etree.ElementTree",
        "langchain",
        "langchain.llms",
        "langchain.prompts",
        "langchain.chains",
        "markdown",
        "weasyprint"
    ]
    
    missing_deps = []
    for dep in dependencies:
        try:
            importlib.import_module(dep)
        except ImportError:
            missing_deps.append(dep)
    
    if missing_deps:
        print(f"❌ Missing dependencies: {missing_deps}")
        print("   Run 'pip install -r requirements.txt' to install dependencies")
        return False
    else:
        print("✅ All dependencies available")
        return True

def check_config():
    """Check if config file exists"""
    if os.path.exists("config.yaml"):
        print("✅ Configuration file present")
        return True
    elif os.path.exists("config.example.yaml"):
        print("⚠ Configuration file not found, but example provided")
        print("  Run 'cp config.example.yaml config.yaml' to create config file")
        return True
    else:
        print("❌ No configuration file found")
        return False

def main():
    """Main verification function"""
    print("=== SentinelAudit Installation Verification ===\n")
    
    checks = [
        check_python_version(),
        check_required_files(),
        check_dependencies(),
        check_config()
    ]
    
    if all(checks):
        print("\n🎉 All checks passed! SentinelAudit is ready to use.")
        print("\nTry running a scan with:")
        print("  python src/main.py scan 192.168.1.0/24")
        return 0
    else:
        print("\n❌ Some checks failed. Please resolve the issues above.")
        return 1

if __name__ == "__main__":
    sys.exit(main())