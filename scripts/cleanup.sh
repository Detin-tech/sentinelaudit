#!/bin/bash

# Cleanup script for SentinelAudit

echo "Cleaning up SentinelAudit temporary files..."

# Remove temporary files
rm -rf reports/* 2>/dev/null
rm -rf data/*.db 2>/dev/null

# Remove Python cache files
find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
find . -type f -name "*.pyc" -delete 2>/dev/null || true
find . -type f -name "*.pyo" -delete 2>/dev/null || true
find . -type f -name "*.pyd" -delete 2>/dev/null || true
find . -type f -name "*.egg-info" -exec rm -rf {} + 2>/dev/null || true

# Remove test artifacts
rm -rf .pytest_cache 2>/dev/null || true
rm -rf .coverage 2>/dev/null || true
rm -rf htmlcov 2>/dev/null || true

# Remove build artifacts
rm -rf build 2>/dev/null || true
rm -rf dist 2>/dev/null || true

# Remove logs
git clean -fdX 2>&1 | grep -E '(Removing|clean)' || true

# Show disk space savings
echo "Cleanup completed!"
echo "Disk space usage:"
du -sh . 2>/dev/null | head -n1