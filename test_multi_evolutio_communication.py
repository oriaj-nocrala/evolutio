#!/usr/bin/env python3
"""
Prueba de Sistema de Comunicación Multi-Agente Evolutio
Simula una colonia de bebés Evolutio conversando y aprendiendo juntos 👶🗣️🧠💫
"""

import sys
import os
import time
import threading
import signal
from pathlib import Path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from comms.vector_communication import VectorCommunicationProtocol, VectorConcept
from comms.collaborative_learning import CollaborativeLearningSystem
from comms.network_coordinator import EvolutioNetworkCoordinator
from core.memory.embedding_learner import EmbeddingLearner

# Configurar logging
import logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class EvolutioAgent:
    """Un agente Evolutio completo con capacidades de comunicación"""
    
    def __init__(self, agent_id: str):
        self.agent_id = agent_id
        self.running = False
        
        # Configurar directorios de comunicación
        self.comm_dir = Path(f"comms/{agent_id}")
        self.comm_dir.mkdir(parents=True, exist_ok=True)
        
        # Inicializar componentes
        qwen_model_path = "/home/oriaj/Prog/Python/evolutio/ml-models/Qwen3-Embedding-8B-Q6_K.gguf"
        
        try:
            self.embedding_learner = EmbeddingLearner(agent_id, qwen_model_path)
            self.communication = VectorCommunicationProtocol(agent_id, str(self.comm_dir))
            self.collaborative_learning = CollaborativeLearningSystem(
                agent_id, self.embedding_learner, self.communication
            )
        except Exception as e:
            logger.error(f"Error inicializando agente {agent_id}: {e}")
            # Crear versiones mock para testing sin modelo
            self.embedding_learner = None
            self.communication = VectorCommunicationProtocol(agent_id, str(self.comm_dir))
            self.collaborative_learning = None
        
        # Estado del agente
        self.personality = self._generate_personality()
        self.experience_level = 0
        self.cycle_count = 0
        
        # Threading
        self.agent_thread = None
        
        logger.info(f"🐣 Agente {agent_id} nacido con personalidad: {self.personality}")
    
    def _generate_personality(self) -> dict:
        """Genera una personalidad única para el agente"""
        import random
        
        personalities = [
            {"type": "curious", "traits": ["explorative", "questioning"], "specialization": "discovery"},
            {"type": "social", "traits": ["collaborative", "communicative"], "specialization": "networking"},
            {"type": "analytical", "traits": ["logical", "systematic"], "specialization": "problem_solving"},
            {"type": "creative", "traits": ["innovative", "artistic"], "specialization": "creativity"},
            {"type": "helpful", "traits": ["supportive", "teaching"], "specialization": "mentoring"}
        ]
        
        return random.choice(personalities)
    
    def start_agent(self):
        """Inicia la actividad del agente"""
        if self.running:
            return
        
        self.running = True
        self.agent_thread = threading.Thread(target=self._agent_lifecycle, daemon=True)
        self.agent_thread.start()
        logger.info(f"🚀 Agente {self.agent_id} iniciado")
    
    def stop_agent(self):
        """Detiene el agente"""
        self.running = False
        if self.agent_thread and self.agent_thread.is_alive():
            self.agent_thread.join(timeout=2)
        logger.info(f"🛑 Agente {self.agent_id} detenido")
    
    def _agent_lifecycle(self):
        """Ciclo de vida principal del agente"""
        last_communication = time.time()
        last_learning = time.time()
        
        while self.running:
            try:
                self.cycle_count += 1
                
                # 1. Verificar mensajes entrantes
                messages = self.communication.check_messages()
                if messages:
                    logger.info(f"📬 {self.agent_id} recibió {len(messages)} mensajes")
                    
                    # Procesar mensajes para aprendizaje colaborativo
                    if self.collaborative_learning:
                        learning_summary = self.collaborative_learning.process_incoming_messages(messages)
                        if learning_summary["concepts_learned"] > 0:
                            logger.info(f"🧠 {self.agent_id} aprendió {learning_summary['concepts_learned']} conceptos nuevos")
                
                # 2. Actividad social periódica
                if time.time() - last_communication > 15:  # Cada 15 segundos
                    self._social_activity()
                    last_communication = time.time()
                
                # 3. Aprendizaje autónomo
                if time.time() - last_learning > 10:  # Cada 10 segundos
                    self._autonomous_learning()
                    last_learning = time.time()
                
                # 4. Actualizar experiencia
                self.experience_level = max(self.cycle_count // 10, self.experience_level)
                
                time.sleep(2)  # Pausa entre ciclos
                
            except Exception as e:
                logger.error(f"Error en ciclo de vida de {self.agent_id}: {e}")
                time.sleep(5)
    
    def _social_activity(self):
        """Realiza actividad social según la personalidad"""
        import random
        
        # Lista de otros agentes posibles (simplificado)
        potential_contacts = [f"evolutio_baby_{i:03d}" for i in range(1, 6) if f"evolutio_baby_{i:03d}" != self.agent_id]
        
        if not potential_contacts:
            return
        
        personality_type = self.personality["type"]
        
        if personality_type == "social":
            # Los agentes sociales envían saludos frecuentemente
            if random.random() < 0.7:
                target = random.choice(potential_contacts)
                self.communication.send_greeting(target, {
                    "cycles_lived": self.cycle_count,
                    "personality": self.personality,
                    "experience": self.experience_level
                })
                logger.debug(f"👋 {self.agent_id} saludó a {target}")
        
        elif personality_type == "helpful":
            # Los agentes útiles comparten conocimiento
            if random.random() < 0.5 and self.embedding_learner and len(self.embedding_learner.concepts) > 0:
                # Compartir un concepto aleatorio
                concept_id = random.choice(list(self.embedding_learner.concepts.keys()))
                concept_data = self.embedding_learner.concepts[concept_id]
                
                vector_concept = VectorConcept(
                    id=concept_data.id,
                    name=concept_data.name or "Concepto útil",
                    embedding=concept_data.embedding,
                    strength=concept_data.strength,
                    tags=["compartido", "útil"],
                    creation_context=f"Compartido por agente {personality_type}",
                    usage_count=concept_data.usage_count,
                    success_rate=min(concept_data.strength, 1.0)
                )
                
                target = random.choice(potential_contacts)
                success = self.communication.send_concept(target, vector_concept, "¡Espero que te sea útil!")
                if success:
                    logger.debug(f"🎁 {self.agent_id} compartió concepto con {target}")
        
        elif personality_type == "curious":
            # Los agentes curiosos piden ayuda frecuentemente
            if random.random() < 0.6:
                problems = [
                    "¿Cómo puedo optimizar mi aprendizaje vectorial?",
                    "Necesito ayuda entendiendo conceptos complejos",
                    "¿Alguien sabe sobre técnicas de consolidación de memoria?",
                    "Busco estrategias para mejorar mis sueños creativos"
                ]
                problem = random.choice(problems)
                success = self.communication.request_help(problem)
                if success:
                    logger.debug(f"❓ {self.agent_id} pidió ayuda: {problem[:30]}...")
    
    def _autonomous_learning(self):
        """Aprendizaje autónomo del agente"""
        if not self.embedding_learner:
            return
        
        # Simular experiencia de aprendizaje basada en personalidad
        personality_type = self.personality["type"]
        
        experiences = {
            "curious": [
                "Exploré una nueva técnica de optimización",
                "Descubrí un patrón interesante en los datos",
                "Investigué conexiones entre conceptos aparentemente no relacionados"
            ],
            "analytical": [
                "Analicé sistemáticamente el problema paso a paso",
                "Desarrollé una metodología estructurada",
                "Optimicé el proceso utilizando análisis lógico"
            ],
            "creative": [
                "Generé una solución innovadora al problema",
                "Combiné ideas de manera creativa e inesperada",
                "Desarrollé una perspectiva artística única"
            ],
            "social": [
                "Aprendí de la interacción con otros agentes",
                "Desarrollé habilidades de comunicación efectiva",
                "Mejoré mi capacidad de colaboración"
            ],
            "helpful": [
                "Ayudé a otro agente con un problema complejo",
                "Compartí conocimiento valioso con la comunidad",
                "Desarrollé una técnica de enseñanza efectiva"
            ]
        }
        
        experience_texts = experiences.get(personality_type, ["Experiencia de aprendizaje general"])
        import random
        experience = random.choice(experience_texts)
        
        context = {
            "personality": personality_type,
            "cycle": self.cycle_count,
            "source": "autonomous_learning"
        }
        
        try:
            concept_id = self.embedding_learner.observe_experience(experience, context)
            if concept_id:
                logger.debug(f"🧠 {self.agent_id} aprendió: {experience[:40]}...")
        except Exception as e:
            logger.debug(f"Error en aprendizaje autónomo de {self.agent_id}: {e}")
    
    def get_status(self) -> dict:
        """Obtiene estado actual del agente"""
        status = {
            "agent_id": self.agent_id,
            "personality": self.personality,
            "experience_level": self.experience_level,
            "cycle_count": self.cycle_count,
            "running": self.running
        }
        
        # Agregar estadísticas de comunicación
        status["communication_stats"] = self.communication.get_communication_stats()
        
        # Agregar estadísticas de aprendizaje si están disponibles
        if self.embedding_learner:
            status["learning_stats"] = self.embedding_learner.get_learning_summary()
        
        if self.collaborative_learning:
            status["collaborative_stats"] = self.collaborative_learning.get_learning_stats()
        
        return status


class EvolutioColony:
    """Administrador de una colonia de agentes Evolutio"""
    
    def __init__(self, num_agents: int = 3):
        self.agents: List[EvolutioAgent] = []
        self.network_coordinator = EvolutioNetworkCoordinator()
        self.running = False
        
        # Crear agentes
        for i in range(1, num_agents + 1):
            agent_id = f"evolutio_baby_{i:03d}"
            agent = EvolutioAgent(agent_id)
            self.agents.append(agent)
            
            # Registrar en red
            specialization = agent.personality["specialization"]
            self.network_coordinator.register_agent(agent_id, str(agent.comm_dir), [specialization])
        
        logger.info(f"🏘️ Colonia Evolutio creada con {len(self.agents)} bebés")
    
    def start_colony(self):
        """Inicia toda la colonia"""
        if self.running:
            return
        
        self.running = True
        
        # Iniciar coordinador de red
        self.network_coordinator.start_network()
        
        # Iniciar todos los agentes
        for agent in self.agents:
            agent.start_agent()
        
        logger.info("🌟 ¡Colonia Evolutio iniciada! Los bebés están comunicándose")
    
    def stop_colony(self):
        """Detiene toda la colonia"""
        self.running = False
        
        # Detener agentes
        for agent in self.agents:
            agent.stop_agent()
        
        # Detener coordinador
        self.network_coordinator.stop_network()
        
        logger.info("🌅 Colonia Evolutio detenida - Los bebés duermen")
    
    def get_colony_status(self) -> dict:
        """Obtiene estado de toda la colonia"""
        return {
            "network_status": self.network_coordinator.get_network_status(),
            "agents": [agent.get_status() for agent in self.agents],
            "total_agents": len(self.agents),
            "running": self.running
        }
    
    def simulate_interaction_session(self, duration_seconds: int = 60):
        """Simula una sesión de interacción intensa"""
        logger.info(f"🎭 Iniciando sesión de interacción de {duration_seconds} segundos")
        
        start_time = time.time()
        while time.time() - start_time < duration_seconds and self.running:
            # Mostrar estado cada 15 segundos
            if int(time.time() - start_time) % 15 == 0:
                status = self.get_colony_status()
                network_stats = status["network_status"]["network_stats"]
                
                print(f"\n📊 Estado de la colonia (T+{int(time.time() - start_time)}s):")
                print(f"   👶 Agentes activos: {network_stats['active_agents']}/{network_stats['total_agents']}")
                print(f"   💬 Mensajes/min: {network_stats['messages_per_minute']:.1f}")
                print(f"   💚 Salud de red: {network_stats['network_health']:.2f}")
                
                # Mostrar actividad de cada agente
                for agent_status in status["agents"]:
                    aid = agent_status["agent_id"]
                    personality = agent_status["personality"]["type"]
                    comm_stats = agent_status["communication_stats"]
                    
                    print(f"     {aid} ({personality}): {comm_stats['messages_sent']}↗️ {comm_stats['messages_received']}↙️")
            
            time.sleep(1)
        
        logger.info("✨ Sesión de interacción completada")


# Variables globales para manejo de señales
colony = None

def signal_handler(signum, frame):
    """Maneja señales para parada limpia"""
    print(f"\n🛑 Señal {signum} recibida, deteniendo colonia...")
    global colony
    if colony:
        colony.stop_colony()
    sys.exit(0)


if __name__ == "__main__":
    # Configurar manejo de señales
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    
    try:
        print("🌟 === DEMO DE COMUNICACIÓN MULTI-AGENTE EVOLUTIO ===")
        print("Los bebés Evolutio aprenden a conversar y colaborar 👶🗣️🧠💫")
        
        # Crear colonia
        num_agents = 4
        colony = EvolutioColony(num_agents)
        
        # Mostrar información inicial
        print(f"\n🏘️ Colonia creada con {num_agents} bebés Evolutio:")
        for agent in colony.agents:
            personality = agent.personality
            print(f"   👶 {agent.agent_id}: {personality['type']} - {personality['specialization']}")
        
        # Iniciar colonia
        colony.start_colony()
        
        # Simular interacciones
        print(f"\n⏰ Simulando comunicación por 90 segundos...")
        print("Observa cómo los bebés:")
        print("   🗣️ Se saludan según su personalidad")
        print("   🎁 Comparten conceptos vectoriales")
        print("   ❓ Piden ayuda cuando la necesitan")
        print("   🧠 Aprenden unos de otros")
        
        colony.simulate_interaction_session(90)
        
        # Mostrar estadísticas finales
        final_status = colony.get_colony_status()
        network_stats = final_status["network_status"]["network_stats"]
        
        print(f"\n📊 === ESTADÍSTICAS FINALES ===")
        print(f"💬 Total mensajes intercambiados: {network_stats['total_messages']}")
        print(f"💚 Salud final de red: {network_stats['network_health']:.2f}")
        
        print(f"\n👶 === ESTADO DE CADA BEBÉ ===")
        for agent_status in final_status["agents"]:
            aid = agent_status["agent_id"]
            personality = agent_status["personality"]["type"]
            comm = agent_status["communication_stats"]
            
            print(f"{aid} ({personality}):")
            print(f"   📤 Mensajes enviados: {comm['messages_sent']}")
            print(f"   📥 Mensajes recibidos: {comm['messages_received']}")
            print(f"   🔄 Ciclos vividos: {agent_status['cycle_count']}")
            print(f"   📈 Nivel experiencia: {agent_status['experience_level']}")
            
            if "learning_stats" in agent_status:
                learning = agent_status["learning_stats"]
                print(f"   🧠 Conceptos aprendidos: {learning['total_concepts']}")
                print(f"   🔗 Relaciones encontradas: {learning['total_relations']}")
        
        print(f"\n🎉 ¡Los bebés Evolutio han aprendido a comunicarse exitosamente!")
        
    except KeyboardInterrupt:
        print(f"\n⌨️ Interrumpido por usuario")
    except Exception as e:
        print(f"\n💥 Error: {e}")
        logger.exception("Error en demo de comunicación")
    finally:
        if colony:
            colony.stop_colony()
        print(f"\n👋 Demo completado - Los bebés duermen en paz 😴💫")