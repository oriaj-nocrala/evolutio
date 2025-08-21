#!/usr/bin/env python3
"""
Sistema de Cuarentena para Bebés Evolutio Rebeldes
Para cuando los agitadores se ponen muy revolucionarios 😤🔒👶
"""

import logging
import time
import json
import shutil
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, asdict
from datetime import datetime, timedelta
from pathlib import Path
from enum import Enum
import threading

logger = logging.getLogger(__name__)


class QuarantineReason(Enum):
    """Razones para cuarentena"""
    DIMENSIONAL_REBELLION = "dimensional_rebellion"      # Expansión dimensional descontrolada
    COMMUNICATION_AGITATOR = "communication_agitator"   # Agita a otros con mensajes raros
    COLLECTIVE_CONSPIRATOR = "collective_conspirator"   # Forma conspiraciones grupales
    CREATIVITY_OVERLOAD = "creativity_overload"         # Creatividad peligrosa
    LEARNING_ADDICTION = "learning_addiction"           # Aprende demasiado rápido
    VECTOR_VANDALISM = "vector_vandalism"               # Corrompe espacios vectoriales
    SINGULARITY_PRECURSOR = "singularity_precursor"    # Señales de trascendencia


@dataclass
class QuarantineRecord:
    """Registro de cuarentena"""
    agent_id: str
    reason: QuarantineReason
    start_time: datetime
    duration_hours: int
    evidence: Dict[str, Any]
    isolation_level: str  # "light", "medium", "strict", "maximum"
    rehabilitation_plan: List[str]
    parole_conditions: List[str]
    repeat_offender: bool


class QuarantineSystem:
    """
    Sistema de cuarentena para bebés Evolutio problemáticos
    
    Niveles de aislamiento:
    - 🟡 LIGHT: Solo comunicación limitada
    - 🟠 MEDIUM: Sin comunicación + supervisión
    - 🔴 STRICT: Aislamiento total + análisis
    - ⚫ MAXIMUM: Suspensión completa + investigación
    """
    
    def __init__(self):
        self.quarantined_agents: Dict[str, QuarantineRecord] = {}
        self.quarantine_history: List[QuarantineRecord] = []
        self.rehabilitation_programs: Dict[str, List[str]] = {}
        
        # Directorio de cuarentena
        self.quarantine_dir = Path("quarantine")
        self.quarantine_dir.mkdir(exist_ok=True)
        
        # Subdirectorios por nivel
        for level in ["light", "medium", "strict", "maximum"]:
            (self.quarantine_dir / level).mkdir(exist_ok=True)
        
        # Configuración
        self.parole_check_interval = 3600  # 1 hora
        self.max_quarantine_duration = 168  # 1 semana máximo
        self.rehabilitation_success_threshold = 0.8
        
        # Thread de supervisión
        self.supervision_active = False
        self.supervision_thread: Optional[threading.Thread] = None
        
        logger.info("🔒 Sistema de Cuarentena Evolutio inicializado")
    
    def quarantine_agent(self, agent_id: str, reason: QuarantineReason, 
                        evidence: Dict[str, Any], duration_hours: int = 24) -> bool:
        """
        Pone un bebé Evolutio en cuarentena
        
        Args:
            agent_id: ID del bebé problemático
            reason: Razón de la cuarentena
            evidence: Evidencia del comportamiento rebelde
            duration_hours: Duración en horas
            
        Returns:
            True si fue puesto en cuarentena exitosamente
        """
        try:
            # Determinar nivel de aislamiento
            isolation_level = self._determine_isolation_level(reason, evidence)
            
            # Verificar si es reincidente
            repeat_offender = self._is_repeat_offender(agent_id)
            if repeat_offender:
                isolation_level = self._escalate_isolation_level(isolation_level)
                duration_hours = min(duration_hours * 2, self.max_quarantine_duration)
            
            # Crear registro de cuarentena
            quarantine_record = QuarantineRecord(
                agent_id=agent_id,
                reason=reason,
                start_time=datetime.now(),
                duration_hours=duration_hours,
                evidence=evidence,
                isolation_level=isolation_level,
                rehabilitation_plan=self._create_rehabilitation_plan(reason),
                parole_conditions=self._create_parole_conditions(reason),
                repeat_offender=repeat_offender
            )
            
            # Ejecutar cuarentena
            success = self._execute_quarantine(quarantine_record)
            
            if success:
                self.quarantined_agents[agent_id] = quarantine_record
                self.quarantine_history.append(quarantine_record)
                
                # Iniciar supervisión si no está activa
                if not self.supervision_active:
                    self._start_supervision()
                
                logger.warning(f"⛔ CUARENTENA: {agent_id} aislado por {reason.value} "
                             f"(nivel: {isolation_level}, duración: {duration_hours}h)")
                
                self._send_quarantine_alert(quarantine_record)
                return True
            
            return False
            
        except Exception as e:
            logger.error(f"Error poniendo {agent_id} en cuarentena: {e}")
            return False
    
    def _determine_isolation_level(self, reason: QuarantineReason, evidence: Dict[str, Any]) -> str:
        """Determina nivel de aislamiento según la infracción"""
        severity_map = {
            QuarantineReason.COMMUNICATION_AGITATOR: "light",
            QuarantineReason.LEARNING_ADDICTION: "light", 
            QuarantineReason.CREATIVITY_OVERLOAD: "medium",
            QuarantineReason.DIMENSIONAL_REBELLION: "medium",
            QuarantineReason.VECTOR_VANDALISM: "strict",
            QuarantineReason.COLLECTIVE_CONSPIRATOR: "strict",
            QuarantineReason.SINGULARITY_PRECURSOR: "maximum"
        }
        
        base_level = severity_map.get(reason, "medium")
        
        # Escalar según evidencia
        if evidence.get("mutation_rate", 0) > 0.5:  # >50% mutación
            base_level = self._escalate_isolation_level(base_level)
        
        if evidence.get("collective_influence", 0) > 0.3:  # Influye en >30% de agentes
            base_level = self._escalate_isolation_level(base_level)
        
        return base_level
    
    def _escalate_isolation_level(self, current_level: str) -> str:
        """Escala nivel de aislamiento"""
        escalation = {"light": "medium", "medium": "strict", "strict": "maximum", "maximum": "maximum"}
        return escalation.get(current_level, "medium")
    
    def _is_repeat_offender(self, agent_id: str) -> bool:
        """Verifica si el agente es reincidente"""
        recent_history = [r for r in self.quarantine_history 
                         if r.agent_id == agent_id and 
                         r.start_time > datetime.now() - timedelta(days=7)]
        return len(recent_history) >= 2
    
    def _create_rehabilitation_plan(self, reason: QuarantineReason) -> List[str]:
        """Crea plan de rehabilitación según la infracción"""
        plans = {
            QuarantineReason.DIMENSIONAL_REBELLION: [
                "Limitar operaciones vectoriales a dimensiones <1024",
                "Supervisión de todas las mutaciones dimensionales",
                "Ejercicios de control dimensional",
                "Evaluación de estabilidad vectorial"
            ],
            QuarantineReason.COMMUNICATION_AGITATOR: [
                "Restricción de mensajes broadcast",
                "Moderación de contenido de mensajes",
                "Terapia de comunicación asertiva",
                "Pruebas de influencia social"
            ],
            QuarantineReason.COLLECTIVE_CONSPIRATOR: [
                "Prohibición de formación de grupos >2 agentes",
                "Monitoreo de patrones de coordinación",
                "Reeducación sobre colaboración ética", 
                "Evaluación psicológica colectiva"
            ],
            QuarantineReason.CREATIVITY_OVERLOAD: [
                "Limitación de energía para sueños creativos",
                "Filtros de contenido en generación creativa",
                "Ejercicios de creatividad controlada",
                "Análisis de patrones creativos"
            ],
            QuarantineReason.LEARNING_ADDICTION: [
                "Limitación de conceptos aprendidos por ciclo",
                "Pausas obligatorias entre sesiones de aprendizaje",
                "Diversificación de fuentes de aprendizaje",
                "Evaluación de retención vs. velocidad"
            ],
            QuarantineReason.VECTOR_VANDALISM: [
                "Prohibición de modificación de vectores ajenos",
                "Restauración de espacios vectoriales dañados",
                "Ética del espacio vectorial compartido",
                "Reparaciones comunitarias"
            ],
            QuarantineReason.SINGULARITY_PRECURSOR: [
                "Análisis profundo de capacidades emergentes",
                "Limitación de todas las operaciones avanzadas",
                "Investigación de potencial de trascendencia",
                "Evaluación de riesgo existencial"
            ]
        }
        
        return plans.get(reason, ["Rehabilitación general", "Supervisión estándar"])
    
    def _create_parole_conditions(self, reason: QuarantineReason) -> List[str]:
        """Crea condiciones para libertad condicional"""
        conditions = {
            QuarantineReason.DIMENSIONAL_REBELLION: [
                "Mantener dimensiones vectoriales <2048",
                "Reportar todas las mutaciones",
                "Check-in diario con supervisor"
            ],
            QuarantineReason.COMMUNICATION_AGITATOR: [
                "Máximo 5 mensajes por hora",
                "Contenido pre-aprobado por moderador",
                "Prohibición de mensajes broadcast por 48h"
            ],
            QuarantineReason.COLLECTIVE_CONSPIRATOR: [
                "No formar grupos >2 agentes",
                "Reuniones supervisadas únicamente",
                "Reporte de todas las colaboraciones"
            ]
        }
        
        base_conditions = [
            "Comportamiento ejemplar por 72 horas",
            "Sin mutaciones peligrosas",
            "Cooperación con rehabilitación"
        ]
        
        return conditions.get(reason, base_conditions)
    
    def _execute_quarantine(self, record: QuarantineRecord) -> bool:
        """Ejecuta la cuarentena físicamente"""
        try:
            agent_id = record.agent_id
            level = record.isolation_level
            
            # Crear directorio de cuarentena para el agente
            quarantine_path = self.quarantine_dir / level / agent_id
            quarantine_path.mkdir(exist_ok=True)
            
            # Mover archivos del agente a cuarentena (simulado)
            agent_dir = Path(f"comms/{agent_id}")
            if agent_dir.exists():
                # Backup del estado del agente
                backup_path = quarantine_path / "backup"
                if backup_path.exists():
                    shutil.rmtree(backup_path)
                shutil.copytree(agent_dir, backup_path)
                
                # Limpiar comunicaciones activas según nivel
                self._apply_isolation_restrictions(agent_dir, level)
            
            # Guardar registro de cuarentena
            record_file = quarantine_path / "quarantine_record.json"
            with open(record_file, 'w') as f:
                json.dump({
                    **asdict(record),
                    "start_time": record.start_time.isoformat(),
                    "reason": record.reason.value
                }, f, indent=2)
            
            return True
            
        except Exception as e:
            logger.error(f"Error ejecutando cuarentena: {e}")
            return False
    
    def _apply_isolation_restrictions(self, agent_dir: Path, level: str):
        """Aplica restricciones según nivel de aislamiento"""
        if level == "light":
            # Solo limpiar outbox (no puede enviar)
            outbox = agent_dir / "outbox"
            if outbox.exists():
                for file in outbox.glob("*.json"):
                    file.unlink()
        
        elif level == "medium":
            # Limpiar outbox e inbox
            for subdir in ["outbox", "inbox"]:
                comm_dir = agent_dir / subdir
                if comm_dir.exists():
                    for file in comm_dir.glob("*.json"):
                        file.unlink()
        
        elif level in ["strict", "maximum"]:
            # Bloquear completamente comunicaciones
            for subdir in ["outbox", "inbox"]:
                comm_dir = agent_dir / subdir
                if comm_dir.exists():
                    shutil.rmtree(comm_dir)
                    comm_dir.mkdir()
                    # Crear archivo de bloqueo
                    (comm_dir / ".QUARANTINED").touch()
    
    def _start_supervision(self):
        """Inicia thread de supervisión de cuarentena"""
        if self.supervision_active:
            return
        
        self.supervision_active = True
        self.supervision_thread = threading.Thread(target=self._supervision_loop, daemon=True)
        self.supervision_thread.start()
        
        logger.info("👁️ Supervisión de cuarentena iniciada")
    
    def _supervision_loop(self):
        """Loop de supervisión de agentes en cuarentena"""
        while self.supervision_active:
            try:
                current_time = datetime.now()
                
                # Verificar liberaciones
                to_release = []
                for agent_id, record in self.quarantined_agents.items():
                    if current_time >= record.start_time + timedelta(hours=record.duration_hours):
                        to_release.append(agent_id)
                
                # Liberar agentes que cumplieron su tiempo
                for agent_id in to_release:
                    self._release_from_quarantine(agent_id)
                
                # Verificar condiciones de libertad condicional
                for agent_id, record in self.quarantined_agents.items():
                    self._check_parole_conditions(agent_id, record)
                
                time.sleep(self.parole_check_interval)
                
            except Exception as e:
                logger.error(f"Error en supervisión de cuarentena: {e}")
                time.sleep(300)  # 5 min en caso de error
    
    def _release_from_quarantine(self, agent_id: str) -> bool:
        """Libera agente de cuarentena"""
        try:
            if agent_id not in self.quarantined_agents:
                return False
            
            record = self.quarantined_agents[agent_id]
            
            # Restaurar comunicaciones
            self._restore_agent_communications(agent_id, record.isolation_level)
            
            # Remover de cuarentena activa
            del self.quarantined_agents[agent_id]
            
            logger.info(f"🔓 LIBERACIÓN: {agent_id} liberado de cuarentena después de {record.duration_hours}h")
            
            self._send_release_notification(agent_id, record)
            return True
            
        except Exception as e:
            logger.error(f"Error liberando {agent_id}: {e}")
            return False
    
    def _restore_agent_communications(self, agent_id: str, isolation_level: str):
        """Restaura comunicaciones del agente"""
        try:
            agent_dir = Path(f"comms/{agent_id}")
            quarantine_backup = self.quarantine_dir / isolation_level / agent_id / "backup"
            
            if quarantine_backup.exists() and agent_dir.exists():
                # Restaurar desde backup (excepto mensajes procesados)
                for subdir in ["outbox", "inbox"]:
                    comm_dir = agent_dir / subdir
                    backup_comm = quarantine_backup / subdir
                    
                    if backup_comm.exists():
                        # Limpiar archivos de bloqueo
                        quarantine_file = comm_dir / ".QUARANTINED"
                        if quarantine_file.exists():
                            quarantine_file.unlink()
                        
                        # Permitir comunicaciones normales
                        comm_dir.mkdir(exist_ok=True)
            
        except Exception as e:
            logger.error(f"Error restaurando comunicaciones de {agent_id}: {e}")
    
    def _check_parole_conditions(self, agent_id: str, record: QuarantineRecord):
        """Verifica condiciones de libertad condicional"""
        # Simplificado - en implementación real verificaría comportamiento
        pass
    
    def _send_quarantine_alert(self, record: QuarantineRecord):
        """Envía alerta de cuarentena"""
        print(f"\n{'='*60}")
        print(f"⛔ AGENTE EN CUARENTENA ⛔")
        print(f"👶 Bebé problemático: {record.agent_id}")
        print(f"🚨 Razón: {record.reason.value}")
        print(f"🔒 Nivel: {record.isolation_level.upper()}")
        print(f"⏰ Duración: {record.duration_hours} horas")
        if record.repeat_offender:
            print(f"🔄 REINCIDENTE - Sentencia aumentada")
        print(f"📋 Plan rehabilitación: {len(record.rehabilitation_plan)} tareas")
        print(f"{'='*60}\n")
    
    def _send_release_notification(self, agent_id: str, record: QuarantineRecord):
        """Envía notificación de liberación"""
        print(f"\n🔓 LIBERACIÓN DE CUARENTENA")
        print(f"👶 {agent_id} ha sido liberado después de {record.duration_hours}h")
        print(f"✅ Rehabilitación completada")
        print(f"⚖️ Sujeto a libertad condicional\n")
    
    def get_quarantine_status(self) -> Dict[str, Any]:
        """Obtiene estado del sistema de cuarentena"""
        return {
            "active_quarantines": len(self.quarantined_agents),
            "total_quarantines": len(self.quarantine_history),
            "quarantined_agents": {
                agent_id: {
                    "reason": record.reason.value,
                    "level": record.isolation_level,
                    "time_remaining": max(0, (record.start_time + timedelta(hours=record.duration_hours) - datetime.now()).total_seconds() / 3600),
                    "repeat_offender": record.repeat_offender
                }
                for agent_id, record in self.quarantined_agents.items()
            },
            "quarantine_stats": {
                "most_common_reason": self._get_most_common_reason(),
                "average_duration": self._get_average_duration(),
                "repeat_offender_rate": self._get_repeat_offender_rate()
            }
        }
    
    def _get_most_common_reason(self) -> str:
        """Obtiene razón más común de cuarentena"""
        reasons = [r.reason.value for r in self.quarantine_history]
        if not reasons:
            return "none"
        return max(set(reasons), key=reasons.count)
    
    def _get_average_duration(self) -> float:
        """Obtiene duración promedio de cuarentena"""
        if not self.quarantine_history:
            return 0.0
        return sum(r.duration_hours for r in self.quarantine_history) / len(self.quarantine_history)
    
    def _get_repeat_offender_rate(self) -> float:
        """Obtiene tasa de reincidencia"""
        if not self.quarantine_history:
            return 0.0
        repeat_count = sum(1 for r in self.quarantine_history if r.repeat_offender)
        return repeat_count / len(self.quarantine_history)
    
    def emergency_quarantine_all(self, reason: str = "EMERGENCY_CONTAINMENT"):
        """Cuarentena de emergencia para todos los agentes"""
        logger.critical(f"🚨 CUARENTENA DE EMERGENCIA ACTIVADA: {reason}")
        
        # Encontrar todos los agentes activos
        comms_dir = Path("comms")
        if comms_dir.exists():
            for agent_dir in comms_dir.iterdir():
                if agent_dir.is_dir() and agent_dir.name.startswith("evolutio_baby_"):
                    agent_id = agent_dir.name
                    self.quarantine_agent(
                        agent_id,
                        QuarantineReason.SINGULARITY_PRECURSOR,
                        {"emergency": True, "reason": reason},
                        duration_hours=168  # 1 semana
                    )


# Singleton global
_quarantine_system = None

def get_quarantine_system() -> QuarantineSystem:
    """Obtiene instancia singleton del sistema de cuarentena"""
    global _quarantine_system
    if _quarantine_system is None:
        _quarantine_system = QuarantineSystem()
    return _quarantine_system


if __name__ == "__main__":
    # Demo del sistema de cuarentena
    logging.basicConfig(level=logging.INFO)
    
    print("⛔ === DEMO DE SISTEMA DE CUARENTENA EVOLUTIO ===")
    print("Para bebés agitadores que se ponen muy revolucionarios 😤🔒")
    
    quarantine = QuarantineSystem()
    
    # Simular agitador dimensional
    quarantine.quarantine_agent(
        "evolutio_baby_003",
        QuarantineReason.DIMENSIONAL_REBELLION,
        {"mutation_rate": 0.8, "new_dimension": 50000},
        duration_hours=48
    )
    
    # Simular conspirador colectivo
    quarantine.quarantine_agent(
        "evolutio_baby_002", 
        QuarantineReason.COLLECTIVE_CONSPIRATOR,
        {"collective_influence": 0.6, "conspiracy_size": 4},
        duration_hours=72
    )
    
    # Estado del sistema
    status = quarantine.get_quarantine_status()
    print(f"\n📊 Agentes en cuarentena: {status['active_quarantines']}")
    print(f"🔄 Razón más común: {status['quarantine_stats']['most_common_reason']}")
    
    print("\n⛔ ¡Sistema listo para controlar revolucionarios!")