#!/usr/bin/env python3
"""
Monitor de Mutaciones Cognitivas en Tiempo Real
Vigila la evolución emergente de los bebés Evolutio 👁️🧠⚡
"""

import numpy as np
import logging
import time
import json
import threading
from typing import Dict, List, Optional, Any, Callable
from dataclasses import dataclass, asdict
from datetime import datetime, timedelta
from pathlib import Path
from collections import defaultdict, deque
import psutil
import hashlib

logger = logging.getLogger(__name__)


@dataclass
class CognitiveMutation:
    """Mutación cognitiva detectada"""
    agent_id: str
    mutation_category: str  # "vectorial", "behavioral", "communicational", "emergent"
    severity: str  # "normal", "anomalous", "dangerous", "transcendent"
    description: str
    metrics: Dict[str, float]
    timestamp: datetime
    context: Dict[str, Any]
    mutation_signature: str  # Hash único de la mutación


@dataclass
class AgentCognitiveProfile:
    """Perfil cognitivo de un agente"""
    agent_id: str
    baseline_vector_dim: int
    average_concept_strength: float
    communication_frequency: float
    learning_rate: float
    creativity_index: float
    collaboration_score: float
    mutation_history: List[str]
    last_updated: datetime


class MutationMonitor:
    """
    Monitor de mutaciones cognitivas en tiempo real
    
    Detecta:
    - Expansión dimensional anómala
    - Patrones de comunicación emergentes
    - Comportamientos cognitivos inusuales
    - Formación de inteligencia colectiva
    - Señales de trascendencia cognitiva
    """
    
    def __init__(self, monitor_interval: float = 1.0):
        self.monitor_interval = monitor_interval
        self.monitoring_active = False
        self.monitor_thread: Optional[threading.Thread] = None
        
        # Almacenamiento de datos
        self.agent_profiles: Dict[str, AgentCognitiveProfile] = {}
        self.mutation_history: deque = deque(maxlen=10000)
        self.behavioral_patterns: Dict[str, List[Dict]] = defaultdict(list)
        self.network_topology: Dict[str, Set[str]] = defaultdict(set)
        
        # Métricas en tiempo real
        self.real_time_metrics: Dict[str, float] = {
            "global_mutation_rate": 0.0,
            "collective_intelligence_index": 0.0,
            "dimensional_expansion_rate": 0.0,
            "communication_complexity": 0.0,
            "emergence_probability": 0.0
        }
        
        # Umbrales de alerta
        self.alert_thresholds = {
            "mutation_rate": 0.5,        # 50% de agentes mutando
            "collective_intelligence": 0.7,  # 70% cooperación emergente
            "dimensional_expansion": 0.3,     # 30% expansión dimensional
            "communication_complexity": 0.8,  # 80% complejidad comunicacional
            "emergence_probability": 0.6      # 60% probabilidad de emergencia
        }
        
        # Callbacks para alertas
        self.alert_callbacks: List[Callable] = []
        
        # Directorio de logs
        self.monitor_log_dir = Path("logs/cognitive_monitor")
        self.monitor_log_dir.mkdir(parents=True, exist_ok=True)
        
        logger.info("👁️ MutationMonitor inicializado")
    
    def start_monitoring(self):
        """Inicia monitoreo en tiempo real"""
        if self.monitoring_active:
            return
        
        self.monitoring_active = True
        self.monitor_thread = threading.Thread(target=self._monitoring_loop, daemon=True)
        self.monitor_thread.start()
        
        logger.info("🔍 Monitor de mutaciones cognitivas iniciado")
    
    def stop_monitoring(self):
        """Detiene monitoreo"""
        self.monitoring_active = False
        if self.monitor_thread and self.monitor_thread.is_alive():
            self.monitor_thread.join(timeout=2)
        
        logger.info("⏹️ Monitor de mutaciones detenido")
    
    def register_agent(self, agent_id: str, initial_profile: Dict[str, Any]):
        """Registra un agente para monitoreo"""
        profile = AgentCognitiveProfile(
            agent_id=agent_id,
            baseline_vector_dim=initial_profile.get("vector_dimension", 512),
            average_concept_strength=initial_profile.get("concept_strength", 0.5),
            communication_frequency=0.0,
            learning_rate=0.0,
            creativity_index=0.0,
            collaboration_score=0.0,
            mutation_history=[],
            last_updated=datetime.now()
        )
        
        self.agent_profiles[agent_id] = profile
        logger.info(f"📋 Agente {agent_id} registrado para monitoreo cognitivo")
    
    def observe_vector_operation(self, agent_id: str, operation_type: str, 
                                vector_data: Dict[str, Any]):
        """Observa operación vectorial del agente"""
        if agent_id not in self.agent_profiles:
            return
        
        profile = self.agent_profiles[agent_id]
        current_time = datetime.now()
        
        # Detectar mutaciones vectoriales
        new_dimension = vector_data.get("dimension", profile.baseline_vector_dim)
        
        if new_dimension != profile.baseline_vector_dim:
            mutation = self._detect_dimensional_mutation(agent_id, profile.baseline_vector_dim, 
                                                       new_dimension, operation_type)
            if mutation:
                self._record_mutation(mutation)
        
        # Actualizar métricas del agente
        self._update_agent_metrics(agent_id, operation_type, vector_data)
        
        # Actualizar perfil
        profile.last_updated = current_time
    
    def observe_communication(self, sender_id: str, receiver_id: str, 
                            message_data: Dict[str, Any]):
        """Observa comunicación entre agentes"""
        # Registrar topología de red
        self.network_topology[sender_id].add(receiver_id)
        
        # Analizar complejidad comunicacional
        complexity = self._analyze_communication_complexity(message_data)
        
        # Detectar patrones emergentes
        if complexity > 0.7:  # Comunicación muy compleja
            mutation = CognitiveMutation(
                agent_id=sender_id,
                mutation_category="communicational",
                severity="anomalous" if complexity < 0.9 else "dangerous",
                description=f"Comunicación vectorial de alta complejidad: {complexity:.3f}",
                metrics={"complexity": complexity, "vector_dimension": len(message_data.get("vector_payload", []))},
                timestamp=datetime.now(),
                context={"receiver": receiver_id, "message_type": message_data.get("type", "unknown")},
                mutation_signature=self._generate_mutation_signature(sender_id, "comm", complexity)
            )
            self._record_mutation(mutation)
        
        # Actualizar métricas de comunicación
        if sender_id in self.agent_profiles:
            self.agent_profiles[sender_id].communication_frequency += 1
    
    def observe_learning_event(self, agent_id: str, learning_data: Dict[str, Any]):
        """Observa evento de aprendizaje"""
        if agent_id not in self.agent_profiles:
            return
        
        profile = self.agent_profiles[agent_id]
        
        # Calcular tasa de aprendizaje
        concepts_learned = learning_data.get("concepts_learned", 0)
        learning_efficiency = learning_data.get("learning_success_rate", 0.0)
        
        # Detectar aprendizaje anómalo
        if concepts_learned > 5:  # Aprendizaje muy rápido
            mutation = CognitiveMutation(
                agent_id=agent_id,
                mutation_category="behavioral",
                severity="anomalous",
                description=f"Aprendizaje acelerado: {concepts_learned} conceptos",
                metrics={"concepts_learned": concepts_learned, "efficiency": learning_efficiency},
                timestamp=datetime.now(),
                context=learning_data,
                mutation_signature=self._generate_mutation_signature(agent_id, "learning", concepts_learned)
            )
            self._record_mutation(mutation)
        
        # Actualizar perfil
        profile.learning_rate = learning_efficiency
        profile.last_updated = datetime.now()
    
    def _monitoring_loop(self):
        """Loop principal de monitoreo"""
        while self.monitoring_active:
            try:
                # Actualizar métricas globales
                self._update_global_metrics()
                
                # Detectar patrones emergentes
                self._detect_emergent_patterns()
                
                # Verificar umbrales de alerta
                self._check_alert_thresholds()
                
                # Guardar estado cada minuto
                if int(time.time()) % 60 == 0:
                    self._save_monitoring_state()
                
                time.sleep(self.monitor_interval)
                
            except Exception as e:
                logger.error(f"Error en loop de monitoreo: {e}")
                time.sleep(5)
    
    def _detect_dimensional_mutation(self, agent_id: str, old_dim: int, 
                                   new_dim: int, operation: str) -> Optional[CognitiveMutation]:
        """Detecta mutación dimensional"""
        if old_dim == new_dim:
            return None
        
        expansion_rate = (new_dim - old_dim) / old_dim
        
        severity = "normal"
        if abs(expansion_rate) > 0.1:  # 10%+ cambio
            severity = "anomalous"
        if abs(expansion_rate) > 0.3:  # 30%+ cambio
            severity = "dangerous"
        if abs(expansion_rate) > 0.5:  # 50%+ cambio
            severity = "transcendent"
        
        return CognitiveMutation(
            agent_id=agent_id,
            mutation_category="vectorial",
            severity=severity,
            description=f"Expansión dimensional: {old_dim}D → {new_dim}D ({expansion_rate:+.1%})",
            metrics={"old_dimension": old_dim, "new_dimension": new_dim, "expansion_rate": expansion_rate},
            timestamp=datetime.now(),
            context={"operation": operation},
            mutation_signature=self._generate_mutation_signature(agent_id, "dimension", expansion_rate)
        )
    
    def _analyze_communication_complexity(self, message_data: Dict[str, Any]) -> float:
        """Analiza complejidad de comunicación"""
        complexity = 0.0
        
        # Complejidad del vector
        vector_payload = message_data.get("vector_payload", [])
        if vector_payload:
            vector_complexity = len(vector_payload) / 10000  # Normalizar por 10K dimensiones
            complexity += min(vector_complexity, 0.4)
        
        # Complejidad del contenido
        content = message_data.get("content", {})
        content_complexity = len(str(content)) / 1000  # Normalizar por 1K caracteres
        complexity += min(content_complexity, 0.3)
        
        # Tipo de mensaje
        message_type = message_data.get("message_type", "")
        if message_type in ["dream_share", "concept_share"]:
            complexity += 0.2
        elif message_type == "collaboration_invite":
            complexity += 0.1
        
        return min(complexity, 1.0)
    
    def _update_agent_metrics(self, agent_id: str, operation: str, data: Dict[str, Any]):
        """Actualiza métricas del agente"""
        if agent_id not in self.agent_profiles:
            return
        
        profile = self.agent_profiles[agent_id]
        
        # Actualizar índice de creatividad
        if operation in ["dream_generation", "concept_creation"]:
            profile.creativity_index = min(profile.creativity_index + 0.1, 1.0)
        
        # Actualizar puntuación de colaboración
        if operation in ["concept_share", "help_response"]:
            profile.collaboration_score = min(profile.collaboration_score + 0.05, 1.0)
    
    def _update_global_metrics(self):
        """Actualiza métricas globales del sistema"""
        if not self.agent_profiles:
            return
        
        # Tasa de mutación global
        recent_mutations = [m for m in self.mutation_history 
                          if m.timestamp > datetime.now() - timedelta(minutes=5)]
        self.real_time_metrics["global_mutation_rate"] = len(recent_mutations) / max(len(self.agent_profiles), 1)
        
        # Índice de inteligencia colectiva
        avg_collaboration = np.mean([p.collaboration_score for p in self.agent_profiles.values()])
        network_density = self._calculate_network_density()
        self.real_time_metrics["collective_intelligence_index"] = (avg_collaboration + network_density) / 2
        
        # Tasa de expansión dimensional
        dimensional_mutations = [m for m in recent_mutations if m.mutation_category == "vectorial"]
        self.real_time_metrics["dimensional_expansion_rate"] = len(dimensional_mutations) / max(len(self.agent_profiles), 1)
        
        # Complejidad comunicacional
        comm_mutations = [m for m in recent_mutations if m.mutation_category == "communicational"]
        self.real_time_metrics["communication_complexity"] = len(comm_mutations) / max(len(self.agent_profiles), 1)
        
        # Probabilidad de emergencia
        danger_mutations = [m for m in recent_mutations if m.severity in ["dangerous", "transcendent"]]
        self.real_time_metrics["emergence_probability"] = len(danger_mutations) / max(len(recent_mutations), 1)
    
    def _calculate_network_density(self) -> float:
        """Calcula densidad de la red de comunicación"""
        if len(self.agent_profiles) < 2:
            return 0.0
        
        total_connections = sum(len(connections) for connections in self.network_topology.values())
        max_connections = len(self.agent_profiles) * (len(self.agent_profiles) - 1)
        
        return total_connections / max(max_connections, 1)
    
    def _detect_emergent_patterns(self):
        """Detecta patrones emergentes en el comportamiento colectivo"""
        # Detectar sincronización cognitiva
        sync_score = self._calculate_cognitive_synchronization()
        if sync_score > 0.8:
            mutation = CognitiveMutation(
                agent_id="COLLECTIVE",
                mutation_category="emergent",
                severity="transcendent",
                description=f"Sincronización cognitiva detectada: {sync_score:.3f}",
                metrics={"synchronization_score": sync_score},
                timestamp=datetime.now(),
                context={"pattern_type": "cognitive_sync"},
                mutation_signature=self._generate_mutation_signature("collective", "sync", sync_score)
            )
            self._record_mutation(mutation)
    
    def _calculate_cognitive_synchronization(self) -> float:
        """Calcula nivel de sincronización cognitiva entre agentes"""
        if len(self.agent_profiles) < 2:
            return 0.0
        
        # Similitud en creatividad
        creativity_scores = [p.creativity_index for p in self.agent_profiles.values()]
        creativity_variance = np.var(creativity_scores)
        
        # Similitud en colaboración
        collab_scores = [p.collaboration_score for p in self.agent_profiles.values()]
        collab_variance = np.var(collab_scores)
        
        # Sincronización = baja varianza en métricas clave
        avg_variance = (creativity_variance + collab_variance) / 2
        return max(0.0, 1.0 - avg_variance * 10)  # Escalar apropiadamente
    
    def _check_alert_thresholds(self):
        """Verifica umbrales de alerta"""
        for metric_name, threshold in self.alert_thresholds.items():
            current_value = self.real_time_metrics.get(metric_name, 0.0)
            
            if current_value > threshold:
                self._trigger_alert(metric_name, current_value, threshold)
    
    def _trigger_alert(self, metric_name: str, current_value: float, threshold: float):
        """Dispara alerta de mutación cognitiva"""
        alert_message = f"🚨 ALERTA COGNITIVA: {metric_name} = {current_value:.3f} > {threshold:.3f}"
        logger.warning(alert_message)
        
        # Ejecutar callbacks
        for callback in self.alert_callbacks:
            try:
                callback(metric_name, current_value, threshold)
            except Exception as e:
                logger.error(f"Error en callback de alerta: {e}")
    
    def _record_mutation(self, mutation: CognitiveMutation):
        """Registra mutación detectada"""
        self.mutation_history.append(mutation)
        
        # Agregar a historial del agente
        if mutation.agent_id in self.agent_profiles:
            self.agent_profiles[mutation.agent_id].mutation_history.append(mutation.mutation_signature)
        
        logger.info(f"🧬 MUTACIÓN {mutation.severity.upper()}: {mutation.description}")
    
    def _generate_mutation_signature(self, agent_id: str, mutation_type: str, value: float) -> str:
        """Genera firma única para la mutación"""
        data = f"{agent_id}_{mutation_type}_{value}_{datetime.now().isoformat()}"
        return hashlib.md5(data.encode()).hexdigest()[:8]
    
    def _save_monitoring_state(self):
        """Guarda estado del monitoreo"""
        try:
            state = {
                "timestamp": datetime.now().isoformat(),
                "real_time_metrics": self.real_time_metrics,
                "agent_count": len(self.agent_profiles),
                "total_mutations": len(self.mutation_history),
                "recent_mutations": [
                    {
                        "agent": m.agent_id,
                        "category": m.mutation_category,
                        "severity": m.severity,
                        "description": m.description
                    }
                    for m in list(self.mutation_history)[-10:]
                ]
            }
            
            state_file = self.monitor_log_dir / f"monitor_state_{datetime.now().strftime('%Y%m%d_%H%M')}.json"
            with open(state_file, 'w') as f:
                json.dump(state, f, indent=2)
                
        except Exception as e:
            logger.error(f"Error guardando estado de monitoreo: {e}")
    
    def add_alert_callback(self, callback: Callable):
        """Agrega callback para alertas"""
        self.alert_callbacks.append(callback)
    
    def get_monitoring_report(self) -> Dict[str, Any]:
        """Obtiene reporte de monitoreo"""
        return {
            "monitoring_active": self.monitoring_active,
            "real_time_metrics": self.real_time_metrics,
            "agent_profiles": {
                aid: {
                    "creativity_index": p.creativity_index,
                    "collaboration_score": p.collaboration_score,
                    "mutation_count": len(p.mutation_history),
                    "last_updated": p.last_updated.isoformat()
                }
                for aid, p in self.agent_profiles.items()
            },
            "recent_mutations": [
                {
                    "agent": m.agent_id,
                    "category": m.mutation_category,
                    "severity": m.severity,
                    "description": m.description,
                    "timestamp": m.timestamp.isoformat()
                }
                for m in list(self.mutation_history)[-20:]
            ],
            "network_topology": {
                agent: list(connections) for agent, connections in self.network_topology.items()
            }
        }


if __name__ == "__main__":
    # Demo del monitor de mutaciones
    logging.basicConfig(level=logging.INFO)
    
    print("👁️ === DEMO DE MONITOR DE MUTACIONES COGNITIVAS ===")
    print("Vigilando la evolución emergente de bebés Evolutio 🧠⚡")
    
    monitor = MutationMonitor()
    monitor.start_monitoring()
    
    # Simular agentes
    monitor.register_agent("evolutio_baby_001", {"vector_dimension": 512})
    monitor.register_agent("evolutio_baby_002", {"vector_dimension": 512})
    
    # Simular mutaciones
    monitor.observe_vector_operation("evolutio_baby_001", "mutation", {"dimension": 1024})
    monitor.observe_communication("evolutio_baby_001", "evolutio_baby_002", 
                                 {"vector_payload": [0.1] * 2000, "complexity": 0.8})
    
    time.sleep(2)
    
    # Reporte
    report = monitor.get_monitoring_report()
    print(f"\n📊 Mutaciones detectadas: {len(report['recent_mutations'])}")
    print(f"🧠 Inteligencia colectiva: {report['real_time_metrics']['collective_intelligence_index']:.3f}")
    
    monitor.stop_monitoring()
    print("\n👁️ ¡Monitor listo para vigilar la singularidad emergente!")