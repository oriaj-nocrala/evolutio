"""
Sistema de Planificación de Sueños para Evolutio
Gestiona la asignación energética inteligente para ciclos de sueño optimizados
"""
import logging
import random
import time
from typing import Dict, List, Optional, Tuple, Any
from dataclasses import dataclass
from enum import Enum
from datetime import datetime, timedelta
import numpy as np

from .tree_memory import TreeMemory, MemoryNode
from .vector_memory import VectorMemory
from ..energy_manager import EnergyManager, OperationType

logger = logging.getLogger(__name__)


class DreamPriority(Enum):
    """Prioridades para diferentes tipos de sueños"""
    CRITICAL = "critical"      # Memoria saturada, errores críticos
    HIGH = "high"             # Consolidación necesaria
    MEDIUM = "medium"         # Creatividad rutinaria
    LOW = "low"               # Exploración opcional


class DreamTrigger(Enum):
    """Disparadores para activar ciclos de sueño"""
    ENERGY_LOW = "energy_low"             # Energía baja
    MEMORY_FULL = "memory_full"           # Memoria saturada
    TIME_PASSED = "time_passed"           # Tiempo transcurrido
    ERROR_SPIKE = "error_spike"           # Pico de errores
    STAGNATION = "stagnation"             # Estancamiento
    CREATIVE_OPPORTUNITY = "creative_opportunity"  # Oportunidad creativa


@dataclass
class DreamSchedule:
    """Planificación de un ciclo de sueño"""
    trigger: DreamTrigger
    priority: DreamPriority
    energy_allocation: Dict[str, int]  # {"consolidation": 5, "creativity": 4}
    expected_benefits: Dict[str, float]  # {"memory_optimization": 0.8, "creativity_boost": 0.6}
    estimated_duration: float
    confidence: float
    scheduled_time: datetime


class DreamPlanner:
    """
    Planificador inteligente de sueños cognitivos
    
    Analiza el estado del agente y decide cuándo y cómo soñar
    para maximizar el beneficio cognitivo con mínimo gasto energético
    """
    
    def __init__(self, tree_memory: TreeMemory, vector_memory: VectorMemory, energy_manager: EnergyManager):
        self.tree_memory = tree_memory
        self.vector_memory = vector_memory
        self.energy_manager = energy_manager
        
        # Configuración del planificador
        self.min_energy_for_dreams = 8  # Energía mínima para soñar
        self.max_consecutive_dreams = 3  # Máximo sueños consecutivos
        self.dream_cooldown = 300  # Cooldown en segundos
        
        # Historia de sueños
        self.dream_history: List[DreamSchedule] = []
        self.last_dream_time: Optional[datetime] = None
        self.consecutive_dream_count = 0
        
        # Métricas de rendimiento
        self.dream_effectiveness = 0.7  # Efectividad promedio
        self.error_trend = []
        self.creativity_trend = []
        
        logger.info("DreamPlanner inicializado para gestión energética inteligente")
    
    def should_dream(self, current_cycle: int, errors_recent: int, 
                    successes_recent: int, confusion_level: float) -> Tuple[bool, Optional[DreamSchedule]]:
        """
        Decide si es momento de soñar basándose en múltiples factores
        
        Args:
            current_cycle: Ciclo actual del agente
            errors_recent: Errores recientes
            successes_recent: Éxitos recientes
            confusion_level: Nivel de confusión actual
            
        Returns:
            Tuple de (should_dream, dream_schedule)
        """
        # Evaluar todos los triggers posibles
        triggers = self._evaluate_triggers(current_cycle, errors_recent, successes_recent, confusion_level)
        
        if not triggers:
            return False, None
        
        # Seleccionar el trigger de mayor prioridad
        top_trigger = max(triggers, key=lambda t: self._get_trigger_priority(t))
        
        # Verificar restricciones
        if not self._check_dream_constraints():
            logger.debug(f"Trigger {top_trigger} bloqueado por restricciones")
            return False, None
        
        # Crear planificación del sueño
        dream_schedule = self._create_dream_schedule(top_trigger, current_cycle)
        
        if dream_schedule:
            logger.info(f"Sueño planificado: {dream_schedule.trigger.value} (prioridad: {dream_schedule.priority.value})")
            return True, dream_schedule
        
        return False, None
    
    def _evaluate_triggers(self, current_cycle: int, errors_recent: int, 
                          successes_recent: int, confusion_level: float) -> List[DreamTrigger]:
        """Evalúa qué triggers están activos"""
        triggers = []
        
        # Trigger por energía baja
        if self.energy_manager.current_energy < 12:
            triggers.append(DreamTrigger.ENERGY_LOW)
        
        # Trigger por memoria saturada
        memory_nodes = len(self.tree_memory.nodes)
        if memory_nodes > 200:
            triggers.append(DreamTrigger.MEMORY_FULL)
        
        # Trigger por tiempo transcurrido
        if self.last_dream_time:
            time_since_last = (datetime.now() - self.last_dream_time).total_seconds()
            if time_since_last > 600:  # 10 minutos
                triggers.append(DreamTrigger.TIME_PASSED)
        else:
            triggers.append(DreamTrigger.TIME_PASSED)
        
        # Trigger por pico de errores
        if errors_recent > 2:
            triggers.append(DreamTrigger.ERROR_SPIKE)
        
        # Trigger por estancamiento
        if successes_recent < 3 and confusion_level > 0.5:
            triggers.append(DreamTrigger.STAGNATION)
        
        # Trigger por oportunidad creativa
        if (successes_recent > 10 and confusion_level < 0.2 and 
            self.energy_manager.current_energy > 15):
            triggers.append(DreamTrigger.CREATIVE_OPPORTUNITY)
        
        return triggers
    
    def _get_trigger_priority(self, trigger: DreamTrigger) -> int:
        """Obtiene la prioridad numérica de un trigger"""
        priority_map = {
            DreamTrigger.ERROR_SPIKE: 5,
            DreamTrigger.MEMORY_FULL: 4,
            DreamTrigger.STAGNATION: 3,
            DreamTrigger.ENERGY_LOW: 2,
            DreamTrigger.TIME_PASSED: 1,
            DreamTrigger.CREATIVE_OPPORTUNITY: 0
        }
        return priority_map.get(trigger, 0)
    
    def _check_dream_constraints(self) -> bool:
        """Verifica restricciones para soñar"""
        # Energía mínima
        if self.energy_manager.current_energy < self.min_energy_for_dreams:
            return False
        
        # Cooldown
        if self.last_dream_time:
            time_since_last = (datetime.now() - self.last_dream_time).total_seconds()
            if time_since_last < self.dream_cooldown:
                return False
        
        # Límite de sueños consecutivos
        if self.consecutive_dream_count >= self.max_consecutive_dreams:
            return False
        
        return True
    
    def _create_dream_schedule(self, trigger: DreamTrigger, current_cycle: int) -> Optional[DreamSchedule]:
        """Crea una planificación de sueño basada en el trigger"""
        
        # Determinar prioridad
        priority = self._determine_priority(trigger)
        
        # Asignar energía según prioridad y trigger
        energy_allocation = self._calculate_energy_allocation(trigger, priority)
        
        # Calcular beneficios esperados
        expected_benefits = self._estimate_benefits(trigger, energy_allocation)
        
        # Estimar duración
        estimated_duration = self._estimate_duration(energy_allocation)
        
        # Calcular confianza
        confidence = self._calculate_confidence(trigger, energy_allocation)
        
        return DreamSchedule(
            trigger=trigger,
            priority=priority,
            energy_allocation=energy_allocation,
            expected_benefits=expected_benefits,
            estimated_duration=estimated_duration,
            confidence=confidence,
            scheduled_time=datetime.now()
        )
    
    def _determine_priority(self, trigger: DreamTrigger) -> DreamPriority:
        """Determina la prioridad del sueño según el trigger"""
        priority_map = {
            DreamTrigger.ERROR_SPIKE: DreamPriority.CRITICAL,
            DreamTrigger.MEMORY_FULL: DreamPriority.HIGH,
            DreamTrigger.STAGNATION: DreamPriority.HIGH,
            DreamTrigger.ENERGY_LOW: DreamPriority.MEDIUM,
            DreamTrigger.TIME_PASSED: DreamPriority.MEDIUM,
            DreamTrigger.CREATIVE_OPPORTUNITY: DreamPriority.LOW
        }
        return priority_map.get(trigger, DreamPriority.MEDIUM)
    
    def _calculate_energy_allocation(self, trigger: DreamTrigger, priority: DreamPriority) -> Dict[str, int]:
        """Calcula la asignación energética óptima"""
        base_allocation = {"consolidation": 5, "creativity": 4}
        
        # Ajustar según trigger
        if trigger == DreamTrigger.MEMORY_FULL:
            # Más consolidación para memoria saturada
            base_allocation["consolidation"] = 6
            base_allocation["creativity"] = 3
        
        elif trigger == DreamTrigger.ERROR_SPIKE:
            # Consolidación intensiva para errores
            base_allocation["consolidation"] = 7
            base_allocation["creativity"] = 2
        
        elif trigger == DreamTrigger.CREATIVE_OPPORTUNITY:
            # Más creatividad cuando hay oportunidad
            base_allocation["consolidation"] = 3
            base_allocation["creativity"] = 6
        
        elif trigger == DreamTrigger.ENERGY_LOW:
            # Conservar energía
            base_allocation["consolidation"] = 4
            base_allocation["creativity"] = 3
        
        # Ajustar según prioridad
        if priority == DreamPriority.CRITICAL:
            base_allocation["consolidation"] += 1
        elif priority == DreamPriority.LOW:
            base_allocation["creativity"] = max(2, base_allocation["creativity"] - 1)
        
        return base_allocation
    
    def _estimate_benefits(self, trigger: DreamTrigger, energy_allocation: Dict[str, int]) -> Dict[str, float]:
        """Estima los beneficios esperados del sueño"""
        benefits = {
            "memory_optimization": 0.0,
            "creativity_boost": 0.0,
            "error_reduction": 0.0,
            "energy_efficiency": 0.0
        }
        
        # Beneficios por consolidación
        consolidation_energy = energy_allocation.get("consolidation", 0)
        benefits["memory_optimization"] = min(0.9, consolidation_energy * 0.12)
        benefits["error_reduction"] = min(0.8, consolidation_energy * 0.1)
        
        # Beneficios por creatividad
        creativity_energy = energy_allocation.get("creativity", 0)
        benefits["creativity_boost"] = min(0.9, creativity_energy * 0.15)
        
        # Beneficios específicos por trigger
        if trigger == DreamTrigger.MEMORY_FULL:
            benefits["memory_optimization"] *= 1.3
        elif trigger == DreamTrigger.ERROR_SPIKE:
            benefits["error_reduction"] *= 1.5
        elif trigger == DreamTrigger.CREATIVE_OPPORTUNITY:
            benefits["creativity_boost"] *= 1.4
        
        # Eficiencia energética
        total_energy = sum(energy_allocation.values())
        benefits["energy_efficiency"] = 1.0 - (total_energy / 20.0)
        
        return benefits
    
    def _estimate_duration(self, energy_allocation: Dict[str, int]) -> float:
        """Estima la duración del sueño en segundos"""
        # Duración base por energía
        total_energy = sum(energy_allocation.values())
        base_duration = total_energy * 0.5  # 0.5 segundos por unidad de energía
        
        # Añadir variabilidad
        variation = random.uniform(0.8, 1.2)
        
        return base_duration * variation
    
    def _calculate_confidence(self, trigger: DreamTrigger, energy_allocation: Dict[str, int]) -> float:
        """Calcula la confianza en la planificación"""
        base_confidence = 0.7
        
        # Ajustar por efectividad histórica
        base_confidence *= self.dream_effectiveness
        
        # Ajustar por energía disponible
        total_energy = sum(energy_allocation.values())
        energy_ratio = total_energy / self.energy_manager.current_energy
        if energy_ratio < 0.5:
            base_confidence *= 1.1  # Mayor confianza si usamos poca energía
        
        # Ajustar por trigger
        trigger_confidence = {
            DreamTrigger.MEMORY_FULL: 0.9,
            DreamTrigger.ERROR_SPIKE: 0.8,
            DreamTrigger.STAGNATION: 0.7,
            DreamTrigger.ENERGY_LOW: 0.6,
            DreamTrigger.TIME_PASSED: 0.5,
            DreamTrigger.CREATIVE_OPPORTUNITY: 0.8
        }
        
        base_confidence *= trigger_confidence.get(trigger, 0.7)
        
        return min(1.0, base_confidence)
    
    def record_dream_outcome(self, dream_schedule: DreamSchedule, actual_duration: float, 
                           dreams_created: int, insights_generated: int, 
                           memories_consolidated: int, memories_purged: int):
        """Registra el resultado de un sueño para aprendizaje"""
        
        # Actualizar historia
        self.dream_history.append(dream_schedule)
        self.last_dream_time = datetime.now()
        
        # Calcular efectividad real
        expected_creativity = dream_schedule.expected_benefits.get("creativity_boost", 0)
        expected_memory = dream_schedule.expected_benefits.get("memory_optimization", 0)
        
        actual_creativity = min(1.0, dreams_created * 0.2 + insights_generated * 0.3)
        actual_memory = min(1.0, memories_consolidated * 0.01 + memories_purged * 0.02)
        
        # Calcular precisión de la predicción
        creativity_accuracy = 1.0 - abs(expected_creativity - actual_creativity)
        memory_accuracy = 1.0 - abs(expected_memory - actual_memory)
        duration_accuracy = 1.0 - abs(dream_schedule.estimated_duration - actual_duration) / max(dream_schedule.estimated_duration, actual_duration)
        
        overall_accuracy = (creativity_accuracy + memory_accuracy + duration_accuracy) / 3.0
        
        # Actualizar efectividad promedio
        self.dream_effectiveness = (self.dream_effectiveness * 0.8) + (overall_accuracy * 0.2)
        
        # Actualizar tendencias
        self.creativity_trend.append(actual_creativity)
        if len(self.creativity_trend) > 10:
            self.creativity_trend.pop(0)
        
        logger.info(f"Sueño registrado: efectividad={overall_accuracy:.2f}, nueva efectividad promedio={self.dream_effectiveness:.2f}")
    
    def get_dream_recommendations(self) -> List[str]:
        """Obtiene recomendaciones para optimizar los sueños"""
        recommendations = []
        
        # Analizar efectividad
        if self.dream_effectiveness < 0.5:
            recommendations.append("Efectividad baja - considerar reducir frecuencia de sueños")
        elif self.dream_effectiveness > 0.8:
            recommendations.append("Alta efectividad - considerar aumentar creatividad")
        
        # Analizar tendencias
        if len(self.creativity_trend) >= 5:
            recent_creativity = np.mean(self.creativity_trend[-5:])
            if recent_creativity < 0.3:
                recommendations.append("Creatividad baja - aumentar asignación energética a creatividad")
            elif recent_creativity > 0.7:
                recommendations.append("Creatividad alta - mantener configuración actual")
        
        # Analizar memoria
        memory_nodes = len(self.tree_memory.nodes)
        if memory_nodes > 250:
            recommendations.append("Memoria saturada - priorizar consolidación")
        elif memory_nodes < 100:
            recommendations.append("Memoria ligera - oportunidad para creatividad")
        
        # Analizar energía
        energy_ratio = self.energy_manager.current_energy / self.energy_manager.max_energy
        if energy_ratio < 0.3:
            recommendations.append("Energía crítica - evitar sueños hasta recarga")
        elif energy_ratio > 0.8:
            recommendations.append("Energía abundante - oportunidad para sueños creativos")
        
        return recommendations
    
    def get_planner_stats(self) -> Dict[str, Any]:
        """Obtiene estadísticas del planificador"""
        stats = {
            "dream_effectiveness": self.dream_effectiveness,
            "total_dreams_planned": len(self.dream_history),
            "consecutive_dreams": self.consecutive_dream_count,
            "last_dream_time": self.last_dream_time.isoformat() if self.last_dream_time else None,
            "avg_creativity": np.mean(self.creativity_trend) if self.creativity_trend else 0.0,
            "energy_available": self.energy_manager.current_energy,
            "memory_nodes": len(self.tree_memory.nodes),
            "can_dream": self._check_dream_constraints()
        }
        
        # Estadísticas por trigger
        trigger_counts = {}
        for dream in self.dream_history:
            trigger = dream.trigger.value
            trigger_counts[trigger] = trigger_counts.get(trigger, 0) + 1
        
        stats["trigger_history"] = trigger_counts
        
        return stats


if __name__ == "__main__":
    # Demo del sistema de planificación de sueños
    logging.basicConfig(level=logging.INFO)
    
    print("=== Demo del Dream Planner ===")
    print("Sistema de planificación inteligente de sueños cognitivos")
    print("Optimiza cuándo y cómo soñar para maximizar beneficios")