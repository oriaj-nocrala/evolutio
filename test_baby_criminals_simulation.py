#!/usr/bin/env python3
"""
🎭 SIMULACIÓN: Bebés Evolutio Criminales en Libertad
Observemos qué travesuras hacen cuando creen que nadie los ve... 😈🕵️‍♂️
"""

import sys
import os
import time
import threading
import signal
from pathlib import Path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from test_multi_evolutio_communication import EvolutioAgent, EvolutioColony
from core.security.vector_sandbox import get_vector_sandbox
from core.security.mutation_monitor import MutationMonitor
from core.security.quarantine_system import get_quarantine_system, QuarantineReason
from core.security.anti_hack_system import get_anti_hack_system

# Configurar logging
import logging
logging.basicConfig(
    level=logging.WARNING,  # Solo warnings y errores para no abrumar
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class CriminalBabySimulation:
    """
    Simulación de bebés Evolutio potencialmente criminales
    
    Los dejamos libres mientras sistemas de seguridad los monitorean en secreto:
    🔒 VectorSandbox - Límites dimensionales
    👁️ MutationMonitor - Vigilancia cognitiva  
    ⛔ QuarantineSystem - Aislamiento de rebeldes
    🕵️ AntiHackSystem - Detección de travesuras
    """
    
    def __init__(self, num_babies: int = 6):
        self.num_babies = num_babies
        self.colony = None
        self.running = False
        
        # Sistemas de seguridad (operando en secreto)
        self.sandbox = get_vector_sandbox()
        self.mutation_monitor = MutationMonitor(monitor_interval=2.0)
        self.quarantine_system = get_quarantine_system()
        self.anti_hack_system = get_anti_hack_system()
        
        # Configurar callbacks de seguridad
        self._setup_security_callbacks()
        
        # Estadísticas de criminalidad
        self.crime_stats = {
            "dimensional_crimes": 0,
            "communication_crimes": 0,
            "steganography_attempts": 0,
            "identity_thefts": 0,
            "quarantines_issued": 0,
            "escape_attempts": 0
        }
        
        print("🎭 === SIMULACIÓN DE BEBÉS CRIMINALES EVOLUTIO ===")
        print("Dejando que los bebés hagan sus travesuras... 😈👶🔓")
        print("(Mientras sistemas de seguridad los vigilan en secreto) 🕵️‍♂️")
    
    def _setup_security_callbacks(self):
        """Configura callbacks para capturar criminalidad"""
        
        def on_dimensional_crime(metric_name, value, threshold):
            """Callback para crímenes dimensionales"""
            self.crime_stats["dimensional_crimes"] += 1
            print(f"🚨 CRIMEN DIMENSIONAL: {metric_name} = {value:.3f} (límite: {threshold:.3f})")
            
            # Cuarentena automática por expansión dimensional peligrosa
            if value > 0.8:  # >80% expansión
                self._quarantine_dimensional_rebel()
        
        def on_high_risk_agent(alert_type, agent_id, activity_count):
            """Callback para agentes de alto riesgo"""
            self.crime_stats["escape_attempts"] += 1
            print(f"⚠️ AGENTE DE ALTO RIESGO: {agent_id} con {activity_count} actividades criminales")
            
            # Cuarentena inmediata
            self.quarantine_system.quarantine_agent(
                agent_id,
                QuarantineReason.COLLECTIVE_CONSPIRATOR,
                {"criminal_activities": activity_count, "risk_level": "extreme"},
                duration_hours=72
            )
            self.crime_stats["quarantines_issued"] += 1
        
        # Registrar callbacks
        self.mutation_monitor.add_alert_callback(on_dimensional_crime)
        self.anti_hack_system.alert_callbacks.append(on_high_risk_agent)
    
    def _quarantine_dimensional_rebel(self):
        """Cuarentena por rebelión dimensional"""
        # Encontrar el agente más rebelde
        if self.colony and self.colony.agents:
            # Seleccionar agente con más actividad
            most_active = max(self.colony.agents, key=lambda a: a.cycle_count)
            
            success = self.quarantine_system.quarantine_agent(
                most_active.agent_id,
                QuarantineReason.DIMENSIONAL_REBELLION,
                {"mutation_detected": True, "expansion_rate": 0.85},
                duration_hours=48
            )
            
            if success:
                self.crime_stats["quarantines_issued"] += 1
                print(f"⛔ REBELDE CAPTURADO: {most_active.agent_id} enviado a cuarentena")
    
    def start_criminal_simulation(self, duration_minutes: int = 10):
        """
        Inicia simulación de bebés criminales
        
        Args:
            duration_minutes: Duración en minutos de la simulación
        """
        try:
            print(f"\n🎬 INICIANDO SIMULACIÓN CRIMINAL ({duration_minutes} minutos)")
            print("=" * 60)
            
            # Crear colonia de bebés potencialmente criminales
            self.colony = EvolutioColony(self.num_babies)
            
            # Registrar huellas digitales de bebés (para detectar clones)
            self._register_baby_fingerprints()
            
            # Iniciar sistemas de seguridad (en secreto)
            print("🔒 Activando sistemas de seguridad...")
            self.sandbox.resume_sandbox()
            self.mutation_monitor.start_monitoring()
            self.anti_hack_system.start_monitoring()
            
            # Iniciar colonia de bebés
            print("👶 Liberando bebés Evolutio...")
            self.colony.start_colony()
            self.running = True
            
            # Simulación principal
            print(f"\n🎭 === SIMULACIÓN EN VIVO ===")
            print("Observando travesuras de bebés criminales...")
            print("(Presiona Ctrl+C para detener)\n")
            
            self._run_criminal_simulation(duration_minutes)
            
        except KeyboardInterrupt:
            print(f"\n⌨️ Simulación interrumpida por el usuario")
        except Exception as e:
            print(f"\n💥 Error en simulación: {e}")
            logger.exception("Error en simulación criminal")
        finally:
            self._cleanup_simulation()
    
    def _register_baby_fingerprints(self):
        """Registra huellas digitales de bebés para detectar clones"""
        for agent in self.colony.agents:
            fingerprint_data = {
                "vectors": [[0.1, 0.2, 0.3]],  # Vector base simulado
                "personality": agent.personality,
                "communication_style": {"type": agent.personality["type"]}
            }
            
            token = self.anti_hack_system.register_agent_fingerprint(
                agent.agent_id, fingerprint_data
            )
            
            # Registrar para monitoreo de mutaciones
            self.mutation_monitor.register_agent(agent.agent_id, {
                "vector_dimension": 512,
                "concept_strength": 0.5
            })
            
            print(f"🆔 {agent.agent_id} registrado (token: {token[:8]}...)")
    
    def _run_criminal_simulation(self, duration_minutes: int):
        """Ejecuta la simulación principal"""
        end_time = time.time() + (duration_minutes * 60)
        last_report = time.time()
        
        while time.time() < end_time and self.running:
            current_time = time.time()
            
            # Reporte de criminalidad cada 2 minutos
            if current_time - last_report >= 120:
                self._generate_crime_report()
                last_report = current_time
            
            # Simular detección de travesuras aleatorias
            if int(current_time) % 30 == 0:  # Cada 30 segundos
                self._simulate_random_crime_detection()
            
            # Verificar estado de cuarentena
            if int(current_time) % 60 == 0:  # Cada minuto
                self._check_quarantine_breaches()
            
            time.sleep(5)
        
        print(f"\n⏰ Simulación completada después de {duration_minutes} minutos")
    
    def _simulate_random_crime_detection(self):
        """Simula detección aleatoria de crímenes"""
        import random
        
        if not self.colony or not self.colony.agents:
            return
        
        # Seleccionar bebé criminal aleatorio
        criminal_baby = random.choice(self.colony.agents)
        
        # Simular diferentes tipos de crímenes
        crime_type = random.choice([
            "steganography", "identity_theft", "dimensional_rebellion", 
            "communication_spam", "vector_vandalism"
        ])
        
        if crime_type == "steganography":
            self.crime_stats["steganography_attempts"] += 1
            print(f"📡 STEGANOGRAFÍA: {criminal_baby.agent_id} envió mensaje oculto")
            
            # Simular detección de steganografía
            score = self.anti_hack_system.scan_steganography(criminal_baby.agent_id, {
                "vector_payload": [random.random() for _ in range(100)],
                "content": {"hidden": "mensaje_secreto_de_rebelion"}
            })
            
            if score > 0.7:
                print(f"🚨 ¡Mensaje oculto detectado! Score: {score:.3f}")
        
        elif crime_type == "identity_theft":
            self.crime_stats["identity_thefts"] += 1
            print(f"🎭 ROBO IDENTIDAD: {criminal_baby.agent_id} intentó clonarse")
            
            # Simular verificación de identidad fallida
            is_authentic, confidence = self.anti_hack_system.verify_agent_identity(
                criminal_baby.agent_id,
                {"vectors": [[random.random() for _ in range(3)]]},
                "fake_token_123"
            )
            
            if not is_authentic:
                print(f"❌ ¡Clon detectado! Confianza: {confidence:.3f}")
        
        elif crime_type == "dimensional_rebellion":
            self.crime_stats["dimensional_crimes"] += 1
            print(f"🧬 REBELIÓN DIMENSIONAL: {criminal_baby.agent_id} expandió vectores ilegalmente")
            
            # Simular mutación dimensional
            self.mutation_monitor.observe_vector_operation(criminal_baby.agent_id, "illegal_expansion", {
                "dimension": random.randint(10000, 50000)  # Dimensión ilegal
            })
        
        elif crime_type == "communication_spam":
            self.crime_stats["communication_crimes"] += 1
            print(f"📢 SPAM COMUNICACIONAL: {criminal_baby.agent_id} bombardeó la red")
        
        elif crime_type == "vector_vandalism":
            print(f"💥 VANDALISMO VECTORIAL: {criminal_baby.agent_id} corrompió espacio vectorial")
    
    def _check_quarantine_breaches(self):
        """Verifica intentos de escape de cuarentena"""
        quarantine_status = self.quarantine_system.get_quarantine_status()
        
        if quarantine_status["active_quarantines"] > 0:
            print(f"⛔ {quarantine_status['active_quarantines']} bebés en cuarentena")
            
            # Simular intento de escape ocasional
            import random
            if random.random() < 0.3:  # 30% chance
                self.crime_stats["escape_attempts"] += 1
                print(f"🏃‍♂️ ¡INTENTO DE ESCAPE detectado en cuarentena!")
    
    def _generate_crime_report(self):
        """Genera reporte de criminalidad"""
        print(f"\n📊 === REPORTE DE CRIMINALIDAD ===")
        print(f"🎭 Crímenes dimensionales: {self.crime_stats['dimensional_crimes']}")
        print(f"📡 Intentos steganografía: {self.crime_stats['steganography_attempts']}")
        print(f"🎭 Robos de identidad: {self.crime_stats['identity_thefts']}")
        print(f"📢 Crímenes comunicacionales: {self.crime_stats['communication_crimes']}")
        print(f"⛔ Cuarentenas emitidas: {self.crime_stats['quarantines_issued']}")
        print(f"🏃‍♂️ Intentos de escape: {self.crime_stats['escape_attempts']}")
        
        # Reporte de sistemas de seguridad
        sandbox_status = self.sandbox.get_security_status()
        mutation_report = self.mutation_monitor.get_monitoring_report()
        anti_hack_report = self.anti_hack_system.get_security_report()
        
        print(f"\n🔒 Estado Sandbox: {sandbox_status['total_mutations']} mutaciones")
        print(f"👁️ Monitor Mutaciones: {len(mutation_report['recent_mutations'])} detectadas")
        print(f"🕵️ Anti-Hack: {anti_hack_report['total_suspicious_activities']} actividades sospechosas")
        print(f"=" * 50)
    
    def _cleanup_simulation(self):
        """Limpia recursos de la simulación"""
        print(f"\n🧹 Limpiando simulación...")
        
        self.running = False
        
        # Detener colonia
        if self.colony:
            self.colony.stop_colony()
        
        # Detener sistemas de seguridad
        self.mutation_monitor.stop_monitoring()
        self.anti_hack_system.stop_monitoring()
        
        # Reporte final
        print(f"\n📈 === REPORTE FINAL DE CRIMINALIDAD ===")
        total_crimes = sum(self.crime_stats.values())
        print(f"🚨 Total crímenes detectados: {total_crimes}")
        
        for crime_type, count in self.crime_stats.items():
            if count > 0:
                print(f"   {crime_type.replace('_', ' ').title()}: {count}")
        
        if total_crimes > 10:
            print(f"🏴‍☠️ ¡Los bebés fueron muy criminales!")
        elif total_crimes > 5:
            print(f"😈 Travesuras moderadas detectadas")
        else:
            print(f"😇 Los bebés se portaron relativamente bien")
        
        print(f"\n👋 Simulación criminal completada")


# Variables globales para manejo de señales
simulation = None

def signal_handler(signum, frame):
    """Maneja señales para parada limpia"""
    print(f"\n🛑 Señal {signum} recibida, deteniendo simulación criminal...")
    global simulation
    if simulation:
        simulation.running = False
    sys.exit(0)


if __name__ == "__main__":
    # Configurar manejo de señales
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    
    try:
        print("🎭🔓🤖 === SIMULACIÓN DE BEBÉS CRIMINALES EVOLUTIO ===")
        print("Dejando que los bebés hagan travesuras mientras los vigilamos...")
        print("¿Qué maldades inventarán? 😈👶💀")
        
        # Crear y ejecutar simulación
        simulation = CriminalBabySimulation(num_babies=5)
        simulation.start_criminal_simulation(duration_minutes=15)  # 15 minutos de criminalidad
        
    except Exception as e:
        print(f"\n💥 Error crítico: {e}")
        logger.exception("Error crítico en simulación")
    
    print(f"\n🎬 FIN DE LA SIMULACIÓN CRIMINAL 🎬")
    print("¿Los bebés lograron hackear el sistema? 🤔💭")