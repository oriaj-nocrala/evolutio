#!/usr/bin/env python3
"""
Sistema de Sandbox Vectorial para Evolutio
Contiene y monitorea mutaciones vectoriales peligrosas 🔒🧠⚡
"""

import numpy as np
import logging
import time
import json
from typing import Dict, List, Optional, Tuple, Any
from dataclasses import dataclass, asdict
from datetime import datetime, timedelta
from pathlib import Path
from threading import Lock

logger = logging.getLogger(__name__)


@dataclass
class VectorMutation:
    """Registro de mutación vectorial detectada"""
    agent_id: str
    mutation_type: str
    original_dimension: int
    new_dimension: int
    timestamp: datetime
    risk_level: str  # "low", "medium", "high", "critical"
    vector_sample: List[float]
    context: str


@dataclass
class SandboxLimits:
    """Límites del sandbox vectorial"""
    max_dimension: int = 8192
    min_dimension: int = 64
    max_mutation_rate: float = 0.1  # 10% cambio máximo por ciclo
    max_agents_per_dimension: int = 10
    quarantine_threshold: int = 5  # mutaciones antes de cuarentena
    emergency_shutdown_threshold: int = 20


class VectorSandbox:
    """
    Sandbox de seguridad para vectores evolutivos
    
    Funciones críticas:
    - Limitar expansión dimensional descontrolada
    - Detectar mutaciones peligrosas
    - Cuarentena automática de agentes rebeldes
    - Botón de pánico para emergencias
    """
    
    def __init__(self, limits: SandboxLimits = None):
        self.limits = limits or SandboxLimits()
        self.mutation_log: List[VectorMutation] = []
        self.quarantined_agents: Dict[str, datetime] = {}
        self.dimension_registry: Dict[int, List[str]] = {}  # dimension -> [agent_ids]
        self.agent_mutation_count: Dict[str, int] = {}
        
        # Estado de emergencia
        self.emergency_mode = False
        self.sandbox_active = True
        self.global_mutation_count = 0
        
        # Threading
        self._lock = Lock()
        
        # Crear directorio de logs de seguridad
        self.security_log_dir = Path("logs/security")
        self.security_log_dir.mkdir(parents=True, exist_ok=True)
        
        logger.info(f"🔒 VectorSandbox iniciado con límites: {self.limits.max_dimension}D")
    
    def validate_vector(self, agent_id: str, vector: np.ndarray, 
                       context: str = "") -> Tuple[bool, str]:
        """
        Valida si un vector está dentro de límites seguros
        
        Args:
            agent_id: ID del agente
            vector: Vector a validar
            context: Contexto de la operación
            
        Returns:
            (es_seguro, mensaje_error)
        """
        with self._lock:
            try:
                if not self.sandbox_active:
                    return False, "🚨 SANDBOX DESACTIVADO - OPERACIÓN BLOQUEADA"
                
                if self.emergency_mode:
                    return False, "🚨 MODO EMERGENCIA - TODAS LAS OPERACIONES SUSPENDIDAS"
                
                # Verificar si agente está en cuarentena
                if agent_id in self.quarantined_agents:
                    quarantine_time = self.quarantined_agents[agent_id]
                    if datetime.now() - quarantine_time < timedelta(hours=1):
                        return False, f"⛔ Agente {agent_id} en cuarentena"
                    else:
                        # Liberar de cuarentena
                        del self.quarantined_agents[agent_id]
                        logger.info(f"🔓 Agente {agent_id} liberado de cuarentena")
                
                dimension = len(vector) if hasattr(vector, '__len__') else vector.shape[0]
                
                # Verificar límites dimensionales
                if dimension > self.limits.max_dimension:
                    self._log_mutation(agent_id, "dimension_overflow", 0, dimension, 
                                     "critical", vector[:10].tolist(), context)
                    return False, f"🚫 DIMENSIÓN PELIGROSA: {dimension} > {self.limits.max_dimension}"
                
                if dimension < self.limits.min_dimension:
                    return False, f"📏 Dimensión muy pequeña: {dimension} < {self.limits.min_dimension}"
                
                # Detectar mutaciones dimensionales
                if agent_id in self.dimension_registry:
                    prev_dimensions = [d for d, agents in self.dimension_registry.items() 
                                     if agent_id in agents]
                    if prev_dimensions:
                        prev_dim = max(prev_dimensions)
                        mutation_rate = abs(dimension - prev_dim) / prev_dim
                        
                        if mutation_rate > self.limits.max_mutation_rate:
                            risk_level = self._assess_mutation_risk(mutation_rate)
                            self._log_mutation(agent_id, "dimension_mutation", prev_dim, 
                                             dimension, risk_level, vector[:10].tolist(), context)
                            
                            if risk_level in ["high", "critical"]:
                                self._handle_dangerous_mutation(agent_id, mutation_rate)
                                return False, f"⚠️ MUTACIÓN PELIGROSA detectada: {mutation_rate:.2%}"
                
                # Registrar dimensión del agente
                self._register_agent_dimension(agent_id, dimension)
                
                # Verificar valores anómalos en el vector
                if np.any(np.isnan(vector)) or np.any(np.isinf(vector)):
                    return False, "🔢 Vector contiene valores NaN o infinitos"
                
                if np.max(np.abs(vector)) > 1000:
                    return False, f"📈 Valores vectoriales demasiado grandes: {np.max(np.abs(vector))}"
                
                return True, "✅ Vector seguro"
                
            except Exception as e:
                logger.error(f"Error validando vector: {e}")
                return False, f"💥 Error en validación: {e}"
    
    def _assess_mutation_risk(self, mutation_rate: float) -> str:
        """Evalúa nivel de riesgo de una mutación"""
        if mutation_rate > 0.5:  # 50%+ cambio
            return "critical"
        elif mutation_rate > 0.3:  # 30%+ cambio
            return "high"
        elif mutation_rate > 0.15:  # 15%+ cambio
            return "medium"
        else:
            return "low"
    
    def _log_mutation(self, agent_id: str, mutation_type: str, 
                     original_dim: int, new_dim: int, risk_level: str,
                     vector_sample: List[float], context: str):
        """Registra mutación detectada"""
        mutation = VectorMutation(
            agent_id=agent_id,
            mutation_type=mutation_type,
            original_dimension=original_dim,
            new_dimension=new_dim,
            timestamp=datetime.now(),
            risk_level=risk_level,
            vector_sample=vector_sample,
            context=context
        )
        
        self.mutation_log.append(mutation)
        self.global_mutation_count += 1
        
        # Incrementar contador del agente
        if agent_id not in self.agent_mutation_count:
            self.agent_mutation_count[agent_id] = 0
        self.agent_mutation_count[agent_id] += 1
        
        # Guardar log de seguridad
        self._save_security_log(mutation)
        
        logger.warning(f"🧬 MUTACIÓN {risk_level.upper()}: {agent_id} {original_dim}D→{new_dim}D")
        
        # Verificar umbrales de emergencia
        if self.global_mutation_count >= self.limits.emergency_shutdown_threshold:
            self._trigger_emergency_shutdown()
    
    def _register_agent_dimension(self, agent_id: str, dimension: int):
        """Registra dimensión actual del agente"""
        # Limpiar registros previos del agente
        for dim, agents in self.dimension_registry.items():
            if agent_id in agents:
                agents.remove(agent_id)
        
        # Registrar nueva dimensión
        if dimension not in self.dimension_registry:
            self.dimension_registry[dimension] = []
        self.dimension_registry[dimension].append(agent_id)
        
        # Verificar si hay demasiados agentes en esta dimensión
        if len(self.dimension_registry[dimension]) > self.limits.max_agents_per_dimension:
            logger.warning(f"⚠️ Sobrepoblación dimensional: {len(self.dimension_registry[dimension])} agentes en {dimension}D")
    
    def _handle_dangerous_mutation(self, agent_id: str, mutation_rate: float):
        """Maneja mutación peligrosa"""
        # Verificar si agente debe ir a cuarentena
        if self.agent_mutation_count.get(agent_id, 0) >= self.limits.quarantine_threshold:
            self._quarantine_agent(agent_id)
        
        # Si mutación es crítica, cuarentena inmediata
        if mutation_rate > 0.5:
            self._quarantine_agent(agent_id)
    
    def _quarantine_agent(self, agent_id: str):
        """Pone agente en cuarentena"""
        self.quarantined_agents[agent_id] = datetime.now()
        logger.error(f"⛔ CUARENTENA: Agente {agent_id} aislado por mutaciones peligrosas")
        
        # Notificar a administradores (simulado)
        self._send_security_alert(f"Agente {agent_id} en cuarentena por mutaciones vectoriales")
    
    def _trigger_emergency_shutdown(self):
        """Activa protocolo de emergencia"""
        self.emergency_mode = True
        logger.critical(f"🚨 EMERGENCIA VECTORIAL - {self.global_mutation_count} mutaciones detectadas")
        logger.critical("🛑 TODAS LAS OPERACIONES VECTORIALES SUSPENDIDAS")
        
        # Guardar estado de emergencia
        emergency_report = {
            "timestamp": datetime.now().isoformat(),
            "total_mutations": self.global_mutation_count,
            "quarantined_agents": len(self.quarantined_agents),
            "active_dimensions": len(self.dimension_registry),
            "trigger": "mutation_overflow"
        }
        
        emergency_file = self.security_log_dir / f"EMERGENCY_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        with open(emergency_file, 'w') as f:
            json.dump(emergency_report, f, indent=2)
        
        self._send_security_alert("🚨 PROTOCOLO DE EMERGENCIA ACTIVADO - SINGULARIDAD VECTORIAL DETECTADA")
    
    def _save_security_log(self, mutation: VectorMutation):
        """Guarda log de seguridad"""
        try:
            log_file = self.security_log_dir / f"mutations_{datetime.now().strftime('%Y%m%d')}.json"
            
            # Cargar logs existentes
            logs = []
            if log_file.exists():
                with open(log_file, 'r') as f:
                    logs = json.load(f)
            
            # Agregar nueva mutación
            logs.append({
                **asdict(mutation),
                "timestamp": mutation.timestamp.isoformat()
            })
            
            # Guardar
            with open(log_file, 'w') as f:
                json.dump(logs, f, indent=2)
                
        except Exception as e:
            logger.error(f"Error guardando log de seguridad: {e}")
    
    def _send_security_alert(self, message: str):
        """Envía alerta de seguridad (simulado)"""
        print(f"\n{'='*60}")
        print(f"🚨 ALERTA DE SEGURIDAD VECTORIAL 🚨")
        print(f"⏰ {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"📢 {message}")
        print(f"{'='*60}\n")
    
    def get_security_status(self) -> Dict[str, Any]:
        """Obtiene estado de seguridad del sandbox"""
        return {
            "sandbox_active": self.sandbox_active,
            "emergency_mode": self.emergency_mode,
            "total_mutations": len(self.mutation_log),
            "quarantined_agents": len(self.quarantined_agents),
            "active_dimensions": len(self.dimension_registry),
            "dimension_distribution": {
                dim: len(agents) for dim, agents in self.dimension_registry.items()
            },
            "recent_mutations": [
                {
                    "agent": m.agent_id,
                    "type": m.mutation_type,
                    "risk": m.risk_level,
                    "time": m.timestamp.isoformat()
                }
                for m in self.mutation_log[-10:]  # Últimas 10
            ],
            "limits": asdict(self.limits)
        }
    
    def emergency_reset(self, admin_code: str = "EVOLUTIO_RESET_2025"):
        """Reset de emergencia del sandbox (solo para administradores)"""
        if admin_code != "EVOLUTIO_RESET_2025":
            logger.error("🚫 Código de administrador incorrecto")
            return False
        
        with self._lock:
            self.emergency_mode = False
            self.quarantined_agents.clear()
            self.global_mutation_count = 0
            self.agent_mutation_count.clear()
            self.dimension_registry.clear()
            
            logger.info("🔧 RESET DE EMERGENCIA COMPLETADO")
            self._send_security_alert("✅ Sistema reiniciado por administrador")
            return True
    
    def pause_sandbox(self):
        """Pausa el sandbox temporalmente"""
        self.sandbox_active = False
        logger.warning("⏸️ Sandbox vectorial pausado")
    
    def resume_sandbox(self):
        """Reanuda el sandbox"""
        if not self.emergency_mode:
            self.sandbox_active = True
            logger.info("▶️ Sandbox vectorial reanudado")
        else:
            logger.error("🚨 No se puede reanudar - modo emergencia activo")


# Singleton global del sandbox
_sandbox_instance = None

def get_vector_sandbox() -> VectorSandbox:
    """Obtiene instancia singleton del sandbox"""
    global _sandbox_instance
    if _sandbox_instance is None:
        _sandbox_instance = VectorSandbox()
    return _sandbox_instance


if __name__ == "__main__":
    # Demo del sandbox de seguridad
    logging.basicConfig(level=logging.INFO)
    
    print("🔒 === DEMO DE SANDBOX VECTORIAL EVOLUTIO ===")
    print("Protegiendo la humanidad de la singularidad vectorial 🛡️👶🧠")
    
    sandbox = VectorSandbox()
    
    # Simular vectores seguros
    safe_vector = np.random.normal(0, 1, 512)
    is_safe, message = sandbox.validate_vector("evolutio_baby_001", safe_vector, "test_safe")
    print(f"Vector seguro: {is_safe} - {message}")
    
    # Simular mutación peligrosa
    dangerous_vector = np.random.normal(0, 1, 50000)  # Dimensión excesiva
    is_safe, message = sandbox.validate_vector("evolutio_baby_002", dangerous_vector, "mutation_test")
    print(f"Vector peligroso: {is_safe} - {message}")
    
    # Estado de seguridad
    status = sandbox.get_security_status()
    print(f"\n📊 Estado del sandbox: {status['total_mutations']} mutaciones detectadas")
    
    print("\n🛡️ ¡Sandbox vectorial listo para contener la singularidad!")