#!/usr/bin/env python3
"""
Coordinador de Red para Múltiples Agentes Evolutio
Maneja la comunicación y colaboración entre una colonia de bebés Evolutio 🌐👶🧠
"""

import os
import time
import json
import threading
import logging
from typing import Dict, List, Set, Optional, Any
from dataclasses import dataclass, asdict
from datetime import datetime, timedelta
from pathlib import Path
from queue import Queue, Empty

from .vector_communication import VectorCommunicationProtocol, VectorMessage, MessageType

logger = logging.getLogger(__name__)


@dataclass
class AgentInfo:
    """Información sobre un agente en la red"""
    agent_id: str
    last_seen: datetime
    total_messages_sent: int
    total_messages_received: int
    specializations: List[str]
    experience_level: int
    is_active: bool
    location: str  # Directorio del agente


@dataclass
class NetworkStats:
    """Estadísticas de la red de agentes"""
    total_agents: int
    active_agents: int
    total_messages: int
    messages_per_minute: float
    collaboration_sessions: int
    knowledge_transfers: int
    network_health: float  # 0.0 - 1.0


class EvolutioNetworkCoordinator:
    """
    Coordinador central para una red de agentes Evolutio
    
    Funcionalidades:
    - Registro y descubrimiento de agentes
    - Enrutamiento de mensajes eficiente  
    - Facilitación de colaboraciones
    - Monitoreo de salud de la red
    - Balanceado de carga de aprendizaje
    """
    
    def __init__(self, network_dir: str = "comms/network"):
        self.network_dir = Path(network_dir)
        self.network_dir.mkdir(parents=True, exist_ok=True)
        
        # Registro de agentes
        self.agents: Dict[str, AgentInfo] = {}
        self.agent_discovery_file = self.network_dir / "agents_registry.json"
        
        # Sistema de enrutamiento
        self.message_queue = Queue()
        self.routing_rules: Dict[str, List[str]] = {}  # sender -> [preferred_receivers]
        
        # Estadísticas de red
        self.network_stats = NetworkStats(0, 0, 0, 0.0, 0, 0, 1.0)
        self.message_history: List[Tuple[datetime, str, str]] = []  # (timestamp, sender, receiver)
        
        # Control de threading
        self.running = False
        self.router_thread: Optional[threading.Thread] = None
        self.discovery_thread: Optional[threading.Thread] = None
        
        # Configuración
        self.agent_timeout_minutes = 5
        self.max_message_history = 1000
        self.discovery_interval_seconds = 30
        self.routing_interval_seconds = 1
        
        # Cargar estado previo
        self._load_network_state()
        
        logger.info(f"EvolutioNetworkCoordinator inicializado en {network_dir}")
    
    def start_network(self):
        """Inicia el coordinador de red"""
        if self.running:
            logger.warning("La red ya está ejecutándose")
            return
        
        self.running = True
        
        # Iniciar threads de gestión
        self.router_thread = threading.Thread(target=self._message_router_loop, daemon=True)
        self.discovery_thread = threading.Thread(target=self._agent_discovery_loop, daemon=True)
        
        self.router_thread.start()
        self.discovery_thread.start()
        
        logger.info("🌐 Red Evolutio iniciada - Los bebés pueden comunicarse")
    
    def stop_network(self):
        """Detiene el coordinador de red"""
        self.running = False
        
        if self.router_thread and self.router_thread.is_alive():
            self.router_thread.join(timeout=2)
        
        if self.discovery_thread and self.discovery_thread.is_alive():
            self.discovery_thread.join(timeout=2)
        
        self._save_network_state()
        logger.info("🌐 Red Evolutio detenida")
    
    def register_agent(self, agent_id: str, agent_dir: str, specializations: List[str] = None) -> bool:
        """
        Registra un nuevo agente en la red
        
        Args:
            agent_id: ID único del agente
            agent_dir: Directorio de comunicación del agente
            specializations: Lista de especializaciones del agente
            
        Returns:
            True si el registro fue exitoso
        """
        try:
            if specializations is None:
                specializations = []
            
            agent_info = AgentInfo(
                agent_id=agent_id,
                last_seen=datetime.now(),
                total_messages_sent=0,
                total_messages_received=0,
                specializations=specializations,
                experience_level=0,
                is_active=True,
                location=agent_dir
            )
            
            self.agents[agent_id] = agent_info
            self._save_network_state()
            
            logger.info(f"🆕 Agente {agent_id} registrado en la red")
            return True
            
        except Exception as e:
            logger.error(f"Error registrando agente {agent_id}: {e}")
            return False
    
    def discover_agents(self) -> List[str]:
        """
        Descubre agentes activos escaneando directorios de comunicación
        
        Returns:
            Lista de IDs de agentes descubiertos
        """
        discovered = []
        
        try:
            # Buscar directorios con estructura de comunicación
            base_comms_dir = Path("comms")
            if not base_comms_dir.exists():
                return discovered
            
            for item in base_comms_dir.iterdir():
                if item.is_dir() and item.name != "network":
                    # Verificar si tiene estructura de agente
                    outbox = item / "outbox"
                    inbox = item / "inbox"
                    
                    if outbox.exists() and inbox.exists():
                        agent_id = item.name
                        
                        # Verificar actividad reciente
                        recent_activity = False
                        for subdir in [outbox, inbox]:
                            for file in subdir.glob("*.json"):
                                if file.stat().st_mtime > (time.time() - 300):  # 5 minutos
                                    recent_activity = True
                                    break
                            if recent_activity:
                                break
                        
                        if recent_activity or agent_id not in self.agents:
                            discovered.append(agent_id)
                            
                            # Auto-registrar si no está registrado
                            if agent_id not in self.agents:
                                self.register_agent(agent_id, str(item))
            
            return discovered
            
        except Exception as e:
            logger.error(f"Error en descubrimiento de agentes: {e}")
            return []
    
    def route_messages(self) -> int:
        """
        Enruta mensajes entre agentes según reglas de enrutamiento
        
        Returns:
            Número de mensajes enrutados
        """
        routed = 0
        
        try:
            # Recopilar mensajes de todos los outboxes
            for agent_id, agent_info in self.agents.items():
                agent_outbox = Path(agent_info.location) / "outbox"
                
                if not agent_outbox.exists():
                    continue
                
                # Procesar mensajes en outbox
                for message_file in agent_outbox.glob("*.json"):
                    try:
                        with open(message_file, 'r') as f:
                            message_data = json.load(f)
                        
                        message = VectorMessage.from_dict(message_data)
                        
                        # Enrutar mensaje
                        if self._route_single_message(message, message_file):
                            routed += 1
                            
                            # Actualizar estadísticas
                            self.agents[agent_id].total_messages_sent += 1
                            self.message_history.append((datetime.now(), agent_id, message.receiver_id))
                            
                    except Exception as e:
                        logger.error(f"Error procesando mensaje {message_file}: {e}")
                        # Mover mensaje problemático
                        try:
                            broken_dir = Path(agent_info.location) / "broken"
                            broken_dir.mkdir(exist_ok=True)
                            message_file.rename(broken_dir / message_file.name)
                        except:
                            pass
            
            # Limpiar historial si es muy largo
            if len(self.message_history) > self.max_message_history:
                self.message_history = self.message_history[-self.max_message_history//2:]
            
            return routed
            
        except Exception as e:
            logger.error(f"Error en enrutamiento de mensajes: {e}")
            return 0
    
    def _route_single_message(self, message: VectorMessage, source_file: Path) -> bool:
        """Enruta un mensaje individual"""
        try:
            # Determinar destinatarios
            if message.receiver_id == "*":
                # Broadcast a todos los agentes activos
                recipients = [aid for aid, info in self.agents.items() 
                             if aid != message.sender_id and info.is_active]
            else:
                # Mensaje directo
                if message.receiver_id in self.agents and self.agents[message.receiver_id].is_active:
                    recipients = [message.receiver_id]
                else:
                    logger.warning(f"Destinatario {message.receiver_id} no encontrado o inactivo")
                    return False
            
            # Entregar mensaje a cada destinatario
            delivered = False
            for recipient_id in recipients:
                if self._deliver_message_to_agent(message, recipient_id):
                    delivered = True
                    
                    # Actualizar estadísticas del receptor
                    self.agents[recipient_id].total_messages_received += 1
            
            if delivered:
                # Mover mensaje a archivo después de entrega exitosa
                archive_dir = source_file.parent.parent / "archive"
                archive_dir.mkdir(exist_ok=True)
                
                archive_file = archive_dir / f"sent_{source_file.name}"
                source_file.rename(archive_file)
                
                return True
            
            return False
            
        except Exception as e:
            logger.error(f"Error enrutando mensaje individual: {e}")
            return False
    
    def _deliver_message_to_agent(self, message: VectorMessage, recipient_id: str) -> bool:
        """Entrega un mensaje a un agente específico"""
        try:
            recipient_info = self.agents[recipient_id]
            recipient_inbox = Path(recipient_info.location) / "inbox"
            
            if not recipient_inbox.exists():
                recipient_inbox.mkdir(parents=True)
            
            # Crear archivo de mensaje en inbox del destinatario
            message_file = recipient_inbox / f"{message.id}.json"
            
            # Evitar duplicados
            if message_file.exists():
                return True
            
            with open(message_file, 'w') as f:
                json.dump(message.to_dict(), f, indent=2)
            
            logger.debug(f"Mensaje {message.id} entregado a {recipient_id}")
            return True
            
        except Exception as e:
            logger.error(f"Error entregando mensaje a {recipient_id}: {e}")
            return False
    
    def _message_router_loop(self):
        """Loop principal del enrutador de mensajes"""
        while self.running:
            try:
                routed = self.route_messages()
                if routed > 0:
                    logger.debug(f"📬 {routed} mensajes enrutados")
                
                time.sleep(self.routing_interval_seconds)
                
            except Exception as e:
                logger.error(f"Error en loop de enrutamiento: {e}")
                time.sleep(5)
    
    def _agent_discovery_loop(self):
        """Loop de descubrimiento de agentes"""
        while self.running:
            try:
                discovered = self.discover_agents()
                if discovered:
                    logger.debug(f"🔍 Agentes descubiertos: {len(discovered)}")
                
                # Actualizar estado de agentes
                self._update_agent_status()
                
                # Actualizar estadísticas de red
                self._update_network_stats()
                
                time.sleep(self.discovery_interval_seconds)
                
            except Exception as e:
                logger.error(f"Error en loop de descubrimiento: {e}")
                time.sleep(10)
    
    def _update_agent_status(self):
        """Actualiza el estado de actividad de los agentes"""
        cutoff_time = datetime.now() - timedelta(minutes=self.agent_timeout_minutes)
        
        for agent_id, agent_info in self.agents.items():
            # Verificar actividad reciente
            agent_dir = Path(agent_info.location)
            recent_activity = False
            
            for subdir_name in ["outbox", "inbox"]:
                subdir = agent_dir / subdir_name
                if subdir.exists():
                    for file in subdir.glob("*.json"):
                        if datetime.fromtimestamp(file.stat().st_mtime) > cutoff_time:
                            recent_activity = True
                            break
                if recent_activity:
                    break
            
            # Actualizar estado
            if recent_activity:
                agent_info.last_seen = datetime.now()
                agent_info.is_active = True
            else:
                agent_info.is_active = False
    
    def _update_network_stats(self):
        """Actualiza estadísticas de la red"""
        active_count = sum(1 for info in self.agents.values() if info.is_active)
        total_messages = sum(info.total_messages_sent for info in self.agents.values())
        
        # Calcular mensajes por minuto (últimos 5 minutos)
        recent_messages = [
            timestamp for timestamp, _, _ in self.message_history
            if timestamp > datetime.now() - timedelta(minutes=5)
        ]
        messages_per_minute = len(recent_messages) / 5.0
        
        # Calcular salud de la red
        if len(self.agents) > 0:
            activity_ratio = active_count / len(self.agents)
            communication_ratio = min(messages_per_minute / max(active_count, 1), 1.0)
            network_health = (activity_ratio * 0.7 + communication_ratio * 0.3)
        else:
            network_health = 0.0
        
        self.network_stats = NetworkStats(
            total_agents=len(self.agents),
            active_agents=active_count,
            total_messages=total_messages,
            messages_per_minute=messages_per_minute,
            collaboration_sessions=0,  # TODO: implementar tracking
            knowledge_transfers=0,     # TODO: implementar tracking
            network_health=network_health
        )
    
    def get_network_status(self) -> Dict[str, Any]:
        """Obtiene estado actual de la red"""
        return {
            "network_stats": asdict(self.network_stats),
            "agents": {
                aid: asdict(info) for aid, info in self.agents.items()
            },
            "recent_activity": len([
                h for h in self.message_history
                if h[0] > datetime.now() - timedelta(minutes=1)
            ]),
            "routing_active": self.running
        }
    
    def facilitate_collaboration(self, problem_description: str, required_skills: List[str]) -> List[str]:
        """
        Facilita una colaboración sugiriendo agentes apropiados
        
        Args:
            problem_description: Descripción del problema
            required_skills: Habilidades requeridas
            
        Returns:
            Lista de IDs de agentes sugeridos
        """
        suitable_agents = []
        
        for agent_id, agent_info in self.agents.items():
            if not agent_info.is_active:
                continue
            
            # Calcular match de habilidades
            skill_match = len(set(required_skills) & set(agent_info.specializations))
            if skill_match > 0 or not required_skills:  # Incluir generalistas
                suitable_agents.append((agent_id, skill_match, agent_info.experience_level))
        
        # Ordenar por relevancia (skills + experience)
        suitable_agents.sort(key=lambda x: (x[1], x[2]), reverse=True)
        
        return [agent_id for agent_id, _, _ in suitable_agents[:5]]
    
    def _load_network_state(self):
        """Carga estado previo de la red"""
        try:
            if self.agent_discovery_file.exists():
                with open(self.agent_discovery_file, 'r') as f:
                    data = json.load(f)
                
                for agent_data in data.get("agents", []):
                    agent_info = AgentInfo(
                        agent_id=agent_data["agent_id"],
                        last_seen=datetime.fromisoformat(agent_data["last_seen"]),
                        total_messages_sent=agent_data.get("total_messages_sent", 0),
                        total_messages_received=agent_data.get("total_messages_received", 0),
                        specializations=agent_data.get("specializations", []),
                        experience_level=agent_data.get("experience_level", 0),
                        is_active=False,  # Será actualizado en discovery
                        location=agent_data["location"]
                    )
                    self.agents[agent_info.agent_id] = agent_info
                
                logger.info(f"Estado de red cargado: {len(self.agents)} agentes")
                
        except Exception as e:
            logger.warning(f"Error cargando estado de red: {e}")
    
    def _save_network_state(self):
        """Guarda estado actual de la red"""
        try:
            data = {
                "network_stats": asdict(self.network_stats),
                "agents": [
                    {
                        "agent_id": info.agent_id,
                        "last_seen": info.last_seen.isoformat(),
                        "total_messages_sent": info.total_messages_sent,
                        "total_messages_received": info.total_messages_received,
                        "specializations": info.specializations,
                        "experience_level": info.experience_level,
                        "location": info.location
                    }
                    for info in self.agents.values()
                ],
                "last_updated": datetime.now().isoformat()
            }
            
            with open(self.agent_discovery_file, 'w') as f:
                json.dump(data, f, indent=2)
                
        except Exception as e:
            logger.error(f"Error guardando estado de red: {e}")


# Función de utilidad
def create_network_coordinator(network_dir: str = "comms/network") -> EvolutioNetworkCoordinator:
    """Factory function para crear coordinador de red"""
    return EvolutioNetworkCoordinator(network_dir)


if __name__ == "__main__":
    # Demo del coordinador de red
    logging.basicConfig(level=logging.INFO)
    
    coordinator = EvolutioNetworkCoordinator()
    
    print("=== Demo de Coordinador de Red Evolutio ===")
    print("Coordinando una colonia de bebés Evolutio 🌐👶")
    
    # Simular registro de agentes
    coordinator.register_agent("evolutio_baby_001", "comms/evolutio_baby_001", ["optimization", "debugging"])
    coordinator.register_agent("evolutio_baby_002", "comms/evolutio_baby_002", ["creativity", "collaboration"])
    coordinator.register_agent("evolutio_baby_003", "comms/evolutio_baby_003", ["memory_management"])
    
    print(f"🆕 Agentes registrados: {len(coordinator.agents)}")
    
    # Iniciar red brevemente
    coordinator.start_network()
    time.sleep(2)
    
    # Mostrar estado
    status = coordinator.get_network_status()
    print(f"📊 Estado de la red: {status['network_stats']}")
    
    coordinator.stop_network()
    print("🌐 Demo de red completado")