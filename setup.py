from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

with open("requirements.txt", "r", encoding="utf-8") as fh:
    requirements = [line.strip() for line in fh.readlines() if line.strip() and not line.startswith("#")]

setup(
    name="sentinelaudit",
    version="0.1.0",
    author="Your Name",
    author_email="your.email@example.com",
    description="An AI-powered penetration testing assistant that runs active audits, analyzes results, and auto-generates compliance-grade reports.",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/yourusername/sentinelaudit",
    packages=find_packages(where="src"),
    package_dir={"": "src"},
    classifiers=[
        "Development Status :: 3 - Alpha",
        "Intended Audience :: Information Technology",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Topic :: Security",
    ],
    python_requires=">=3.8",
    install_requires=requirements,
    entry_points={
        "console_scripts": [
            "sentinelaudit=main:main",
            "sentinelaudit-cli=cli:main",
        ],
    },
)