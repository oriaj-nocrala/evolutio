"""
Evolutio - Agente de Aprendizaje Evolutivo Autónomo
Ciclo principal del agente con memoria jerárquica, presupuesto cognitivo y crecimiento autoorganizado.
"""
import os
import sys
import time
import logging
import json
from typing import Dict, Any, Optional, List
from datetime import datetime, timedelta
from dataclasses import dataclass, asdict
from pathlib import Path

# Importar componentes del sistema
from .energy_manager import EnergyManager, OperationType
from .memory.tree_memory import TreeMemory, MemoryNode
from .memory.vector_memory import VectorMemory
from .memory.sleep_cycle import SleepCycle, DreamResult
from .memory.dream_planner import DreamPlanner, DreamSchedule
from .planner.planner import EvolutioPlanner, SituationType, ActionType, Plan
from .tutor.tutor_client import SafeLinuxTutor, TutorResponse

logger = logging.getLogger(__name__)


@dataclass
class EvolutioState:
    """Estado actual del agente Evolutio"""
    agent_id: str
    version: str
    cycle_count: int
    total_runtime: float  # en minutos
    last_activity: datetime
    current_situation: SituationType
    active_plan: Optional[str] = None
    errors_in_session: int = 0
    successes_in_session: int = 0
    discoveries_in_session: int = 0
    last_tutor_consultation: Optional[datetime] = None
    confusion_level: float = 0.0
    learning_rate: float = 1.0


@dataclass
class CycleResult:
    """Resultado de un ciclo de vida del agente"""
    cycle_id: int
    duration: float
    actions_executed: int
    energy_consumed: int
    situation_detected: SituationType
    plan_success: bool
    memories_created: int
    errors_encountered: int
    new_discoveries: int


class EvolutioAgent:
    """
    Agente Evolutio - Sistema autónomo de aprendizaje evolutivo.
    
    Implementa el ciclo de vida definido en specs.md:
    1. Observa entorno, estado y recuerdos
    2. Evalúa situación (éxito, error, estancamiento)
    3. Decide actuar, mutar o consultar al tutor
    4. Ejecuta acción (plan nuevo, archivo nuevo, revisión)
    5. Registra experiencia como nuevo nodo en árbol
    6. Se adapta, poda o refuerza según resultado
    """
    
    def __init__(self, agent_id: str = None, base_directory: str = "."):
        """
        Inicializa el agente Evolutio.
        
        Args:
            agent_id: Identificador único del agente
            base_directory: Directorio base para persistencia
        """
        self.base_directory = Path(base_directory)
        self.agent_id = agent_id or f"evolutio_{int(time.time())}"
        self.version = "0.1"
        
        # Estado del agente
        self.state = EvolutioState(
            agent_id=self.agent_id,
            version=self.version,
            cycle_count=0,
            total_runtime=0.0,
            last_activity=datetime.now(),
            current_situation=SituationType.OPTIMIZATION_OPPORTUNITY
        )
        
        # Componentes del sistema
        self.energy_manager = EnergyManager(max_energy=20)
        self.tree_memory = TreeMemory()
        self.vector_memory = VectorMemory(self.tree_memory, evolutio_id=agent_id, enable_learning=True)
        self.tutor = SafeLinuxTutor()  # Tutor seguro con sandbox
        self.sleep_cycle = SleepCycle(self.tree_memory, self.vector_memory, self.energy_manager)  # Sistema de sueños
        self.planner = EvolutioPlanner(self.energy_manager, self.tree_memory, self.vector_memory, self.sleep_cycle)
        self.dream_planner = DreamPlanner(self.tree_memory, self.vector_memory, self.energy_manager)  # Planificador inteligente
        
        # Control de ciclo
        self.running = False
        self.cycle_results: List[CycleResult] = []
        self.cycles_since_last_sleep = 0
        self.last_sleep_time = None
        
        # Configurar persistencia
        self._setup_persistence()
        
        logger.info(f"Agente Evolutio {self.agent_id} inicializado")
    
    def _setup_persistence(self):
        """Configura directorios para persistencia"""
        # Crear directorios necesarios
        directories = ['memory', 'logs', 'seeds', 'scratch', 'comms']
        for dir_name in directories:
            (self.base_directory / dir_name).mkdir(exist_ok=True)
        
        # Configurar logging específico del agente
        log_file = self.base_directory / 'logs' / f'{self.agent_id}.log'
        file_handler = logging.FileHandler(log_file)
        file_handler.setFormatter(logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        ))
        logger.addHandler(file_handler)
    
    def observe_environment(self) -> Dict[str, Any]:
        """
        Paso 1: Observa entorno, estado y recuerdos.
        
        Returns:
            Diccionario con observaciones del entorno
        """
        # Consumir energía para observación
        if not self.energy_manager.consume_energy(
            OperationType.ACTIVATE_MEMORY_NODE, 
            "Observando entorno y estado"
        ):
            logger.warning("Energía insuficiente para observación completa")
            return {"limited_observation": True}
        
        # Recopilar información del entorno
        observations = {
            "timestamp": datetime.now().isoformat(),
            "energy_status": self.energy_manager.get_energy_status(),
            "memory_stats": self.tree_memory.get_memory_stats(),
            "vector_stats": self.vector_memory.get_stats(),
            "recent_errors": self.state.errors_in_session,
            "recent_successes": self.state.successes_in_session,
            "recent_discoveries": self.state.discoveries_in_session,
            "time_since_last_tutor": self._time_since_last_tutor(),
            "confusion_level": self.state.confusion_level,
            "cycle_count": self.state.cycle_count,
            "runtime_minutes": self.state.total_runtime
        }
        
        # Buscar patrones recientes en memoria
        if self.vector_memory.index.ntotal > 0:
            recent_patterns = self.vector_memory.semantic_search(
                "reciente experiencia patrón", k=3, min_similarity=0.4
            )
            observations["recent_patterns"] = len(recent_patterns)
        
        logger.debug(f"Observación completada: {len(observations)} métricas")
        return observations
    
    def evaluate_situation(self, observations: Dict[str, Any]) -> SituationType:
        """
        Paso 2: Evalúa situación (éxito, error, estancamiento).
        
        Args:
            observations: Observaciones del entorno
            
        Returns:
            Tipo de situación detectada
        """
        # Construir contexto para análisis
        context = {
            "recent_errors": observations.get("recent_errors", 0),
            "recent_successes": observations.get("recent_successes", 0),
            "time_without_progress": observations.get("runtime_minutes", 0),
            "new_discoveries": observations.get("recent_discoveries", 0),
            "confusion_level": observations.get("confusion_level", 0),
            "energy_low": observations.get("energy_status", {}).get("is_low_energy", False)
        }
        
        # Usar el planificador para analizar situación
        situation = self.planner.analyze_situation(context)
        
        # Actualizar estado
        self.state.current_situation = situation
        
        logger.info(f"Situación evaluada: {situation.value}")
        return situation
    
    def decide_and_plan(self, situation: SituationType, observations: Dict[str, Any]) -> Optional[Plan]:
        """
        Paso 3: Decide actuar, mutar o consultar al tutor.
        
        Args:
            situation: Tipo de situación actual
            observations: Observaciones del entorno
            
        Returns:
            Plan de acción generado
        """
        # Generar plan basado en situación
        plan = self.planner.generate_plan(situation, observations)
        
        if not plan:
            logger.warning("No se pudo generar plan para la situación")
            return None
        
        # Filtrar plan según energía disponible
        affordable_plan = self.planner.filter_affordable_actions(plan)
        
        if not affordable_plan.actions:
            logger.warning("No hay acciones asequibles en el plan")
            return None
        
        # Actualizar estado
        self.state.active_plan = affordable_plan.id
        
        logger.info(f"Plan generado: {affordable_plan.title} con {len(affordable_plan.actions)} acciones")
        return affordable_plan
    
    def execute_plan(self, plan: Plan) -> Dict[str, Any]:
        """
        Paso 4: Ejecuta acción (plan nuevo, archivo nuevo, revisión).
        
        Args:
            plan: Plan a ejecutar
            
        Returns:
            Resultado de la ejecución
        """
        execution_results = {
            "plan_id": plan.id,
            "actions_attempted": 0,
            "actions_completed": 0,
            "actions_failed": 0,
            "memories_created": 0,
            "discoveries": 0,
            "errors": [],
            "successes": []
        }
        
        for action in plan.actions:
            execution_results["actions_attempted"] += 1
            
            try:
                # Verificar energía antes de cada acción
                operation_type = self.planner.action_energy_mapping.get(action.action_type)
                if not operation_type or not self.energy_manager.can_afford(operation_type):
                    logger.warning(f"Energía insuficiente para {action.description}")
                    execution_results["actions_failed"] += 1
                    continue
                
                # Ejecutar acción específica
                result = self._execute_action(action)
                
                if result.get("success", False):
                    execution_results["actions_completed"] += 1
                    execution_results["successes"].append(result)
                    
                    # Contabilizar resultados específicos
                    if result.get("memory_created"):
                        execution_results["memories_created"] += 1
                    if result.get("discovery_made"):
                        execution_results["discoveries"] += 1
                        
                else:
                    execution_results["actions_failed"] += 1
                    execution_results["errors"].append(result)
                
            except Exception as e:
                logger.error(f"Error ejecutando acción {action.description}: {e}")
                execution_results["actions_failed"] += 1
                execution_results["errors"].append({
                    "action": action.description,
                    "error": str(e),
                    "type": "execution_exception"
                })
        
        # Actualizar estadísticas del estado
        self.state.errors_in_session += execution_results["actions_failed"]
        self.state.successes_in_session += execution_results["actions_completed"]
        self.state.discoveries_in_session += execution_results["discoveries"]
        
        success_rate = (execution_results["actions_completed"] / 
                       execution_results["actions_attempted"]) if execution_results["actions_attempted"] > 0 else 0
        
        logger.info(f"Ejecución completada: {execution_results['actions_completed']}/{execution_results['actions_attempted']} acciones exitosas")
        
        return execution_results
    
    def _execute_action(self, action) -> Dict[str, Any]:
        """
        Ejecuta una acción específica del plan.
        
        Args:
            action: Acción a ejecutar
            
        Returns:
            Resultado de la ejecución
        """
        action_type = action.action_type
        
        # Mapear acción a operación energética
        operation_type = self.planner.action_energy_mapping.get(action_type)
        if not operation_type:
            return {"success": False, "error": "Tipo de acción no reconocido"}
        
        # Consumir energía
        if not self.energy_manager.consume_energy(operation_type, action.description):
            return {"success": False, "error": "Energía insuficiente"}
        
        result = {"success": True, "action_type": action_type.value}
        
        try:
            if action_type == ActionType.EXPLORE:
                # Búsqueda en memoria vectorial
                query = action.parameters.get("query", "exploración general")
                k = action.parameters.get("k", 5)
                search_results = self.vector_memory.semantic_search(query, k=k)
                
                result["search_results"] = len(search_results)
                result["insights"] = [r.node.summary for r in search_results[:3]]
                
            elif action_type == ActionType.LEARN:
                # Crear nueva memoria
                memory_content = f"Experiencia registrada en ciclo {self.state.cycle_count}"
                discovery_type = action.parameters.get("discovery_type", "general")
                success_score = action.parameters.get("success_score", 0.5)
                
                new_memory = self.tree_memory.create_memory(
                    summary=f"Aprendizaje: {action.description}",
                    content=memory_content,
                    tags=["aprendizaje", discovery_type, f"ciclo_{self.state.cycle_count}"],
                    success_score=success_score
                )
                
                if new_memory:
                    self.vector_memory.add_memory_to_index(new_memory)
                    result["memory_created"] = True
                    result["memory_id"] = new_memory.id
                
            elif action_type == ActionType.CONSOLIDATE:
                # Consolidar memoria
                # Buscar rama con más nodos para consolidar
                memory_stats = self.tree_memory.get_memory_stats()
                if memory_stats["total_nodes"] > 10:
                    # Consolidar rama de errores por defecto
                    consolidation_result = self.tree_memory.consolidate_branch("errors")
                    result["nodes_removed"] = consolidation_result.get("nodes_removed", 0)
                    result["efficiency_gain"] = consolidation_result.get("efficiency_gain", 0)
                
            elif action_type == ActionType.CONSULT_TUTOR:
                # Consulta REAL al tutor seguro
                self.state.last_tutor_consultation = datetime.now()
                
                # Obtener orientación basada en situación actual
                situation_str = self.state.current_situation.value if self.state.current_situation else "exploration"
                guidance = self.tutor.provide_guidance(situation_str, action.parameters)
                
                result["tutor_consulted"] = True
                result["guidance_received"] = guidance.guidance
                result["safe_commands"] = guidance.safe_commands
                result["learning_tip"] = guidance.learning_tip
                result["safety_score"] = guidance.safety_score
                
                # Ejecutar un comando sugerido del tutor
                if guidance.safe_commands:
                    cmd_result = self.tutor.execute_safe_command(guidance.safe_commands[0])
                    result["command_executed"] = guidance.safe_commands[0]
                    result["command_output"] = cmd_result["output"][:200]  # Limitar output
                
                # Crear memoria detallada de la consulta
                tutor_memory = self.tree_memory.create_memory(
                    summary=f"Tutor Linux: {guidance.learning_tip}",
                    content=f"Orientación: {guidance.guidance}\nComandos seguros: {', '.join(guidance.safe_commands[:3])}\nTip: {guidance.learning_tip}",
                    tags=["tutor", "linux", "aprendizaje", "seguro"],
                    success_score=guidance.safety_score
                )
                
                if tutor_memory:
                    self.vector_memory.add_memory_to_index(tutor_memory)
                    result["memory_created"] = True
                
            elif action_type == ActionType.EXECUTE:
                # Simular ejecución de script/comando
                result["execution_simulated"] = True
                result["output"] = "Ejecución simulada exitosa"
                
            elif action_type == ActionType.OPTIMIZE:
                # Optimizar componentes internos
                result["optimization_applied"] = True
                result["improvement"] = "Eficiencia mejorada"
                
            elif action_type == ActionType.REPLICATE:
                # Simular auto-replicación
                result["replication_initiated"] = True
                result["new_variant"] = f"evolutio_variant_{int(time.time())}"
                
            else:
                result["success"] = False
                result["error"] = f"Acción {action_type} no implementada"
                
        except Exception as e:
            result["success"] = False
            result["error"] = str(e)
            logger.error(f"Error en ejecución de {action_type}: {e}")
        
        return result
    
    def register_experience(self, cycle_result: Dict[str, Any]):
        """
        Paso 5: Registra experiencia como nuevo nodo en árbol.
        
        Args:
            cycle_result: Resultado del ciclo para registrar
        """
        if not self.energy_manager.can_afford(OperationType.CREATE_MEMORY_NODE):
            logger.warning("Energía insuficiente para registrar experiencia del ciclo")
            return
        
        # Determinar categoría de la experiencia
        if cycle_result.get("errors"):
            parent_category = "errors"
            success_score = 0.3
        elif cycle_result.get("discoveries", 0) > 0:
            parent_category = "knowledge"
            success_score = 0.9
        elif cycle_result.get("actions_completed", 0) > cycle_result.get("actions_failed", 0):
            parent_category = "successes"
            success_score = 0.7
        else:
            parent_category = "strategies"
            success_score = 0.5
        
        # Crear memoria del ciclo
        cycle_summary = f"Ciclo {self.state.cycle_count}: {self.state.current_situation.value}"
        cycle_content = f"""Resultado del ciclo de vida:
- Acciones completadas: {cycle_result.get('actions_completed', 0)}
- Acciones fallidas: {cycle_result.get('actions_failed', 0)}
- Memorias creadas: {cycle_result.get('memories_created', 0)}
- Descubrimientos: {cycle_result.get('discoveries', 0)}
- Situación: {self.state.current_situation.value}
- Energía consumida: {20 - self.energy_manager.current_energy}"""
        
        cycle_memory = self.tree_memory.create_memory(
            summary=cycle_summary,
            content=cycle_content,
            tags=["ciclo", self.state.current_situation.value, f"ciclo_{self.state.cycle_count}"],
            parent_id=parent_category,
            success_score=success_score
        )
        
        if cycle_memory:
            self.vector_memory.add_memory_to_index(cycle_memory)
            self.energy_manager.consume_energy(
                OperationType.CREATE_MEMORY_NODE,
                f"Registrando experiencia del ciclo {self.state.cycle_count}"
            )
            logger.info(f"Experiencia del ciclo {self.state.cycle_count} registrada")
    
    def adapt_and_evolve(self, cycle_result: Dict[str, Any]):
        """
        Paso 6: Se adapta, poda o refuerza según resultado.
        
        Args:
            cycle_result: Resultado del ciclo para adaptación
        """
        success_rate = (cycle_result.get("actions_completed", 0) / 
                       max(cycle_result.get("actions_attempted", 1), 1))
        
        # Ajustar nivel de confusión
        if cycle_result.get("errors"):
            self.state.confusion_level = min(1.0, self.state.confusion_level + 0.1)
        else:
            self.state.confusion_level = max(0.0, self.state.confusion_level - 0.05)
        
        # Ajustar tasa de aprendizaje
        if success_rate > 0.8:
            self.state.learning_rate = min(2.0, self.state.learning_rate * 1.1)
        elif success_rate < 0.3:
            self.state.learning_rate = max(0.5, self.state.learning_rate * 0.9)
        
        # Consideraciones evolutivas
        if success_rate > 0.9 and self.state.cycle_count > 10:
            if self.energy_manager.can_afford(OperationType.SELF_CLONE):
                logger.info("Considerando auto-replicación por alto rendimiento")
                # En implementación completa, esto activaría el replicator
        
        logger.debug(f"Adaptación completada: confusión={self.state.confusion_level:.2f}, aprendizaje={self.state.learning_rate:.2f}")
    
    def run_cycle(self) -> CycleResult:
        """
        Ejecuta un ciclo completo de vida del agente.
        
        Returns:
            Resultado del ciclo
        """
        cycle_start = time.time()
        self.state.cycle_count += 1
        
        logger.info(f"=== Iniciando Ciclo {self.state.cycle_count} ===")
        
        try:
            # 1. Observar entorno
            observations = self.observe_environment()
            
            # 2. Evaluar situación
            situation = self.evaluate_situation(observations)
            
            # 3. Decidir y planificar
            plan = self.decide_and_plan(situation, observations)
            
            if not plan:
                # Ciclo sin acciones disponibles
                return CycleResult(
                    cycle_id=self.state.cycle_count,
                    duration=time.time() - cycle_start,
                    actions_executed=0,
                    energy_consumed=0,
                    situation_detected=situation,
                    plan_success=False,
                    memories_created=0,
                    errors_encountered=1,
                    new_discoveries=0
                )
            
            # 4. Ejecutar plan
            execution_result = self.execute_plan(plan)
            
            # 5. Registrar experiencia
            self.register_experience(execution_result)
            
            # 6. Adaptarse y evolucionar
            self.adapt_and_evolve(execution_result)
            
            # Crear resultado del ciclo
            cycle_duration = time.time() - cycle_start
            energy_consumed = 20 - self.energy_manager.current_energy
            
            cycle_result = CycleResult(
                cycle_id=self.state.cycle_count,
                duration=cycle_duration,
                actions_executed=execution_result.get("actions_completed", 0),
                energy_consumed=energy_consumed,
                situation_detected=situation,
                plan_success=execution_result.get("actions_completed", 0) > 0,
                memories_created=execution_result.get("memories_created", 0),
                errors_encountered=execution_result.get("actions_failed", 0),
                new_discoveries=execution_result.get("discoveries", 0)
            )
            
            self.cycle_results.append(cycle_result)
            
            # Actualizar estado general
            self.state.total_runtime += cycle_duration / 60  # convertir a minutos
            self.state.last_activity = datetime.now()
            
            logger.info(f"Ciclo {self.state.cycle_count} completado en {cycle_duration:.2f}s")
            
            return cycle_result
            
        except Exception as e:
            logger.error(f"Error en ciclo {self.state.cycle_count}: {e}")
            return CycleResult(
                cycle_id=self.state.cycle_count,
                duration=time.time() - cycle_start,
                actions_executed=0,
                energy_consumed=0,
                situation_detected=SituationType.ERROR,
                plan_success=False,
                memories_created=0,
                errors_encountered=1,
                new_discoveries=0
            )
        
        finally:
            # Avanzar ciclo de aprendizaje evolutivo
            self.vector_memory.advance_learning_cycle(self.state.cycle_count)
            
            # Restaurar energía para el próximo ciclo
            self.energy_manager.reset_cycle()
    
    def _enter_sleep_cycle(self):
        """Ejecuta ciclo de sueño completo con consolidación y creatividad"""
        logger.info("🌙 Entrando en ciclo de sueño...")
        
        # Ejecutar ciclo completo de sueño
        dream_result = self.sleep_cycle.full_sleep_cycle()
        
        # Actualizar estado del agente
        self.last_sleep_time = datetime.now()
        
        # Crear memoria del sueño
        dream_memory = self.tree_memory.create_memory(
            summary=f"Ciclo de sueño: {dream_result.dreams_created} sueños, {dream_result.insights_generated} insights",
            content=f"Consolidación: {dream_result.memories_purged} memorias purgadas, {dream_result.memories_consolidated} consolidadas. Creatividad: {dream_result.creativity_score:.2f}",
            tags=["sueño", "consolidación", "creatividad", "rem"],
            success_score=dream_result.creativity_score
        )
        
        if dream_memory:
            self.vector_memory.add_memory_to_index(dream_memory)
    
    def _enter_intelligent_sleep_cycle(self, dream_schedule: DreamSchedule):
        """Ejecuta ciclo de sueño inteligente usando planificación optimizada"""
        logger.info(f"🌙 Entrando en ciclo de sueño inteligente: {dream_schedule.trigger.value} (prioridad: {dream_schedule.priority.value})")
        
        start_time = datetime.now()
        
        # Ejecutar ciclo completo de sueño
        dream_result = self.sleep_cycle.full_sleep_cycle()
        
        # Calcular duración real
        actual_duration = (datetime.now() - start_time).total_seconds()
        
        # Registrar resultado en el planificador para aprendizaje
        self.dream_planner.record_dream_outcome(
            dream_schedule=dream_schedule,
            actual_duration=actual_duration,
            dreams_created=dream_result.dreams_created,
            insights_generated=dream_result.insights_generated,
            memories_consolidated=dream_result.memories_consolidated,
            memories_purged=dream_result.memories_purged
        )
        
        # Actualizar estado del agente
        self.last_sleep_time = datetime.now()
        
        # Crear memoria del sueño con información de planificación
        dream_memory = self.tree_memory.create_memory(
            summary=f"Sueño planificado: {dream_schedule.trigger.value} → {dream_result.dreams_created} sueños, {dream_result.insights_generated} insights",
            content=f"Trigger: {dream_schedule.trigger.value}, Prioridad: {dream_schedule.priority.value}. Consolidación: {dream_result.memories_purged} purgadas, {dream_result.memories_consolidated} consolidadas. Creatividad: {dream_result.creativity_score:.2f}. Duración real: {actual_duration:.2f}s vs estimada: {dream_schedule.estimated_duration:.2f}s",
            tags=["sueño", "planificado", dream_schedule.trigger.value, dream_schedule.priority.value, "consolidación", "creatividad"],
            success_score=dream_result.creativity_score
        )
        
        if dream_memory:
            self.vector_memory.add_memory_to_index(dream_memory)
        
        # Guardar sueños en archivo
        dream_file = self.base_directory / "logs" / f"{self.agent_id}_dreams.json"
        self.sleep_cycle.save_dreams_to_file(str(dream_file))
        
        logger.info(f"🌅 Despertar: {dream_result.dreams_created} sueños creados, {dream_result.insights_generated} insights generados")
    
    def run_autonomous(self, max_cycles: int = 100, cycle_delay: float = 1.0):
        """
        Ejecuta el agente de forma autónoma por un número específico de ciclos.
        
        Args:
            max_cycles: Número máximo de ciclos a ejecutar
            cycle_delay: Pausa entre ciclos en segundos
        """
        logger.info(f"Iniciando ejecución autónoma: {max_cycles} ciclos máx, {cycle_delay}s delay")
        
        self.running = True
        
        try:
            for cycle in range(max_cycles):
                if not self.running:
                    break
                
                # Verificar si es momento de soñar usando planificación inteligente
                should_dream, dream_schedule = self.dream_planner.should_dream(
                    current_cycle=cycle,
                    errors_recent=self.state.errors_in_session,
                    successes_recent=self.state.successes_in_session,
                    confusion_level=self.state.confusion_level
                )
                
                if should_dream and dream_schedule:
                    self._enter_intelligent_sleep_cycle(dream_schedule)
                    self.cycles_since_last_sleep = 0
                    # Regenerar energía después del sueño
                    self.energy_manager.reset_cycle()
                    time.sleep(cycle_delay * 2)  # Dormir más tiempo después del sueño
                    continue
                
                # Ejecutar ciclo normal
                result = self.run_cycle()
                self.cycles_since_last_sleep += 1
                
                # Log de progreso
                if cycle % 10 == 0 or result.errors_encountered > 0:
                    self.log_status()
                
                # Pausa entre ciclos
                if cycle_delay > 0:
                    time.sleep(cycle_delay)
        
        except KeyboardInterrupt:
            logger.info("Ejecución interrumpida por usuario")
        
        finally:
            self.running = False
            self.save_state()
            logger.info("Ejecución autónoma finalizada")
    
    def stop(self):
        """Detiene la ejecución autónoma del agente"""
        self.running = False
        logger.info("Solicitud de detención enviada")
    
    def log_status(self):
        """Registra el estado actual del agente"""
        energy_status = self.energy_manager.get_energy_status()
        memory_stats = self.tree_memory.get_memory_stats()
        
        logger.info(f"""Estado del Agente {self.agent_id}:
- Ciclos: {self.state.cycle_count}
- Runtime: {self.state.total_runtime:.1f} min
- Situación: {self.state.current_situation.value}
- Energía: {energy_status['current_energy']}/{energy_status['max_energy']}
- Memorias: {memory_stats['total_nodes']}
- Errores/Éxitos: {self.state.errors_in_session}/{self.state.successes_in_session}
- Confusión: {self.state.confusion_level:.2f}
- Aprendizaje: {self.state.learning_rate:.2f}""")
    
    def save_state(self):
        """Guarda el estado persistente del agente"""
        state_file = self.base_directory / 'seeds' / f'{self.agent_id}_state.json'
        
        state_data = {
            "state": asdict(self.state),
            "cycle_results": [asdict(result) for result in self.cycle_results[-50:]],  # Últimos 50
            "timestamp": datetime.now().isoformat()
        }
        
        with open(state_file, 'w', encoding='utf-8') as f:
            json.dump(state_data, f, indent=2, default=str)
        
        # Guardar memoria
        memory_file = self.base_directory / 'memory' / f'{self.agent_id}_tree_memory.json'
        self.tree_memory.save_to_file(str(memory_file))
        
        # Guardar índice vectorial
        vector_dir = self.base_directory / 'memory' / 'vector_index'
        self.vector_memory.save_index(str(vector_dir))
        
        logger.info(f"Estado del agente guardado en {state_file}")
    
    def load_state(self, state_file: str = None):
        """Carga el estado persistente del agente"""
        if not state_file:
            state_file = self.base_directory / 'seeds' / f'{self.agent_id}_state.json'
        
        try:
            with open(state_file, 'r', encoding='utf-8') as f:
                state_data = json.load(f)
            
            # Restaurar estado básico
            state_dict = state_data["state"]
            self.state.cycle_count = state_dict["cycle_count"]
            self.state.total_runtime = state_dict["total_runtime"]
            self.state.errors_in_session = state_dict["errors_in_session"]
            self.state.successes_in_session = state_dict["successes_in_session"]
            self.state.confusion_level = state_dict["confusion_level"]
            self.state.learning_rate = state_dict["learning_rate"]
            
            # Cargar memoria
            memory_file = self.base_directory / 'memory' / f'{self.agent_id}_tree_memory.json'
            if memory_file.exists():
                self.tree_memory.load_from_file(str(memory_file))
            
            # Cargar índice vectorial
            vector_dir = self.base_directory / 'memory' / 'vector_index'
            self.vector_memory.load_index(str(vector_dir))
            
            logger.info(f"Estado del agente cargado desde {state_file}")
            
        except Exception as e:
            logger.warning(f"No se pudo cargar estado: {e}")
    
    def _time_since_last_tutor(self) -> float:
        """Calcula tiempo desde última consulta al tutor en minutos"""
        if not self.state.last_tutor_consultation:
            return 999.0  # Valor alto si nunca consultó
        
        delta = datetime.now() - self.state.last_tutor_consultation
        return delta.total_seconds() / 60
    
    def get_agent_summary(self) -> Dict[str, Any]:
        """Obtiene resumen completo del estado del agente"""
        return {
            "agent_info": {
                "id": self.agent_id,
                "version": self.version,
                "cycles_completed": self.state.cycle_count,
                "total_runtime_minutes": self.state.total_runtime,
                "current_situation": self.state.current_situation.value
            },
            "performance": {
                "errors_in_session": self.state.errors_in_session,
                "successes_in_session": self.state.successes_in_session,
                "discoveries_in_session": self.state.discoveries_in_session,
                "confusion_level": self.state.confusion_level,
                "learning_rate": self.state.learning_rate
            },
            "resources": {
                "energy_status": self.energy_manager.get_energy_status(),
                "memory_stats": self.tree_memory.get_memory_stats(),
                "vector_stats": self.vector_memory.get_stats()
            },
            "dreams": self.sleep_cycle.get_dream_summary(),
            "dream_planner": self.dream_planner.get_planner_stats(),
            "recent_cycles": [asdict(result) for result in self.cycle_results[-5:]]  # Últimos 5 ciclos
        }


def main():
    """Función principal para ejecutar Evolutio"""
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    print("🧠 Evolutio - Agente de Aprendizaje Evolutivo Autónomo")
    print("Versión 0.1 - Modo Incubadora")
    print("="*60)
    
    # Crear agente
    agent = EvolutioAgent(agent_id="evolutio_baby_001")
    
    try:
        # Intentar cargar estado previo
        agent.load_state()
        
        # Ejecutar modo autónomo
        print(f"Iniciando agente {agent.agent_id}...")
        agent.log_status()
        
        # Observar sistema de sueños cognitivos
        print("🌙 Activando sistema de sueños cognitivos...")
        print("   Observando consolidación de memorias y creatividad")
        agent.run_autonomous(max_cycles=40, cycle_delay=0.2)
        
    except KeyboardInterrupt:
        print("⏹️  Deteniendo agente...")
    
    finally:
        # Mostrar resumen final
        print("📊 Resumen Final:")
        summary = agent.get_agent_summary()
        
        print(f"Ciclos completados: {summary['agent_info']['cycles_completed']}")
        print(f"Runtime total: {summary['agent_info']['total_runtime_minutes']:.1f} min")
        print(f"Éxitos/Errores: {summary['performance']['successes_in_session']}/{summary['performance']['errors_in_session']}")
        print(f"Memorias creadas: {summary['resources']['memory_stats']['total_nodes']}")
        print(f"Nivel de confusión: {summary['performance']['confusion_level']:.2f}")
        
        # Guardar estado final
        agent.save_state()
        print(f"💾 Estado guardado. Agente {agent.agent_id} en hibernación.")


if __name__ == "__main__":
    main()