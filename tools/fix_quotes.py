#!/usr/bin/env python3
"""
Fix para comillas escapadas innecesariamente en archivos Python.
"""

import sys
import os

def fix_file(filepath):
    """Fix escaped quotes in a Python file"""
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Create backup
    backup_path = f"{filepath}.backup3"
    with open(backup_path, 'w', encoding='utf-8') as f:
        f.write(content)
    print(f"Backup creado: {backup_path}")
    
    # Fix escaped quotes
    fixes = [
        ('\\\"', '"'),
        ("\\'", "'"),
    ]
    
    for old, new in fixes:
        content = content.replace(old, new)
    
    # Write fixed content
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(content)
    
    print(f"Archivo {filepath} corregido")

if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Uso: python tools/fix_quotes.py <archivo>")
        sys.exit(1)
    
    filepath = sys.argv[1]
    if not os.path.exists(filepath):
        print(f"Archivo no encontrado: {filepath}")
        sys.exit(1)
    
    fix_file(filepath)