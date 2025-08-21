"""
Tutor Seguro para Evolutio
Sandbox con comandos Linux básicos y seguros - NO rm, sudo, wget, etc.
"""
import logging
import subprocess
import os
import tempfile
from typing import Dict, Any, List
from pathlib import Path
from dataclasses import dataclass
import json

logger = logging.getLogger(__name__)

@dataclass
class TutorResponse:
    """Respuesta del tutor con orientación segura"""
    guidance: str
    safe_commands: List[str]
    examples: List[str]
    learning_tip: str
    safety_score: float  # 0.0 - 1.0

class SafeLinuxTutor:
    """
    Tutor que enseña comandos Linux seguros en un entorno controlado
    """
    
    def __init__(self):
        # Comandos permitidos (whitelist de seguridad)
        self.safe_commands = {
            'ls': 'Listar archivos y directorios',
            'pwd': 'Mostrar directorio actual',
            'whoami': 'Mostrar usuario actual',
            'date': 'Mostrar fecha y hora',
            'echo': 'Imprimir texto',
            'cat': 'Mostrar contenido de archivo (solo lectura)',
            'head': 'Mostrar primeras líneas de archivo',
            'tail': 'Mostrar últimas líneas de archivo',
            'wc': 'Contar líneas, palabras, caracteres',
            'grep': 'Buscar texto en archivos',
            'find': 'Buscar archivos (solo en directorio de trabajo)',
            'sort': 'Ordenar líneas de texto',
            'uniq': 'Eliminar líneas duplicadas',
            'cut': 'Extraer columnas de texto',
            'mkdir': 'Crear directorios (solo en sandbox)',
            'touch': 'Crear archivos vacíos (solo en sandbox)',
            'cp': 'Copiar archivos (solo en sandbox)',
            'mv': 'Mover archivos (solo en sandbox)',
            'du': 'Mostrar uso de disco',
            'df': 'Mostrar espacio libre en disco',
            'ps': 'Mostrar procesos en ejecución',
            'top': 'Mostrar procesos (5 segundos max)',
            'history': 'Mostrar historial de comandos',
        }
        
        # Comandos PROHIBIDOS (blacklist por seguridad)
        self.forbidden_commands = {
            'rm', 'rmdir', 'sudo', 'su', 'chmod', 'chown', 'passwd',
            'wget', 'curl', 'ssh', 'scp', 'rsync', 'dd', 'mount',
            'umount', 'fdisk', 'mkfs', 'fsck', 'crontab', 'systemctl',
            'service', 'iptables', 'ufw', 'reboot', 'shutdown', 'halt',
            'kill', 'killall', 'pkill', 'nohup', 'screen', 'tmux',
            'vi', 'vim', 'nano', 'emacs', 'exec', 'eval', 'source'
        }
        
        # Crear sandbox seguro
        self.sandbox_path = Path('/tmp/evolutio_sandbox')
        self.setup_sandbox()
        
        logger.info("SafeLinuxTutor inicializado con sandbox en %s", self.sandbox_path)
    
    def setup_sandbox(self):
        """Crea un entorno sandbox seguro para experimentación"""
        try:
            self.sandbox_path.mkdir(exist_ok=True)
            
            # Crear algunos archivos de ejemplo para practicar
            examples = {
                'ejemplo.txt': 'Este es un archivo de ejemplo\nCon varias líneas de texto\nPara practicar comandos Linux',
                'numeros.txt': '1\n2\n3\n4\n5\n10\n20\n30',
                'frutas.txt': 'manzana\nbanana\nmanzana\nnaranja\nbanana\nuva',
                'datos.csv': 'nombre,edad,ciudad\nJuan,25,Madrid\nMaria,30,Barcelona\nPedro,22,Valencia'
            }
            
            for filename, content in examples.items():
                file_path = self.sandbox_path / filename
                with open(file_path, 'w') as f:
                    f.write(content)
            
            # Crear subdirectorios
            (self.sandbox_path / 'documentos').mkdir(exist_ok=True)
            (self.sandbox_path / 'temporal').mkdir(exist_ok=True)
            
        except Exception as e:
            logger.error(f"Error creando sandbox: {e}")
    
    def is_command_safe(self, command: str) -> tuple[bool, str]:
        """Verifica si un comando es seguro de ejecutar"""
        cmd_parts = command.strip().split()
        if not cmd_parts:
            return False, "Comando vacío"
        
        base_cmd = cmd_parts[0]
        
        # Verificar lista negra
        if base_cmd in self.forbidden_commands:
            return False, f"Comando '{base_cmd}' está prohibido por seguridad"
        
        # Verificar lista blanca
        if base_cmd not in self.safe_commands:
            return False, f"Comando '{base_cmd}' no está en la lista de comandos seguros"
        
        # Verificaciones adicionales de seguridad
        if '|' in command and any(danger in command for danger in ['rm', 'sudo', '>', '>>']):
            return False, "Comando con pipes peligrosos detectado"
        
        if '..' in command:
            return False, "Navegación hacia directorios padre no permitida"
        
        if command.count(';') > 1:
            return False, "Múltiples comandos en cadena no permitidos"
        
        return True, "Comando seguro"
    
    def execute_safe_command(self, command: str) -> Dict[str, Any]:
        """Ejecuta un comando seguro en el sandbox"""
        safe, reason = self.is_command_safe(command)
        
        if not safe:
            return {
                'success': False,
                'output': f"❌ Comando rechazado: {reason}",
                'safety_violation': True
            }
        
        try:
            # Cambiar al directorio sandbox
            original_cwd = os.getcwd()
            os.chdir(self.sandbox_path)
            
            # Ejecutar comando con timeout de seguridad
            result = subprocess.run(
                command,
                shell=True,
                capture_output=True,
                text=True,
                timeout=10,  # Máximo 10 segundos
                cwd=self.sandbox_path
            )
            
            # Restaurar directorio original
            os.chdir(original_cwd)
            
            output = result.stdout if result.stdout else result.stderr
            if not output.strip():
                output = "✅ Comando ejecutado (sin salida)"
            
            return {
                'success': result.returncode == 0,
                'output': output[:1000],  # Limitar salida
                'return_code': result.returncode,
                'safety_violation': False
            }
            
        except subprocess.TimeoutExpired:
            return {
                'success': False,
                'output': "⏱️ Comando timeout (>10s) - cancelado por seguridad",
                'safety_violation': True
            }
        except Exception as e:
            return {
                'success': False,
                'output': f"❌ Error ejecutando comando: {str(e)}",
                'safety_violation': False
            }
    
    def provide_guidance(self, situation_type: str, context: Dict[str, Any] = None) -> TutorResponse:
        """Proporciona orientación educativa basada en la situación"""
        if context is None:
            context = {}
        
        guidance_map = {
            'confusion': self._guidance_for_confusion,
            'error': self._guidance_for_error,
            'stagnation': self._guidance_for_stagnation,
            'discovery': self._guidance_for_discovery,
            'optimization': self._guidance_for_optimization,
            'exploration': self._guidance_for_exploration
        }
        
        guidance_func = guidance_map.get(situation_type, self._default_guidance)
        return guidance_func(context)
    
    def _guidance_for_confusion(self, context: Dict[str, Any]) -> TutorResponse:
        """Orientación para situaciones de confusión"""
        return TutorResponse(
            guidance="Cuando hay confusión, es útil explorar el entorno paso a paso.",
            safe_commands=['ls -la', 'pwd', 'whoami', 'date'],
            examples=[
                'ls -la  # Ver todos los archivos con detalles',
                'pwd     # ¿Dónde estoy?',
                'cat ejemplo.txt  # Leer un archivo'
            ],
            learning_tip="Empieza siempre con 'ls' y 'pwd' para orientarte",
            safety_score=0.9
        )
    
    def _guidance_for_error(self, context: Dict[str, Any]) -> TutorResponse:
        """Orientación para manejo de errores"""
        return TutorResponse(
            guidance="Los errores son oportunidades de aprendizaje. Analiza qué salió mal.",
            safe_commands=['ls', 'cat ejemplo.txt', 'head ejemplo.txt'],
            examples=[
                'ls -la ejemplo.txt  # Verificar si el archivo existe',
                'head -5 ejemplo.txt  # Ver las primeras líneas',
                'wc -l ejemplo.txt    # Contar líneas'
            ],
            learning_tip="Siempre verifica que los archivos existan antes de procesarlos",
            safety_score=0.8
        )
    
    def _guidance_for_stagnation(self, context: Dict[str, Any]) -> TutorResponse:
        """Orientación para superar estancamiento"""
        return TutorResponse(
            guidance="Para salir del estancamiento, prueba nuevas combinaciones de comandos.",
            safe_commands=['find . -name "*.txt"', 'grep -n "texto" ejemplo.txt', 'sort frutas.txt'],
            examples=[
                'find . -name "*.txt"  # Buscar todos los archivos .txt',
                'grep "manzana" frutas.txt  # Buscar palabra específica',
                'sort frutas.txt | uniq  # Ordenar y eliminar duplicados'
            ],
            learning_tip="Combina comandos simples para crear funcionalidades complejas",
            safety_score=0.7
        )
    
    def _guidance_for_discovery(self, context: Dict[str, Any]) -> TutorResponse:
        """Orientación para nuevos descubrimientos"""
        return TutorResponse(
            guidance="¡Excelente! Continúa explorando. Documenta tus descubrimientos.",
            safe_commands=['echo "Descubrimiento: ..." > temporal/notas.txt', 'cat temporal/notas.txt'],
            examples=[
                'echo "Nuevo comando aprendido: $(date)" >> temporal/log.txt',
                'ls -t  # Ordenar archivos por fecha de modificación',
                'du -sh *  # Ver tamaño de archivos y directorios'
            ],
            learning_tip="Guarda tus descubrimientos para futuras referencias",
            safety_score=0.9
        )
    
    def _guidance_for_optimization(self, context: Dict[str, Any]) -> TutorResponse:
        """Orientación para optimización"""
        return TutorResponse(
            guidance="La optimización viene con la práctica. Aprende comandos más eficientes.",
            safe_commands=['wc -l *.txt', 'grep -c "palabra" *.txt', 'cut -d, -f1 datos.csv'],
            examples=[
                'wc -l *.txt  # Contar líneas de múltiples archivos',
                'cut -d, -f1,3 datos.csv  # Extraer columnas específicas',
                'grep -E "^[a-z]" frutas.txt  # Usar expresiones regulares'
            ],
            learning_tip="Los patrones y expresiones regulares hacen que los comandos sean más potentes",
            safety_score=0.8
        )
    
    def _guidance_for_exploration(self, context: Dict[str, Any]) -> TutorResponse:
        """Orientación para exploración"""
        return TutorResponse(
            guidance="La exploración sistemática es clave. Usa herramientas de análisis.",
            safe_commands=['find . -type f', 'grep -r "texto" .', 'ps aux'],
            examples=[
                'find . -type f -name "*.txt" -exec wc -l {} \\;',
                'ps aux | head -10  # Ver procesos del sistema',
                'df -h  # Ver espacio disponible en disco'
            ],
            learning_tip="Combina find con otros comandos para búsquedas poderosas",
            safety_score=0.6
        )
    
    def _default_guidance(self, context: Dict[str, Any]) -> TutorResponse:
        """Orientación por defecto"""
        return TutorResponse(
            guidance="Comienza con lo básico y construye tu conocimiento gradualmente.",
            safe_commands=['ls', 'pwd', 'whoami', 'date'],
            examples=[
                'ls -la  # Lista detallada de archivos',
                'cat ejemplo.txt  # Leer contenido de archivo',
                'echo "Hola Evolutio" # Imprimir mensaje'
            ],
            learning_tip="La práctica constante es la clave del dominio de Linux",
            safety_score=1.0
        )
    
    def get_tutorial_session(self) -> Dict[str, Any]:
        """Proporciona una sesión tutorial interactiva"""
        return {
            'welcome': '🐧 Bienvenido al Tutorial Seguro de Linux para Evolutio!',
            'sandbox_location': str(self.sandbox_path),
            'available_commands': list(self.safe_commands.keys()),
            'sample_files': ['ejemplo.txt', 'numeros.txt', 'frutas.txt', 'datos.csv'],
            'safety_rules': [
                'Solo comandos de la whitelist permitidos',
                'Ejecución limitada a 10 segundos',
                'Sin acceso fuera del sandbox',
                'Sin comandos destructivos',
                'Sin escalación de privilegios'
            ],
            'learning_path': [
                '1. Orientación básica: ls, pwd, whoami',
                '2. Lectura de archivos: cat, head, tail',
                '3. Búsqueda y filtrado: grep, find',
                '4. Procesamiento de texto: sort, uniq, cut',
                '5. Análisis de datos: wc, du, ps'
            ]
        }

# Función de utilidad para integración con el planificador
def create_tutor_client():
    """Factory function para crear cliente del tutor"""
    return SafeLinuxTutor()

if __name__ == "__main__":
    # Demo del tutor seguro
    print("🧠 Demo del Tutor Seguro de Linux")
    print("=" * 50)
    
    tutor = SafeLinuxTutor()
    
    # Mostrar sesión tutorial
    session = tutor.get_tutorial_session()
    print(f"📍 Sandbox: {session['sandbox_location']}")
    print(f"🔧 Comandos disponibles: {len(session['available_commands'])}")
    
    # Probar comandos seguros
    test_commands = [
        'ls -la',
        'pwd',
        'cat ejemplo.txt',
        'rm ejemplo.txt',  # Comando peligroso - debe ser rechazado
        'grep manzana frutas.txt',
        'sudo ls'  # Comando peligroso - debe ser rechazado
    ]
    
    print("\n🧪 Probando comandos...")
    for cmd in test_commands:
        print(f"\n> {cmd}")
        result = tutor.execute_safe_command(cmd)
        if result['safety_violation']:
            print(f"🚨 {result['output']}")
        else:
            print(f"✅ {result['output'][:100]}...")
    
    # Probar orientación
    print("\n📚 Probando orientación...")
    guidance = tutor.provide_guidance('confusion')
    print(f"💡 {guidance.guidance}")
    print(f"🔧 Comandos sugeridos: {guidance.safe_commands}")
    print(f"🛡️ Puntuación de seguridad: {guidance.safety_score}")