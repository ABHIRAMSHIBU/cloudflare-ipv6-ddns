#!/usr/bin/env python3
"""Test runner script for IPv6 DDNS Bot."""

import sys
import subprocess
import os
from pathlib import Path

def run_command(cmd, description):
    """Run a command and return success status."""
    print(f"\n{'='*60}")
    print(f"Running: {description}")
    print(f"Command: {' '.join(cmd)}")
    print('='*60)
    
    try:
        result = subprocess.run(cmd, check=True, capture_output=False)
        print(f"✅ {description} - PASSED")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ {description} - FAILED (exit code: {e.returncode})")
        return False

def main():
    """Run all tests and checks."""
    print("IPv6 DDNS Bot - Test Runner")
    print("="*60)
    
    # Change to project directory
    project_dir = Path(__file__).parent
    os.chdir(project_dir)
    
    # Test commands
    tests = [
        (["python", "-m", "pytest", "tests/unit/", "-v"], "Unit Tests"),
        (["python", "-m", "pytest", "tests/integration/", "-v"], "Integration Tests"),
        (["python", "-m", "pytest", "tests/", "--cov=src", "--cov-report=term-missing"], "Coverage Report"),
    ]
    
    # Run tests
    passed = 0
    total = len(tests)
    
    for cmd, description in tests:
        if run_command(cmd, description):
            passed += 1
    
    # Summary
    print(f"\n{'='*60}")
    print(f"Test Summary: {passed}/{total} test suites passed")
    print('='*60)
    
    if passed == total:
        print("🎉 All tests passed!")
        return 0
    else:
        print("❌ Some tests failed!")
        return 1

if __name__ == "__main__":
    sys.exit(main())
