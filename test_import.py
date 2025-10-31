#!/usr/bin/env python
"""Тест импорта приложения"""
import sys
print("Starting import test...")

try:
    print("1. Importing Flask...")
    from flask import Flask
    print("   OK")
    
    print("2. Importing config...")
    from config import config
    print("   OK")
    
    print("3. Importing db...")
    from app import db
    print("   OK")
    
    print("4. Importing create_app...")
    from app import create_app
    print("   OK")
    
    print("5. Creating test app...")
    app = create_app('testing')
    print("   OK")
    
    print("\nAll imports successful!")
    sys.exit(0)
    
except Exception as e:
    print(f"\nERROR: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
