"""
Evolutio Energy Manager - Sistema de presupuesto cognitivo de 20W
Simula el consumo energético de operaciones cognitivas del agente.
"""
from typing import Dict, List, Optional
from dataclasses import dataclass
from enum import Enum
import time
import logging

logger = logging.getLogger(__name__)


class OperationType(Enum):
    """Tipos de operaciones con sus costos energéticos"""
    SEARCH_VECTORDB = "search_vectordb"          # 2u
    ACTIVATE_MEMORY_NODE = "activate_memory"     # 1u
    CONSULT_TUTOR = "consult_tutor"             # 6u
    EXECUTE_SIMPLE_SCRIPT = "execute_script"    # 4u
    REWRITE_PLANNER = "rewrite_planner"         # 7u
    SELF_CLONE = "self_clone"                   # 10u
    CREATE_MEMORY_NODE = "create_memory"        # 2u
    CONSOLIDATE_MEMORY = "consolidate_memory"   # 5u
    EVALUATE_SITUATION = "evaluate_situation"  # 3u
    DREAM_SYNTHESIS = "dream_synthesis"         # 4u
    MEMORY_PURGE = "memory_purge"              # 2u


@dataclass
class EnergyOperation:
    """Representa una operación que consume energía"""
    operation_type: OperationType
    cost: int
    timestamp: float
    details: str = ""
    success: bool = True


class EnergyManager:
    """
    Gestor del presupuesto cognitivo de 20 unidades por ciclo.
    Simula las limitaciones energéticas del cerebro humano.
    """
    
    # Costos fijos por tipo de operación
    OPERATION_COSTS = {
        OperationType.SEARCH_VECTORDB: 2,
        OperationType.ACTIVATE_MEMORY_NODE: 1,
        OperationType.CONSULT_TUTOR: 6,
        OperationType.EXECUTE_SIMPLE_SCRIPT: 4,
        OperationType.REWRITE_PLANNER: 7,
        OperationType.SELF_CLONE: 10,
        OperationType.CREATE_MEMORY_NODE: 2,
        OperationType.CONSOLIDATE_MEMORY: 5,
        OperationType.EVALUATE_SITUATION: 3,
        OperationType.DREAM_SYNTHESIS: 4,
        OperationType.MEMORY_PURGE: 2,
    }
    
    def __init__(self, max_energy: int = 20):
        """
        Inicializa el gestor energético.
        
        Args:
            max_energy: Energía máxima por ciclo (default: 20 unidades)
        """
        self.max_energy = max_energy
        self.current_energy = max_energy
        self.operations_history: List[EnergyOperation] = []
        self.cycle_start_time = time.time()
        
        logger.info(f"EnergyManager inicializado con {max_energy} unidades de energía")
    
    def can_afford(self, operation_type: OperationType) -> bool:
        """
        Verifica si se puede permitir una operación.
        
        Args:
            operation_type: Tipo de operación a verificar
            
        Returns:
            True si hay suficiente energía, False caso contrario
        """
        cost = self.OPERATION_COSTS.get(operation_type, 0)
        return self.current_energy >= cost
    
    def consume_energy(self, operation_type: OperationType, details: str = "", 
                      success: bool = True) -> bool:
        """
        Consume energía para una operación.
        
        Args:
            operation_type: Tipo de operación
            details: Detalles adicionales de la operación
            success: Si la operación fue exitosa
            
        Returns:
            True si se pudo consumir la energía, False si no hay suficiente
        """
        cost = self.OPERATION_COSTS.get(operation_type, 0)
        
        if not self.can_afford(operation_type):
            logger.warning(f"Energía insuficiente para {operation_type.value}. "
                         f"Necesario: {cost}, Disponible: {self.current_energy}")
            return False
        
        self.current_energy -= cost
        
        operation = EnergyOperation(
            operation_type=operation_type,
            cost=cost,
            timestamp=time.time(),
            details=details,
            success=success
        )
        self.operations_history.append(operation)
        
        logger.debug(f"Energía consumida: {cost} para {operation_type.value}. "
                    f"Restante: {self.current_energy}")
        
        return True
    
    def get_energy_status(self) -> Dict:
        """
        Obtiene el estado actual de energía.
        
        Returns:
            Diccionario con información del estado energético
        """
        total_consumed = sum(op.cost for op in self.operations_history)
        cycle_duration = time.time() - self.cycle_start_time
        
        return {
            "current_energy": self.current_energy,
            "max_energy": self.max_energy,
            "energy_used": total_consumed,
            "energy_percentage": (self.current_energy / self.max_energy) * 100,
            "operations_count": len(self.operations_history),
            "cycle_duration": cycle_duration,
            "is_low_energy": self.current_energy < (self.max_energy * 0.3),
            "is_critical_energy": self.current_energy < (self.max_energy * 0.1)
        }
    
    def get_affordable_operations(self) -> List[OperationType]:
        """
        Obtiene lista de operaciones que se pueden permitir con la energía actual.
        
        Returns:
            Lista de tipos de operación disponibles
        """
        return [op_type for op_type in OperationType 
                if self.can_afford(op_type)]
    
    def prioritize_operations(self, needed_operations: List[OperationType]) -> List[OperationType]:
        """
        Prioriza operaciones según la energía disponible y su importancia.
        
        Args:
            needed_operations: Lista de operaciones que se necesitan realizar
            
        Returns:
            Lista priorizada de operaciones que se pueden realizar
        """
        # Prioridad por importancia (menor costo = mayor prioridad para conservar energía)
        priority_order = [
            OperationType.ACTIVATE_MEMORY_NODE,    # 1u - barato, esencial
            OperationType.SEARCH_VECTORDB,         # 2u - búsqueda rápida
            OperationType.CREATE_MEMORY_NODE,      # 2u - aprendizaje
            OperationType.EVALUATE_SITUATION,     # 3u - evaluación básica
            OperationType.EXECUTE_SIMPLE_SCRIPT,   # 4u - ejecución
            OperationType.CONSOLIDATE_MEMORY,      # 5u - optimización
            OperationType.CONSULT_TUTOR,          # 6u - ayuda externa
            OperationType.REWRITE_PLANNER,        # 7u - replanificación
            OperationType.SELF_CLONE,             # 10u - evolución
        ]
        
        # Filtrar operaciones disponibles y necesarias
        available_ops = []
        temp_energy = self.current_energy
        
        for op_type in priority_order:
            if (op_type in needed_operations and 
                temp_energy >= self.OPERATION_COSTS[op_type]):
                available_ops.append(op_type)
                temp_energy -= self.OPERATION_COSTS[op_type]
        
        return available_ops
    
    def reset_cycle(self):
        """
        Reinicia el ciclo energético - restaura energía completa.
        """
        logger.info(f"Ciclo completado. Operaciones realizadas: {len(self.operations_history)}")
        
        # Log del ciclo anterior
        if self.operations_history:
            total_cost = sum(op.cost for op in self.operations_history)
            logger.info(f"Energía utilizada en el ciclo: {total_cost}/{self.max_energy}")
        
        # Reset para nuevo ciclo
        self.current_energy = self.max_energy
        self.operations_history = []
        self.cycle_start_time = time.time()
        
        logger.info("Nuevo ciclo iniciado - energía restaurada")
    
    def get_cycle_summary(self) -> Dict:
        """
        Obtiene un resumen del ciclo actual.
        
        Returns:
            Diccionario con estadísticas del ciclo
        """
        if not self.operations_history:
            return {"operations": 0, "energy_used": 0, "efficiency": 0}
        
        operation_counts = {}
        for op in self.operations_history:
            op_name = op.operation_type.value
            operation_counts[op_name] = operation_counts.get(op_name, 0) + 1
        
        total_cost = sum(op.cost for op in self.operations_history)
        successful_ops = sum(1 for op in self.operations_history if op.success)
        
        return {
            "operations": len(self.operations_history),
            "successful_operations": successful_ops,
            "energy_used": total_cost,
            "energy_remaining": self.current_energy,
            "efficiency": (successful_ops / len(self.operations_history)) * 100,
            "operation_breakdown": operation_counts,
            "cycle_duration": time.time() - self.cycle_start_time
        }
    
    def suggest_next_actions(self) -> List[str]:
        """
        Sugiere próximas acciones basadas en el estado energético.
        
        Returns:
            Lista de sugerencias para optimizar el uso de energía
        """
        status = self.get_energy_status()
        suggestions = []
        
        if status["is_critical_energy"]:
            suggestions.append("CRÍTICO: Conservar energía, solo operaciones esenciales")
            suggestions.append("Considerar consolidar memoria para liberar recursos")
            
        elif status["is_low_energy"]:
            suggestions.append("Energía baja: Priorizar operaciones de bajo costo")
            suggestions.append("Evitar operaciones costosas como consultar tutor o auto-clonarse")
            
        else:
            affordable = self.get_affordable_operations()
            if OperationType.CONSULT_TUTOR in affordable:
                suggestions.append("Energía suficiente para consultar tutor si es necesario")
            if OperationType.SELF_CLONE in affordable:
                suggestions.append("Energía disponible para auto-clonarse si hay mejoras")
        
        return suggestions


if __name__ == "__main__":
    # Demo del sistema energético
    logging.basicConfig(level=logging.INFO)
    
    energy = EnergyManager()
    
    print("=== Demo del Sistema Energético de Evolutio ===")
    print(f"Energía inicial: {energy.current_energy}")
    
    # Simular algunas operaciones
    operations = [
        (OperationType.ACTIVATE_MEMORY_NODE, "Activando nodo de memoria inicial"),
        (OperationType.SEARCH_VECTORDB, "Búsqueda de experiencias similares"),
        (OperationType.EVALUATE_SITUATION, "Evaluando situación actual"),
        (OperationType.CONSULT_TUTOR, "Consultando tutor por duda"),
        (OperationType.CREATE_MEMORY_NODE, "Creando nuevo recuerdo"),
        (OperationType.EXECUTE_SIMPLE_SCRIPT, "Ejecutando acción planificada"),
    ]
    
    for op_type, details in operations:
        if energy.can_afford(op_type):
            energy.consume_energy(op_type, details)
            print(f"✅ {details} - Energía restante: {energy.current_energy}")
        else:
            print(f"❌ No se puede realizar: {details}")
    
    print("\n=== Estado Final ===")
    summary = energy.get_cycle_summary()
    for key, value in summary.items():
        print(f"{key}: {value}")
    
    print("\n=== Sugerencias ===")
    for suggestion in energy.suggest_next_actions():
        print(f"💡 {suggestion}")