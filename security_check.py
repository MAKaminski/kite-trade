#!/usr/bin/env python3
"""
Security Check Script for Polygon Trading System
Scans for potential security issues and credential exposures
"""

import os
import re
import glob
from pathlib import Path

def scan_for_hardcoded_credentials():
    """Scan for hardcoded API keys, passwords, etc."""
    print("🔍 Scanning for hardcoded credentials...")
    
    # Patterns to look for
    patterns = [
        r'API_KEY\s*=\s*[\'"][^\'"]+[\'"]',  # API_KEY = "value"
        r'PASSWORD\s*=\s*[\'"][^\'"]+[\'"]',  # PASSWORD = "value"
        r'TOKEN\s*=\s*[\'"][^\'"]+[\'"]',     # TOKEN = "value"
        r'SECRET\s*=\s*[\'"][^\'"]+[\'"]',    # SECRET = "value"
        r'KEY\s*=\s*[\'"][^\'"]+[\'"]',       # KEY = "value"
    ]
    
    issues_found = []
    
    # Scan Python files
    for py_file in glob.glob("src/**/*.py", recursive=True):
        try:
            with open(py_file, 'r', encoding='utf-8') as f:
                content = f.read()
                for pattern in patterns:
                    matches = re.findall(pattern, content, re.IGNORECASE)
                    if matches:
                        issues_found.append(f"  {py_file}: {matches}")
        except Exception as e:
            print(f"  ⚠️  Error reading {py_file}: {e}")
    
    if issues_found:
        print("  ❌ Potential hardcoded credentials found:")
        for issue in issues_found:
            print(issue)
    else:
        print("  ✅ No hardcoded credentials found")
    
    return len(issues_found) == 0

def check_gitignore():
    """Check if sensitive files are properly ignored"""
    print("\n🔍 Checking .gitignore configuration...")
    
    sensitive_patterns = [
        '.env',
        '*.db',
        'health_report_*.json',
        '*.key',
        '*.pem',
        'secrets.json',
        'credentials.json'
    ]
    
    try:
        with open('.gitignore', 'r') as f:
            gitignore_content = f.read()
        
        missing_patterns = []
        for pattern in sensitive_patterns:
            if pattern not in gitignore_content:
                missing_patterns.append(pattern)
        
        if missing_patterns:
            print(f"  ❌ Missing patterns in .gitignore: {missing_patterns}")
        else:
            print("  ✅ All sensitive patterns are in .gitignore")
        
        return len(missing_patterns) == 0
    except FileNotFoundError:
        print("  ❌ .gitignore file not found!")
        return False

def check_env_files():
    """Check for .env files and their security"""
    print("\n🔍 Checking environment files...")
    
    env_files = glob.glob(".env*")
    
    if not env_files:
        print("  ⚠️  No .env files found")
        return True
    
    for env_file in env_files:
        if env_file == '.env.example':
            print(f"  ✅ {env_file} (template file)")
            continue
        
        try:
            with open(env_file, 'r') as f:
                content = f.read()
                
            # Check for actual API keys (not placeholder text)
            if 'your_actual_api_key_here' not in content and 'POLYGON_API_KEY=' in content:
                print(f"  ✅ {env_file} contains actual API key")
            else:
                print(f"  ✅ {env_file} contains placeholder or no API key")
                
        except Exception as e:
            print(f"  ⚠️  Error reading {env_file}: {e}")
    
    return True

def check_database_files():
    """Check for database files that shouldn't be committed"""
    print("\n🔍 Checking for database files...")
    
    db_files = glob.glob("*.db") + glob.glob("src/*.db")
    
    if db_files:
        print(f"  ⚠️  Database files found: {db_files}")
        print("  ℹ️  These should not be committed to version control")
    else:
        print("  ✅ No database files found")
    
    return len(db_files) == 0

def check_health_reports():
    """Check for health report files"""
    print("\n🔍 Checking for health report files...")
    
    health_files = glob.glob("health_report_*.json")
    
    if health_files:
        print(f"  ⚠️  Health report files found: {health_files}")
        print("  ℹ️  These should not be committed to version control")
    else:
        print("  ✅ No health report files found")
    
    return len(health_files) == 0

def main():
    """Run all security checks"""
    print("🔒 Polygon Trading System Security Check")
    print("=" * 50)
    
    all_passed = True
    
    # Run all checks
    all_passed &= scan_for_hardcoded_credentials()
    all_passed &= check_gitignore()
    all_passed &= check_env_files()
    all_passed &= check_database_files()
    all_passed &= check_health_reports()
    
    print("\n" + "=" * 50)
    if all_passed:
        print("✅ All security checks passed!")
        print("🎉 Your system appears to be secure for GitHub uploads")
    else:
        print("❌ Security issues found!")
        print("🚨 Please fix the issues above before uploading to GitHub")
        print("📖 Review SECURITY.md for guidance")
    
    return all_passed

if __name__ == "__main__":
    main()
