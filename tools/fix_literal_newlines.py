#!/usr/bin/env python3
"""
Herramienta para corregir errores de sintaxis literal \n en archivos Python.

Este script detecta y corrige patrones comunes de caracteres literales \n
que aparecen en archivos Python debido a problemas de codificación o copia/pega.

Uso:
    python tools/fix_literal_newlines.py <archivo>
    python tools/fix_literal_newlines.py --all  # Corrige todos los archivos .py
"""

import os
import re
import argparse
import sys
from pathlib import Path

class NewlineFixer:
    """Corrige errores de sintaxis literal \n en archivos Python"""
    
    def __init__(self):
        self.patterns = [
            # Patrón crítico: \n literal después de : seguido de contenido multilínea
            (r':\s*\\n\s*"""([^"]*?)\\n([^"]*?)"""', r':\n        """\1\n\2"""'),
            (r':\s*\\n\s*([a-zA-Z_#])', r':\n        \1'),
            
            # Patrón principal: literal \n seguido de espacios y código
            (r'\\n\s*\\n\s*([a-zA-Z_])', r'\n    \1'),
            (r'\\n\s*([a-zA-Z_])', r'\n    \1'),
            
            # Patrones específicos comunes
            (r'\\n\s*def\s+', r'\n    def '),
            (r'\\n\s*class\s+', r'\n    class '),
            (r'\\n\s*if\s+', r'\n        if '),
            (r'\\n\s*else:', r'\n        else:'),
            (r'\\n\s*elif\s+', r'\n        elif '),
            (r'\\n\s*for\s+', r'\n        for '),
            (r'\\n\s*while\s+', r'\n        while '),
            (r'\\n\s*try:', r'\n        try:'),
            (r'\\n\s*except\s*', r'\n        except '),
            (r'\\n\s*finally:', r'\n        finally:'),
            (r'\\n\s*return\s+', r'\n        return '),
            (r'\\n\s*print\s*\(', r'\n        print('),
            (r'\\n\s*logger\.', r'\n        logger.'),
            
            # Strings multilínea con \n literal
            (r'\\n\s*"""', r'\n    """'),
            (r'\\n\s*"""', r'\n        """'),
            (r'\\n\s*\'\'\'', r'\n    \'\'\''),
            
            # Comentarios
            (r'\\n\s*#', r'\n        #'),
            
            # Operadores y asignaciones
            (r'\\n\s*=\s', r'\n        = '),
            (r'\\n\s*\+\s*=', r'\n        += '),
            (r'\\n\s*-\s*=', r'\n        -= '),
            
            # Imports
            (r'\\n\s*from\s+', r'\nfrom '),
            (r'\\n\s*import\s+', r'\nimport '),
            
            # Estructuras de datos
            (r'\\n\s*\[', r'\n        ['),
            (r'\\n\s*\{', r'\n        {'),
            (r'\\n\s*\]', r'\n        ]'),
            (r'\\n\s*\}', r'\n        }'),
            
            # Final de línea con literal \n
            (r'([^\\])\\n$', r'\1'),
            (r'([^\\])\\n\s*$', r'\1'),
        ]
        
        # Patrones para detectar strings que NO deben ser corregidos
        self.protected_patterns = [
            r'f".*\\n.*"',  # f-strings con \n literal intencionado
            r'".*\\n.*"',   # strings con \n literal intencionado
            r"'.*\\n.*'",   # strings con \n literal intencionado
            r'print\(.*\\n.*\)',  # prints con \n intencionado
            r'logger\.\w+\(.*\\n.*\)',  # logs con \n intencionado
        ]
    
    def is_protected_line(self, line):
        """Verifica si una línea contiene patrones protegidos que no deben modificarse"""
        for pattern in self.protected_patterns:
            if re.search(pattern, line):
                return True
        return False
    
    def fix_file(self, filepath):
        """Corrige un archivo específico"""
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                original_content = f.read()
            
            content = original_content
            fixes_applied = 0
            
            # Aplicar correcciones línea por línea para mayor control
            lines = content.split('\n')
            fixed_lines = []
            
            for i, line in enumerate(lines):
                # Saltar líneas protegidas
                if self.is_protected_line(line):
                    fixed_lines.append(line)
                    continue
                
                original_line = line
                
                # Aplicar patrones de corrección
                for pattern, replacement in self.patterns:
                    new_line = re.sub(pattern, replacement, line)
                    if new_line != line:
                        line = new_line
                        fixes_applied += 1
                        print(f"  Línea {i+1}: Aplicado patrón")
                
                fixed_lines.append(line)
            
            # Unir líneas corregidas
            fixed_content = '\n'.join(fixed_lines)
            
            # Correcciones adicionales a nivel de archivo completo
            for pattern, replacement in [
                # Múltiples \n consecutivos
                (r'(\\n\s*){3,}', r'\n\n'),
                # \n al final de strings que deberían ser normales
                (r'(["\'])\s*\\n\s*$', r'\1'),
                # Espacios extra después de correcciones
                (r'\n\s{8,}(\w)', r'\n        \1'),
            ]:
                new_content = re.sub(pattern, replacement, fixed_content, flags=re.MULTILINE)
                if new_content != fixed_content:
                    fixed_content = new_content
                    fixes_applied += 1
            
            # Verificar si se hicieron cambios
            if fixed_content != original_content:
                # Crear backup
                backup_path = f"{filepath}.backup"
                with open(backup_path, 'w', encoding='utf-8') as f:
                    f.write(original_content)
                print(f"  Backup creado: {backup_path}")
                
                # Escribir archivo corregido
                with open(filepath, 'w', encoding='utf-8') as f:
                    f.write(fixed_content)
                
                print(f"✅ {filepath}: {fixes_applied} correcciones aplicadas")
                return True
            else:
                print(f"ℹ️  {filepath}: No se encontraron errores de \\n")
                return False
                
        except Exception as e:
            print(f"❌ Error procesando {filepath}: {e}")
            return False
    
    def find_python_files(self, directory):
        """Encuentra todos los archivos .py en un directorio"""
        python_files = []
        for root, dirs, files in os.walk(directory):
            # Saltar directorios comunes que no necesitan corrección
            dirs[:] = [d for d in dirs if d not in ['.git', '__pycache__', '.pytest_cache', 'venv', 'env']]
            
            for file in files:
                if file.endswith('.py'):
                    python_files.append(os.path.join(root, file))
        return python_files
    
    def detect_issues(self, filepath):
        """Detecta si un archivo tiene problemas de \n literal"""
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # Buscar patrones problemáticos
            issues = []
            lines = content.split('\n')
            
            for i, line in enumerate(lines, 1):
                if self.is_protected_line(line):
                    continue
                
                # Detectar el patrón específico del error: \n literal en el texto
                if '\\n' in line and not line.strip().startswith('#') and not line.strip().startswith('"') and not line.strip().startswith("'"):
                    issues.append(f"Línea {i}: {line.strip()[:80]}...")
                    continue
                    
                for pattern, _ in self.patterns:
                    if re.search(pattern, line):
                        issues.append(f"Línea {i}: {line.strip()[:50]}...")
                        break
            
            return issues
        except Exception as e:
            return [f"Error leyendo archivo: {e}"]

def main():
    parser = argparse.ArgumentParser(description='Corrige errores de sintaxis literal \\n en archivos Python')
    parser.add_argument('file', nargs='?', help='Archivo específico a corregir')
    parser.add_argument('--all', action='store_true', help='Corregir todos los archivos .py en el proyecto')
    parser.add_argument('--check', action='store_true', help='Solo detectar problemas, no corregir')
    parser.add_argument('--dir', default='.', help='Directorio base para --all (default: directorio actual)')
    
    args = parser.parse_args()
    
    fixer = NewlineFixer()
    
    if args.all:
        print(f"🔍 Buscando archivos Python en {args.dir}...")
        python_files = fixer.find_python_files(args.dir)
        print(f"Encontrados {len(python_files)} archivos Python")
        
        fixed_count = 0
        for filepath in python_files:
            print(f"\n📁 Procesando: {filepath}")
            
            if args.check:
                issues = fixer.detect_issues(filepath)
                if issues:
                    print(f"⚠️  {len(issues)} problemas detectados:")
                    for issue in issues[:5]:  # Mostrar solo los primeros 5
                        print(f"  - {issue}")
                    if len(issues) > 5:
                        print(f"  ... y {len(issues) - 5} más")
                else:
                    print("✅ No se detectaron problemas")
            else:
                if fixer.fix_file(filepath):
                    fixed_count += 1
        
        if not args.check:
            print(f"\n🎉 Proceso completado: {fixed_count} archivos corregidos")
            
    elif args.file:
        if not os.path.exists(args.file):
            print(f"❌ Archivo no encontrado: {args.file}")
            sys.exit(1)
        
        print(f"📁 Procesando: {args.file}")
        
        if args.check:
            issues = fixer.detect_issues(args.file)
            if issues:
                print(f"⚠️  {len(issues)} problemas detectados:")
                for issue in issues:
                    print(f"  - {issue}")
            else:
                print("✅ No se detectaron problemas")
        else:
            fixer.fix_file(args.file)
    else:
        parser.print_help()
        sys.exit(1)

if __name__ == "__main__":
    main()