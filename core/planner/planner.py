"""
Sistema de Planificación Estratégica de Evolutio
Genera planes y estrategias basados en la situación actual y la memoria del agente.
"""
from typing import List, Dict, Any, Optional, Tuple
from dataclasses import dataclass
from enum import Enum
import json
import logging
from datetime import datetime

from ..energy_manager import EnergyManager, OperationType
from ..memory.tree_memory import TreeMemory, MemoryNode
from ..memory.vector_memory import VectorMemory

logger = logging.getLogger(__name__)


class ActionType(Enum):
    """Tipos de acciones que puede realizar el agente"""
    EXPLORE = "explore"                    # Explorar el entorno
    LEARN = "learn"                        # Crear nueva memoria
    CONSOLIDATE = "consolidate"            # Consolidar memoria existente
    EXECUTE = "execute"                    # Ejecutar script/comando
    CONSULT_TUTOR = "consult_tutor"       # Pedir ayuda al tutor
    REPLICATE = "replicate"               # Auto-clonarse
    COMMUNICATE = "communicate"           # Comunicarse con otros agentes
    OPTIMIZE = "optimize"                 # Optimizar funcionamiento interno


class SituationType(Enum):
    """Tipos de situaciones que el agente puede enfrentar"""
    SUCCESS = "success"                   # Operación exitosa
    ERROR = "error"                       # Error o fallo
    STAGNATION = "stagnation"             # Estancamiento o falta de progreso
    DISCOVERY = "discovery"               # Nuevo descubrimiento
    CONFUSION = "confusion"               # Incertidumbre o confusión
    OPTIMIZATION_OPPORTUNITY = "optimization"  # Oportunidad de mejora


@dataclass
class Action:
    """Representa una acción planificada"""
    action_type: ActionType
    description: str
    priority: int  # 1-10, donde 10 es máxima prioridad
    energy_cost: int
    expected_outcome: str
    preconditions: List[str] = None
    parameters: Dict[str, Any] = None
    
    def __post_init__(self):
        if self.preconditions is None:
            self.preconditions = []
        if self.parameters is None:
            self.parameters = {}


@dataclass
class Plan:
    """Representa un plan completo con secuencia de acciones"""
    id: str
    title: str
    description: str
    actions: List[Action]
    total_energy_cost: int
    estimated_duration: float  # en minutos
    success_probability: float  # 0.0 a 1.0
    created_at: datetime
    situation_type: SituationType
    
    def __post_init__(self):
        if not self.created_at:
            self.created_at = datetime.now()


class EvolutioPlanner:
    """
    Sistema de planificación que genera estrategias adaptadas a la situación
    y recursos disponibles del agente.
    """
    
    def __init__(self, energy_manager: EnergyManager, 
                 tree_memory: TreeMemory, 
                 vector_memory: VectorMemory,
                 sleep_cycle=None):
        """
        Inicializa el planificador.
        
        Args:
            energy_manager: Gestor de energía del agente
            tree_memory: Sistema de memoria jerárquica
            vector_memory: Sistema de memoria vectorial
            sleep_cycle: Sistema de sueños (opcional)
        """
        self.energy_manager = energy_manager
        self.tree_memory = tree_memory
        self.vector_memory = vector_memory
        self.sleep_cycle = sleep_cycle
        
        # Mapeo de acciones a operaciones energéticas
        self.action_energy_mapping = {
            ActionType.EXPLORE: OperationType.SEARCH_VECTORDB,
            ActionType.LEARN: OperationType.CREATE_MEMORY_NODE,
            ActionType.CONSOLIDATE: OperationType.CONSOLIDATE_MEMORY,
            ActionType.EXECUTE: OperationType.EXECUTE_SIMPLE_SCRIPT,
            ActionType.CONSULT_TUTOR: OperationType.CONSULT_TUTOR,
            ActionType.REPLICATE: OperationType.SELF_CLONE,
            ActionType.COMMUNICATE: OperationType.SEARCH_VECTORDB,  # Búsqueda de contexto
            ActionType.OPTIMIZE: OperationType.REWRITE_PLANNER
        }
        
        logger.info("EvolutioPlanner inicializado")
    
    def analyze_situation(self, current_context: Dict[str, Any]) -> SituationType:
        """
        Analiza la situación actual para determinar el tipo de estrategia necesaria.
        
        Args:
            current_context: Contexto actual del agente
            
        Returns:
            Tipo de situación identificada
        """
        # Consumir energía para evaluación
        if not self.energy_manager.consume_energy(OperationType.EVALUATE_SITUATION, 
                                                  "Analizando situación actual"):
            logger.warning("Energía insuficiente para análisis de situación")
            return SituationType.STAGNATION
        
        # Analizar indicadores de situación
        error_count = current_context.get("recent_errors", 0)
        success_count = current_context.get("recent_successes", 0)
        time_without_progress = current_context.get("time_without_progress", 0)
        new_discoveries = current_context.get("new_discoveries", 0)
        confusion_level = current_context.get("confusion_level", 0)
        
        # Lógica de clasificación
        if error_count > 3:
            return SituationType.ERROR
        elif success_count > 2 and error_count == 0:
            return SituationType.SUCCESS
        elif time_without_progress > 10:  # minutos
            return SituationType.STAGNATION
        elif new_discoveries > 0:
            return SituationType.DISCOVERY
        elif confusion_level > 0.7:
            return SituationType.CONFUSION
        else:
            return SituationType.OPTIMIZATION_OPPORTUNITY
    
    def generate_plan(self, situation_type: SituationType, 
                     context: Dict[str, Any] = None) -> Optional[Plan]:
        """
        Genera un plan estratégico basado en el tipo de situación.
        
        Args:
            situation_type: Tipo de situación a abordar
            context: Contexto adicional para la planificación
            
        Returns:
            Plan generado o None si no se puede crear
        """
        if context is None:
            context = {}
        
        logger.info(f"Generando plan para situación: {situation_type.value}")
        
        # Enriquecer contexto con insights de sueños
        if self.sleep_cycle:
            context = self._enhance_context_with_dreams(context)
        
        # Estrategias específicas por tipo de situación
        strategy_generators = {
            SituationType.ERROR: self._plan_for_error,
            SituationType.SUCCESS: self._plan_for_success,
            SituationType.STAGNATION: self._plan_for_stagnation,
            SituationType.DISCOVERY: self._plan_for_discovery,
            SituationType.CONFUSION: self._plan_for_confusion,
            SituationType.OPTIMIZATION_OPPORTUNITY: self._plan_for_optimization
        }
        
        generator = strategy_generators.get(situation_type)
        if not generator:
            logger.warning(f"No hay estrategia definida para {situation_type}")
            return None
        
        return generator(context)
    
    def _enhance_context_with_dreams(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """Enriquece el contexto con insights de sueños recientes"""
        try:
            # Obtener sueños recientes
            dreams = self.sleep_cycle.dreams[-10:]  # Últimos 10 sueños
            
            # Filtrar por tipos relevantes
            insights = [d for d in dreams if d.type == "insight" and d.potential_value > 0.6]
            strategies = [d for d in dreams if d.type == "strategy" and d.potential_value > 0.6]
            innovations = [d for d in dreams if d.type == "innovation" and d.potential_value > 0.7]
            
            # Agregar al contexto
            context["dream_insights"] = [
                {
                    "content": dream.content,
                    "confidence": dream.confidence,
                    "potential_value": dream.potential_value,
                    "source_memories": dream.source_memories
                }
                for dream in insights
            ]
            
            context["dream_strategies"] = [
                {
                    "content": dream.content,
                    "confidence": dream.confidence,
                    "potential_value": dream.potential_value
                }
                for dream in strategies
            ]
            
            context["dream_innovations"] = [
                {
                    "content": dream.content,
                    "confidence": dream.confidence,
                    "potential_value": dream.potential_value
                }
                for dream in innovations
            ]
            
            # Estadísticas de sueños
            context["dream_stats"] = {
                "total_dreams": len(dreams),
                "high_value_dreams": len([d for d in dreams if d.potential_value > 0.7]),
                "avg_creativity": sum(d.confidence for d in dreams) / len(dreams) if dreams else 0,
                "recent_insight_count": len(insights)
            }
            
            if dreams:
                logger.debug(f"Contexto enriquecido con {len(dreams)} sueños recientes")
                
        except Exception as e:
            logger.warning(f"Error enriqueciendo contexto con sueños: {e}")
        
        return context
    
    def _plan_for_error(self, context: Dict[str, Any]) -> Plan:
        """Genera plan para situaciones de error"""
        actions = []
        
        # 1. Buscar experiencias similares
        actions.append(Action(
            action_type=ActionType.EXPLORE,
            description="Buscar errores similares en la memoria",
            priority=9,
            energy_cost=self.energy_manager.OPERATION_COSTS[OperationType.SEARCH_VECTORDB],
            expected_outcome="Encontrar soluciones previas o patrones de error",
            parameters={"query": f"error {context.get('error_type', 'desconocido')}", "k": 5}
        ))
        
        # 2. Si no hay energía suficiente para tutor, consolidar memoria primero
        if not self.energy_manager.can_afford(OperationType.CONSULT_TUTOR):
            actions.append(Action(
                action_type=ActionType.CONSOLIDATE,
                description="Consolidar memoria para liberar recursos",
                priority=8,
                energy_cost=self.energy_manager.OPERATION_COSTS[OperationType.CONSOLIDATE_MEMORY],
                expected_outcome="Liberar energía cognitiva"
            ))
        else:
            # 3. Consultar tutor si hay energía
            actions.append(Action(
                action_type=ActionType.CONSULT_TUTOR,
                description="Consultar tutor sobre resolución del error",
                priority=8,
                energy_cost=self.energy_manager.OPERATION_COSTS[OperationType.CONSULT_TUTOR],
                expected_outcome="Obtener orientación experta",
                parameters={"error_description": context.get('error_description', '')}
            ))
        
        # 4. Registrar la experiencia
        actions.append(Action(
            action_type=ActionType.LEARN,
            description="Registrar experiencia de error para aprendizaje",
            priority=7,
            energy_cost=self.energy_manager.OPERATION_COSTS[OperationType.CREATE_MEMORY_NODE],
            expected_outcome="Mejorar manejo futuro de errores similares"
        ))
        
        total_cost = sum(action.energy_cost for action in actions)
        
        return Plan(
            id=f"error_plan_{datetime.now().strftime('%H%M%S')}",
            title="Plan de Recuperación de Error",
            description="Estrategia para analizar y resolver errores",
            actions=actions,
            total_energy_cost=total_cost,
            estimated_duration=5.0,
            success_probability=0.75,
            created_at=datetime.now(),
            situation_type=SituationType.ERROR
        )
    
    def _plan_for_success(self, context: Dict[str, Any]) -> Plan:
        """Genera plan para situaciones de éxito"""
        actions = []
        
        # 1. Registrar el éxito
        actions.append(Action(
            action_type=ActionType.LEARN,
            description="Registrar estrategia exitosa en memoria",
            priority=8,
            energy_cost=self.energy_manager.OPERATION_COSTS[OperationType.CREATE_MEMORY_NODE],
            expected_outcome="Preservar conocimiento valioso",
            parameters={"success_score": 0.9}
        ))
        
        # 1.5. Aplicar insights de sueños si están disponibles
        if "dream_insights" in context and context["dream_insights"]:
            best_insight = max(context["dream_insights"], key=lambda x: x["potential_value"])
            actions.append(Action(
                action_type=ActionType.LEARN,
                description=f"Aplicar insight de sueño: {best_insight['content'][:50]}...",
                priority=7,
                energy_cost=self.energy_manager.OPERATION_COSTS[OperationType.CREATE_MEMORY_NODE],
                expected_outcome="Integrar sabiduría onírica",
                parameters={"dream_insight": best_insight["content"], "confidence": best_insight["confidence"]}
            ))
        
        # 2. Si hay energía suficiente, optimizar
        if self.energy_manager.can_afford(OperationType.REWRITE_PLANNER):
            actions.append(Action(
                action_type=ActionType.OPTIMIZE,
                description="Optimizar planificador basado en éxito",
                priority=6,
                energy_cost=self.energy_manager.OPERATION_COSTS[OperationType.REWRITE_PLANNER],
                expected_outcome="Mejorar eficiencia futura"
            ))
        
        # 3. Considerar replicación si hay mucha energía
        if self.energy_manager.can_afford(OperationType.SELF_CLONE):
            actions.append(Action(
                action_type=ActionType.REPLICATE,
                description="Considerar auto-replicación por mejora significativa",
                priority=4,
                energy_cost=self.energy_manager.OPERATION_COSTS[OperationType.SELF_CLONE],
                expected_outcome="Crear variante evolutiva mejorada"
            ))
        
        total_cost = sum(action.energy_cost for action in actions)
        
        return Plan(
            id=f"success_plan_{datetime.now().strftime('%H%M%S')}",
            title="Plan de Consolidación de Éxito",
            description="Estrategia para aprovechar y expandir éxitos",
            actions=actions,
            total_energy_cost=total_cost,
            estimated_duration=3.0,
            success_probability=0.85,
            created_at=datetime.now(),
            situation_type=SituationType.SUCCESS
        )
    
    def _plan_for_stagnation(self, context: Dict[str, Any]) -> Plan:
        """Genera plan para situaciones de estancamiento"""
        actions = []
        
        # 1. Buscar nuevas perspectivas
        actions.append(Action(
            action_type=ActionType.EXPLORE,
            description="Buscar enfoques alternativos en memoria",
            priority=8,
            energy_cost=self.energy_manager.OPERATION_COSTS[OperationType.SEARCH_VECTORDB],
            expected_outcome="Descubrir nuevas estrategias",
            parameters={"query": "alternativas estrategias innovación", "k": 8}
        ))
        
        # 2. Consultar tutor para romper estancamiento
        if self.energy_manager.can_afford(OperationType.CONSULT_TUTOR):
            actions.append(Action(
                action_type=ActionType.CONSULT_TUTOR,
                description="Consultar tutor para superar estancamiento",
                priority=9,
                energy_cost=self.energy_manager.OPERATION_COSTS[OperationType.CONSULT_TUTOR],
                expected_outcome="Obtener perspectiva externa"
            ))
        
        # 3. Consolidar para hacer espacio mental
        actions.append(Action(
            action_type=ActionType.CONSOLIDATE,
            description="Consolidar memoria para claridad mental",
            priority=7,
            energy_cost=self.energy_manager.OPERATION_COSTS[OperationType.CONSOLIDATE_MEMORY],
            expected_outcome="Liberar capacidad cognitiva"
        ))
        
        total_cost = sum(action.energy_cost for action in actions)
        
        return Plan(
            id=f"stagnation_plan_{datetime.now().strftime('%H%M%S')}",
            title="Plan de Superación de Estancamiento",
            description="Estrategia para romper bloqueos y encontrar nuevos caminos",
            actions=actions,
            total_energy_cost=total_cost,
            estimated_duration=7.0,
            success_probability=0.65,
            created_at=datetime.now(),
            situation_type=SituationType.STAGNATION
        )
    
    def _plan_for_discovery(self, context: Dict[str, Any]) -> Plan:
        """Genera plan para nuevos descubrimientos"""
        actions = []
        
        # 1. Registrar inmediatamente el descubrimiento
        actions.append(Action(
            action_type=ActionType.LEARN,
            description="Registrar nuevo descubrimiento",
            priority=10,
            energy_cost=self.energy_manager.OPERATION_COSTS[OperationType.CREATE_MEMORY_NODE],
            expected_outcome="Preservar conocimiento nuevo",
            parameters={"discovery_type": context.get('discovery_type', 'general')}
        ))
        
        # 2. Buscar conexiones con conocimiento existente
        actions.append(Action(
            action_type=ActionType.EXPLORE,
            description="Buscar conexiones con conocimiento previo",
            priority=8,
            energy_cost=self.energy_manager.OPERATION_COSTS[OperationType.SEARCH_VECTORDB],
            expected_outcome="Integrar descubrimiento en contexto"
        ))
        
        # 3. Experimentar con el nuevo conocimiento
        actions.append(Action(
            action_type=ActionType.EXECUTE,
            description="Experimentar con aplicaciones del descubrimiento",
            priority=7,
            energy_cost=self.energy_manager.OPERATION_COSTS[OperationType.EXECUTE_SIMPLE_SCRIPT],
            expected_outcome="Validar y expandir el descubrimiento"
        ))
        
        total_cost = sum(action.energy_cost for action in actions)
        
        return Plan(
            id=f"discovery_plan_{datetime.now().strftime('%H%M%S')}",
            title="Plan de Integración de Descubrimiento",
            description="Estrategia para aprovechar y expandir nuevos descubrimientos",
            actions=actions,
            total_energy_cost=total_cost,
            estimated_duration=4.0,
            success_probability=0.80,
            created_at=datetime.now(),
            situation_type=SituationType.DISCOVERY
        )
    
    def _plan_for_confusion(self, context: Dict[str, Any]) -> Plan:
        """Genera plan para situaciones de confusión"""
        actions = []
        
        # 1. Buscar clarificación en memoria
        actions.append(Action(
            action_type=ActionType.EXPLORE,
            description="Buscar experiencias clarificadoras",
            priority=9,
            energy_cost=self.energy_manager.OPERATION_COSTS[OperationType.SEARCH_VECTORDB],
            expected_outcome="Encontrar patrones o explicaciones",
            parameters={"query": f"clarificación {context.get('confusion_topic', '')}", "k": 7}
        ))
        
        # 2. Consultar tutor (prioridad alta en confusión)
        actions.append(Action(
            action_type=ActionType.CONSULT_TUTOR,
            description="Consultar tutor para clarificación",
            priority=10,
            energy_cost=self.energy_manager.OPERATION_COSTS[OperationType.CONSULT_TUTOR],
            expected_outcome="Obtener explicación clara",
            parameters={"confusion_description": context.get('confusion_description', '')}
        ))
        
        total_cost = sum(action.energy_cost for action in actions)
        
        return Plan(
            id=f"confusion_plan_{datetime.now().strftime('%H%M%S')}",
            title="Plan de Resolución de Confusión",
            description="Estrategia para clarificar situaciones confusas",
            actions=actions,
            total_energy_cost=total_cost,
            estimated_duration=6.0,
            success_probability=0.70,
            created_at=datetime.now(),
            situation_type=SituationType.CONFUSION
        )
    
    def _plan_for_optimization(self, context: Dict[str, Any]) -> Plan:
        """Genera plan para oportunidades de optimización"""
        actions = []
        
        # 0. Aplicar innovaciones de sueños si están disponibles
        if "dream_innovations" in context and context["dream_innovations"]:
            best_innovation = max(context["dream_innovations"], key=lambda x: x["potential_value"])
            actions.append(Action(
                action_type=ActionType.OPTIMIZE,
                description=f"Implementar innovación onírica: {best_innovation['content'][:50]}...",
                priority=9,
                energy_cost=self.energy_manager.OPERATION_COSTS[OperationType.REWRITE_PLANNER],
                expected_outcome="Aplicar innovación creativa",
                parameters={"dream_innovation": best_innovation["content"], "confidence": best_innovation["confidence"]}
            ))
        
        # 1. Analizar eficiencia actual
        actions.append(Action(
            action_type=ActionType.EXPLORE,
            description="Analizar patrones de eficiencia",
            priority=7,
            energy_cost=self.energy_manager.OPERATION_COSTS[OperationType.SEARCH_VECTORDB],
            expected_outcome="Identificar áreas de mejora"
        ))
        
        # 2. Consolidar memoria para optimizar
        actions.append(Action(
            action_type=ActionType.CONSOLIDATE,
            description="Consolidar memoria para mejor organización",
            priority=8,
            energy_cost=self.energy_manager.OPERATION_COSTS[OperationType.CONSOLIDATE_MEMORY],
            expected_outcome="Mejorar eficiencia de acceso"
        ))
        
        # 3. Reescribir planificador si hay energía
        if self.energy_manager.can_afford(OperationType.REWRITE_PLANNER):
            actions.append(Action(
                action_type=ActionType.OPTIMIZE,
                description="Optimizar algoritmos de planificación",
                priority=6,
                energy_cost=self.energy_manager.OPERATION_COSTS[OperationType.REWRITE_PLANNER],
                expected_outcome="Mejorar eficiencia de planificación"
            ))
        
        total_cost = sum(action.energy_cost for action in actions)
        
        return Plan(
            id=f"optimization_plan_{datetime.now().strftime('%H%M%S')}",
            title="Plan de Optimización",
            description="Estrategia para mejorar eficiencia y rendimiento",
            actions=actions,
            total_energy_cost=total_cost,
            estimated_duration=8.0,
            success_probability=0.75,
            created_at=datetime.now(),
            situation_type=SituationType.OPTIMIZATION_OPPORTUNITY
        )
    
    def filter_affordable_actions(self, plan: Plan) -> Plan:
        """
        Filtra las acciones de un plan según la energía disponible.
        
        Args:
            plan: Plan original
            
        Returns:
            Plan filtrado con acciones asequibles
        """
        affordable_actions = []
        energy_available = self.energy_manager.current_energy
        
        # Ordenar acciones por prioridad
        sorted_actions = sorted(plan.actions, key=lambda a: a.priority, reverse=True)
        
        for action in sorted_actions:
            if energy_available >= action.energy_cost:
                affordable_actions.append(action)
                energy_available -= action.energy_cost
            else:
                logger.debug(f"Acción '{action.description}' excluida por falta de energía")
        
        # Crear nuevo plan filtrado
        filtered_plan = Plan(
            id=plan.id + "_filtered",
            title=plan.title + " (Filtrado)",
            description=plan.description + " - Ajustado a energía disponible",
            actions=affordable_actions,
            total_energy_cost=sum(a.energy_cost for a in affordable_actions),
            estimated_duration=plan.estimated_duration * (len(affordable_actions) / len(plan.actions)),
            success_probability=plan.success_probability * 0.9,  # Ligera reducción por filtrado
            created_at=datetime.now(),
            situation_type=plan.situation_type
        )
        
        return filtered_plan
    
    def get_planning_stats(self) -> Dict[str, Any]:
        """
        Obtiene estadísticas del sistema de planificación.
        
        Returns:
            Diccionario con estadísticas
        """
        energy_status = self.energy_manager.get_energy_status()
        memory_stats = self.tree_memory.get_memory_stats()
        
        return {
            "energy_available": energy_status["current_energy"],
            "energy_percentage": energy_status["energy_percentage"],
            "can_afford_tutor": self.energy_manager.can_afford(OperationType.CONSULT_TUTOR),
            "can_afford_replication": self.energy_manager.can_afford(OperationType.SELF_CLONE),
            "memory_nodes_count": memory_stats["total_nodes"],
            "planning_capacity": "high" if energy_status["current_energy"] > 15 else 
                               "medium" if energy_status["current_energy"] > 8 else "low"
        }


if __name__ == "__main__":
    # Demo del sistema de planificación
    logging.basicConfig(level=logging.INFO)
    
    from ..energy_manager import EnergyManager
    from ..memory.tree_memory import TreeMemory
    from ..memory.vector_memory import VectorMemory
    
    print("=== Demo del Sistema de Planificación ===")
    
    # Crear componentes
    energy_manager = EnergyManager()
    tree_memory = TreeMemory()
    vector_memory = VectorMemory(tree_memory)
    
    # Crear planificador
    planner = EvolutioPlanner(energy_manager, tree_memory, vector_memory)
    
    # Simular diferentes situaciones
    test_contexts = [
        (SituationType.ERROR, {"error_type": "filesystem", "error_description": "Archivo no encontrado"}),
        (SituationType.SUCCESS, {"success_description": "Búsqueda vectorial exitosa"}),
        (SituationType.STAGNATION, {"time_without_progress": 15}),
        (SituationType.CONFUSION, {"confusion_topic": "embedding", "confusion_level": 0.8})
    ]
    
    for situation_type, context in test_contexts:
        print(f"\n=== Planificando para: {situation_type.value} ===")
        
        plan = planner.generate_plan(situation_type, context)
        if plan:
            print(f"Plan: {plan.title}")
            print(f"Costo energético: {plan.total_energy_cost}")
            print(f"Probabilidad de éxito: {plan.success_probability:.2f}")
            print(f"Acciones ({len(plan.actions)}):")
            
            for i, action in enumerate(plan.actions, 1):
                print(f"  {i}. {action.description} (prioridad: {action.priority}, costo: {action.energy_cost})")
            
            # Filtrar por energía disponible
            filtered_plan = planner.filter_affordable_actions(plan)
            if len(filtered_plan.actions) < len(plan.actions):
                print(f"\nPlan filtrado: {len(filtered_plan.actions)}/{len(plan.actions)} acciones asequibles")
        
        # Simular consumo de energía
        energy_manager.current_energy -= 5  # Simular gasto
    
    print(f"\n=== Estadísticas Finales ===")
    stats = planner.get_planning_stats()
    for key, value in stats.items():
        print(f"{key}: {value}")
    
    print("\n✅ Demo completada")