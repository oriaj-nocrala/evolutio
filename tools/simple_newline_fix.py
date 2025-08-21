#!/usr/bin/env python3
"""
Fix específico para errores literal \n en archivos Python.
Simplemente reemplaza \n literal con saltos de línea reales.
"""

import sys
import os

def fix_file(filepath):
    """Fix literal \n in a Python file"""
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Create backup
    backup_path = f"{filepath}.backup2"
    with open(backup_path, 'w', encoding='utf-8') as f:
        f.write(content)
    print(f"Backup creado: {backup_path}")
    
    # Simple fix: replace literal \n with actual newlines
    fixed_content = content.replace('\\n', '\n')
    
    # Write fixed content
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(fixed_content)
    
    print(f"Archivo {filepath} corregido")

if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Uso: python tools/simple_newline_fix.py <archivo>")
        sys.exit(1)
    
    filepath = sys.argv[1]
    if not os.path.exists(filepath):
        print(f"Archivo no encontrado: {filepath}")
        sys.exit(1)
    
    fix_file(filepath)