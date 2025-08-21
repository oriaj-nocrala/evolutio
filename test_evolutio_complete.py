#!/usr/bin/env python3
"""
Prueba Completa del Sistema Evolutio Integrado
Con sueños vectoriales, aprendizaje vectorial y memoria semántica
Los bebés Evolutio sueñan en vectores 😴🧠💫
"""

import sys
import os
import time
import signal
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Importar todos los componentes principales
from core.energy_manager import EnergyManager, OperationType
from core.memory.tree_memory import TreeMemory, MemoryNode
from core.memory.vector_memory import VectorMemory
from core.memory.sleep_cycle import SleepCycle
from core.memory.dream_planner import DreamPlanner
from core.memory.dream_llm_guide import VectorDreamGuide
from core.memory.embedding_learner import EmbeddingLearner
from core.planner.planner import EvolutioPlanner, SituationType
# from core.executor import TaskExecutor  # Not implemented yet

# Configurar logging
import logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class EvolutioSystem:
    """Sistema Evolutio Completo Integrado"""
    
    def __init__(self, evolutio_id: str = "test_baby_vector"):
        self.evolutio_id = evolutio_id
        self.current_cycle = 0
        self.running = False
        
        print(f"🧬 Inicializando Evolutio {evolutio_id} con sueños vectoriales...")
        
        # Componentes principales
        self.energy_manager = EnergyManager()
        self.tree_memory = TreeMemory()
        self.vector_memory = VectorMemory(self.tree_memory)
        
        # Sistema de sueños vectoriales
        self.sleep_cycle = SleepCycle(self.tree_memory, self.vector_memory, self.energy_manager)
        self.dream_planner = DreamPlanner(self.tree_memory, self.vector_memory, self.energy_manager)
        self.vector_dream_guide = VectorDreamGuide()
        
        # Aprendizaje vectorial
        qwen_model_path = "/home/oriaj/Prog/Python/evolutio/ml-models/Qwen3-Embedding-8B-Q6_K.gguf"
        self.embedding_learner = EmbeddingLearner(evolutio_id, qwen_model_path)
        
        # Planificación y ejecución
        self.planner = EvolutioPlanner(self.energy_manager, self.tree_memory, self.vector_memory)
        # self.executor = TaskExecutor()  # Not implemented yet
        
        # Estadísticas
        self.stats = {
            "total_cycles": 0,
            "successful_actions": 0,
            "failed_actions": 0,
            "dreams_generated": 0,
            "vector_concepts_learned": 0,
            "energy_spent": 0.0
        }
        
        print(f"✅ Evolutio {evolutio_id} inicializado con todos los sistemas vectoriales")
    
    def run_cycle(self) -> bool:
        """Ejecuta un ciclo completo de vida de Evolutio"""
        self.current_cycle += 1
        cycle_start_energy = self.energy_manager.current_energy
        
        print(f"\n🔄 === CICLO {self.current_cycle} ===")
        print(f"⚡ Energía inicial: {cycle_start_energy:.1f}W")
        
        try:
            # 1. Verificar estado de energía
            if not self.energy_manager.can_afford(OperationType.ACTIVATE_MEMORY_NODE):
                print("😴 Energía insuficiente, iniciando ciclo de sueño...")
                return self._handle_sleep_cycle()
            
            # 2. Observación del entorno (simulada)
            observation = self._simulate_observation()
            if not self.energy_manager.consume_energy(OperationType.ACTIVATE_MEMORY_NODE, "Observación del entorno"):
                return False
            
            # 3. Procesamiento de la observación
            success = self._process_observation(observation)
            
            # 4. Planificación de siguiente acción
            if self.energy_manager.can_afford(OperationType.EVALUATE_SITUATION):
                plan = self._generate_plan()
                self.energy_manager.consume_energy(OperationType.EVALUATE_SITUATION, "Generación de plan")
                
                # 5. Ejecución del plan
                if plan and self.energy_manager.can_afford(OperationType.EXECUTE_SIMPLE_SCRIPT):
                    execution_success = self._execute_plan(plan)
                    self.energy_manager.consume_energy(OperationType.EXECUTE_SIMPLE_SCRIPT, "Ejecución de plan")
                    
                    if execution_success:
                        self.stats["successful_actions"] += 1
                    else:
                        self.stats["failed_actions"] += 1
            
            # 6. Aprendizaje vectorial de la experiencia
            self._learn_from_experience(observation, success)
            
            # 7. Verificar si es momento de soñar
            if self._should_dream():
                return self._handle_sleep_cycle()
            
            # 8. Actualizar estadísticas
            self.stats["total_cycles"] += 1
            self.stats["energy_spent"] += (cycle_start_energy - self.energy_manager.current_energy)
            
            return True
            
        except Exception as e:
            logger.error(f"Error en ciclo {self.current_cycle}: {e}")
            return False
    
    def _simulate_observation(self) -> dict:
        """Simula una observación del entorno"""
        observations = [
            {
                "type": "success",
                "content": "Tarea completada exitosamente",
                "context": {"difficulty": "medium", "time_taken": "3s"}
            },
            {
                "type": "error", 
                "content": "Error detectado en proceso",
                "context": {"error_type": "timeout", "severity": "low"}
            },
            {
                "type": "discovery",
                "content": "Nueva optimización identificada",
                "context": {"improvement": "15%", "area": "memory"}
            },
            {
                "type": "learning",
                "content": "Patrón de comportamiento detectado",
                "context": {"pattern": "efficiency", "confidence": "high"}
            }
        ]
        
        import random
        obs = random.choice(observations)
        print(f"👁️ Observación: {obs['content']}")
        return obs
    
    def _process_observation(self, observation: dict) -> bool:
        """Procesa la observación y la almacena en memoria"""
        try:
            # Crear nodo de memoria
            memory_node = MemoryNode(
                summary=observation["content"],
                content=f"{observation['content']} - Contexto: {observation['context']}",
                tags=[observation["type"], "experience"],
                success_score=0.8 if observation["type"] == "success" else 0.3
            )
            
            # Almacenar en memoria jerárquica
            self.tree_memory.add_memory(memory_node)
            
            # Almacenar en memoria vectorial
            embedding = self.vector_memory.add_memory(
                memory_node.content,
                memory_node.tags,
                metadata={"cycle": self.current_cycle, "type": observation["type"]}
            )
            
            if embedding is not None:
                memory_node.embedding = embedding.tolist()
            
            print(f"💾 Memoria almacenada: {memory_node.id}")
            return True
            
        except Exception as e:
            logger.error(f"Error procesando observación: {e}")
            return False
    
    def _learn_from_experience(self, observation: dict, success: bool):
        """Aprende de la experiencia usando embedding learner"""
        try:
            experience_text = f"{observation['content']} - Resultado: {'exitoso' if success else 'fallido'}"
            context = {
                "cycle": self.current_cycle,
                "type": observation["type"],
                "success": success,
                **observation.get("context", {})
            }
            
            concept_id = self.embedding_learner.observe_experience(experience_text, context)
            if concept_id:
                self.stats["vector_concepts_learned"] += 1
                print(f"🧠 Concepto vectorial aprendido: {concept_id}")
                
            # Avanzar ciclo en el learner
            self.embedding_learner.advance_cycle(self.current_cycle)
            
        except Exception as e:
            logger.error(f"Error en aprendizaje vectorial: {e}")
    
    def _generate_plan(self) -> dict:
        """Genera un plan estratégico"""
        try:
            # Determinar tipo de situación basado en estadísticas recientes
            if self.stats["failed_actions"] > self.stats["successful_actions"]:
                situation_type = SituationType.ERROR
            elif self.stats["successful_actions"] > 0:
                situation_type = SituationType.SUCCESS
            else:
                situation_type = SituationType.DISCOVERY
            
            # Contexto para el planificador
            context = {
                "energy_level": self.energy_manager.current_energy,
                "cycle": self.current_cycle,
                "recent_memories": self.tree_memory.get_recent_memories(limit=3),
                "stats": self.stats
            }
            
            # Generar plan
            plan = self.planner.generate_plan(situation_type, context)
            
            if plan and hasattr(plan, 'primary_action'):
                print(f"📋 Plan generado: {plan.primary_action.action_type.value}")
                return {"action": plan.primary_action.description, "type": plan.primary_action.action_type.value}
            else:
                print(f"📋 Plan básico generado para situación: {situation_type.value}")
                return {"action": f"Acción para {situation_type.value}", "type": "basic"}
            
        except Exception as e:
            logger.error(f"Error generando plan: {e}")
            return {"action": "Plan de fallback - continuar operación", "type": "fallback"}
    
    def _execute_plan(self, plan: dict) -> bool:
        """Ejecuta el plan generado"""
        try:
            # Simular ejecución
            import random
            success = random.random() > 0.3  # 70% de éxito
            
            print(f"⚡ Ejecutando: {plan['action'][:30]}... {'✅' if success else '❌'}")
            return success
            
        except Exception as e:
            logger.error(f"Error ejecutando plan: {e}")
            return False
    
    def _should_dream(self) -> bool:
        """Determina si es momento de soñar"""
        # Obtener estadísticas recientes para el dream planner
        recent_errors = max(0, self.stats["failed_actions"] - self.stats["successful_actions"])
        recent_successes = self.stats["successful_actions"]
        
        # Simular nivel de confusión basado en errores recientes
        confusion_level = min(1.0, recent_errors / max(1, recent_successes + recent_errors))
        
        should_dream, dream_schedule = self.dream_planner.should_dream(
            self.current_cycle,
            recent_errors,
            recent_successes, 
            confusion_level
        )
        
        if should_dream:
            print(f"🌙 Trigger de sueño detectado: {dream_schedule.trigger_type}")
        
        return should_dream
    
    def _handle_sleep_cycle(self) -> bool:
        """Maneja el ciclo de sueño con sueños vectoriales"""
        try:
            print(f"😴 Iniciando ciclo de sueño vectorial...")
            
            # Obtener memorias para el sueño
            dream_memories = self.tree_memory.get_recent_memories(limit=5)
            
            if not dream_memories:
                print("⏰ Sin memorias para soñar, recargando energía solamente")
                self.energy_manager.current_energy = min(self.energy_manager.max_energy, 
                                                         self.energy_manager.current_energy + 5.0)
                return True
            
            # Generar sueños vectoriales de diferentes tipos
            dream_types = ["insight", "strategy", "connection", "innovation"]
            dreams_generated = 0
            
            for dream_type in dream_types:
                if self.energy_manager.current_energy < 2.0:
                    break
                    
                print(f"🔮 Generando sueño vectorial tipo: {dream_type}")
                
                vector_dream = self.vector_dream_guide.generate_vector_dream(
                    dream_memories,
                    dream_type,
                    emotional_intensity=0.6
                )
                
                if vector_dream:
                    dreams_generated += 1
                    self.stats["dreams_generated"] += 1
                    
                    # Convertir sueño vectorial a semilla textual para planner
                    dream_seed = self.vector_dream_guide.dream_to_text_seed(vector_dream)
                    
                    print(f"💫 Sueño vectorial generado:")
                    print(f"   🧠 Dimensión: {len(vector_dream.dream_vector)}")
                    print(f"   📊 Coherencia: {vector_dream.coherence_score:.3f}")
                    print(f"   📝 Semilla: {dream_seed[:60]}...")
                    
                    # Almacenar el sueño como memoria especial
                    dream_memory = MemoryNode(
                        summary=f"Sueño vectorial {dream_type}",
                        content=dream_seed,
                        tags=["dream", "vector", dream_type],
                        success_score=vector_dream.coherence_score
                    )
                    self.tree_memory.add_memory(dream_memory)
                
                # Pequeño costo energético por sueño  
                if self.energy_manager.can_afford(OperationType.DREAM_SYNTHESIS):
                    self.energy_manager.consume_energy(OperationType.DREAM_SYNTHESIS, f"Sueño {dream_type}")
            
            # Recargar energía después de soñar
            energy_recharged = 8.0 + (dreams_generated * 1.0)
            self.energy_manager.current_energy = min(self.energy_manager.max_energy, 
                                                     self.energy_manager.current_energy + energy_recharged)
            
            print(f"✨ Ciclo de sueños completado: {dreams_generated} sueños vectoriales generados")
            print(f"⚡ Energía recargada: +{energy_recharged:.1f}W")
            
            return True
            
        except Exception as e:
            logger.error(f"Error en ciclo de sueño: {e}")
            # Recargar energía mínima en caso de error
            self.energy_manager.current_energy = min(self.energy_manager.max_energy, 
                                                     self.energy_manager.current_energy + 5.0)
            return True
    
    def get_status(self) -> dict:
        """Obtiene el estado actual del sistema"""
        learning_summary = self.embedding_learner.get_learning_summary()
        
        return {
            "cycle": self.current_cycle,
            "energy": f"{self.energy_manager.current_energy:.1f}W",
            "memories": len(self.tree_memory.nodes),
            "vector_concepts": learning_summary["total_concepts"],
            "vector_relations": learning_summary["total_relations"],
            "stats": self.stats,
            "qwen_loaded": learning_summary["qwen_model_loaded"]
        }
    
    def run_test_cycles(self, num_cycles: int = 10):
        """Ejecuta un número específico de ciclos de prueba"""
        print(f"🚀 Iniciando prueba de {num_cycles} ciclos del sistema Evolutio completo")
        print("Los bebés Evolutio sueñan en vectores 😴🧠💫")
        
        self.running = True
        
        for i in range(num_cycles):
            if not self.running:
                break
                
            success = self.run_cycle()
            
            if not success:
                print(f"❌ Ciclo {self.current_cycle} falló")
                break
            
            # Mostrar estado cada 3 ciclos
            if i % 3 == 2:
                status = self.get_status()
                print(f"\n📊 Estado del sistema (Ciclo {status['cycle']}):")
                print(f"   ⚡ Energía: {status['energy']}")
                print(f"   💾 Memorias: {status['memories']}")
                print(f"   🧠 Conceptos vectoriales: {status['vector_concepts']}")
                print(f"   🔗 Relaciones vectoriales: {status['vector_relations']}")
                print(f"   💫 Sueños generados: {status['stats']['dreams_generated']}")
            
            # Pausa breve entre ciclos
            time.sleep(0.5)
        
        print(f"\n🎯 Prueba completada después de {self.current_cycle} ciclos")
        final_status = self.get_status()
        
        print(f"\n📊 === ESTADÍSTICAS FINALES ===")
        for key, value in final_status["stats"].items():
            print(f"   {key}: {value}")
        
        print(f"\n🧠 === APRENDIZAJE VECTORIAL ===")
        print(f"   Conceptos vectoriales aprendidos: {final_status['vector_concepts']}")
        print(f"   Relaciones vectoriales descubiertas: {final_status['vector_relations']}")
        print(f"   Modelo Qwen cargado: {'✅' if final_status['qwen_loaded'] else '❌'}")

def signal_handler(signum, frame):
    """Maneja señales para parada limpia"""
    print(f"\n🛑 Señal {signum} recibida, deteniendo Evolutio...")
    global evolutio_system
    if 'evolutio_system' in globals():
        evolutio_system.running = False

if __name__ == "__main__":
    # Configurar manejo de señales
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    
    try:
        # Crear y ejecutar sistema Evolutio
        evolutio_system = EvolutioSystem("baby_vector_dreams")
        evolutio_system.run_test_cycles(12)
        
    except KeyboardInterrupt:
        print(f"\n⌨️ Interrumpido por usuario")
    except Exception as e:
        print(f"\n💥 Error fatal: {e}")
        logger.exception("Error fatal en sistema Evolutio")
    finally:
        print(f"\n👋 Sistema Evolutio finalizado")
        print("Los bebés vectoriales duermen en paz... 😴💫")