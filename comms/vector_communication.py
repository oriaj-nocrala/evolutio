#!/usr/bin/env python3
"""
Sistema de Comunicación Vectorial entre Agentes Evolutio
Los bebés Evolutio conversan intercambiando conceptos vectoriales 🗣️🧠💫
"""

import json
import time
import uuid
import logging
import numpy as np
from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass, asdict
from datetime import datetime
from pathlib import Path
from enum import Enum

logger = logging.getLogger(__name__)


class MessageType(Enum):
    """Tipos de mensajes entre agentes Evolutio"""
    CONCEPT_SHARE = "concept_share"          # Compartir concepto vectorial
    DREAM_SHARE = "dream_share"              # Compartir sueño vectorial
    HELP_REQUEST = "help_request"            # Pedir ayuda con problema
    KNOWLEDGE_QUERY = "knowledge_query"      # Consultar conocimiento específico
    SOCIAL_GREETING = "social_greeting"      # Saludo social
    COLLABORATION_INVITE = "collaboration_invite"  # Invitación a colaborar
    EXPERIENCE_SHARE = "experience_share"    # Compartir experiencia aprendida
    WARNING_ALERT = "warning_alert"          # Advertencia sobre peligro/error


@dataclass 
class VectorConcept:
    """Concepto vectorial para intercambio"""
    id: str
    name: str
    embedding: List[float]
    strength: float
    tags: List[str]
    creation_context: str
    usage_count: int
    success_rate: float


@dataclass
class VectorMessage:
    """Mensaje vectorial entre agentes Evolutio"""
    id: str
    sender_id: str
    receiver_id: str  # "*" para broadcast
    message_type: MessageType
    timestamp: datetime
    content: Dict[str, Any]
    vector_payload: Optional[List[float]] = None
    priority: int = 5  # 1-10, 10 = urgente
    requires_response: bool = False
    ttl_minutes: int = 60  # Time to live
    
    def to_dict(self) -> Dict[str, Any]:
        """Convierte mensaje a diccionario para transmisión"""
        return {
            "id": self.id,
            "sender_id": self.sender_id,
            "receiver_id": self.receiver_id,
            "message_type": self.message_type.value,
            "timestamp": self.timestamp.isoformat(),
            "content": self.content,
            "vector_payload": self.vector_payload,
            "priority": self.priority,
            "requires_response": self.requires_response,
            "ttl_minutes": self.ttl_minutes
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'VectorMessage':
        """Crea mensaje desde diccionario"""
        return cls(
            id=data["id"],
            sender_id=data["sender_id"], 
            receiver_id=data["receiver_id"],
            message_type=MessageType(data["message_type"]),
            timestamp=datetime.fromisoformat(data["timestamp"]),
            content=data["content"],
            vector_payload=data.get("vector_payload"),
            priority=data.get("priority", 5),
            requires_response=data.get("requires_response", False),
            ttl_minutes=data.get("ttl_minutes", 60)
        )


class VectorCommunicationProtocol:
    """
    Protocolo de comunicación vectorial entre agentes Evolutio
    
    Permite intercambio de:
    - Conceptos vectoriales aprendidos
    - Sueños y insights creativos  
    - Experiencias y conocimientos
    - Colaboración en problemas complejos
    """
    
    def __init__(self, agent_id: str, communication_dir: str = "comms"):
        self.agent_id = agent_id
        self.communication_dir = Path(communication_dir)
        self.communication_dir.mkdir(exist_ok=True)
        
        # Buzones de mensajes
        self.inbox_dir = self.communication_dir / "inbox"
        self.outbox_dir = self.communication_dir / "outbox" 
        self.archive_dir = self.communication_dir / "archive"
        
        for dir_path in [self.inbox_dir, self.outbox_dir, self.archive_dir]:
            dir_path.mkdir(exist_ok=True)
        
        # Estado de comunicación
        self.pending_messages: List[VectorMessage] = []
        self.sent_messages: List[VectorMessage] = []
        self.received_messages: List[VectorMessage] = []
        
        # Configuración
        self.max_message_size = 1024 * 1024  # 1MB max por mensaje
        self.max_inbox_messages = 100
        self.cleanup_interval_hours = 24
        
        logger.info(f"VectorCommunicationProtocol inicializado para agente {agent_id}")
    
    def send_concept(self, receiver_id: str, concept: VectorConcept, 
                    context: str = "") -> bool:
        """
        Envía un concepto vectorial a otro agente
        
        Args:
            receiver_id: ID del agente receptor ("*" para broadcast)
            concept: Concepto vectorial a compartir
            context: Contexto adicional sobre el concepto
            
        Returns:
            True si el mensaje se envió exitosamente
        """
        try:
            message = VectorMessage(
                id=str(uuid.uuid4()),
                sender_id=self.agent_id,
                receiver_id=receiver_id,
                message_type=MessageType.CONCEPT_SHARE,
                timestamp=datetime.now(),
                content={
                    "concept": asdict(concept),
                    "context": context,
                    "sharing_reason": "knowledge_transfer"
                },
                vector_payload=concept.embedding,
                priority=6,
                requires_response=False
            )
            
            return self._send_message(message)
            
        except Exception as e:
            logger.error(f"Error enviando concepto: {e}")
            return False
    
    def send_dream(self, receiver_id: str, dream_vector: np.ndarray,
                  dream_type: str, interpretation: str) -> bool:
        """
        Comparte un sueño vectorial con otro agente
        
        Args:
            receiver_id: ID del agente receptor
            dream_vector: Vector del sueño generado
            dream_type: Tipo de sueño (insight, strategy, etc.)
            interpretation: Interpretación del sueño
            
        Returns:
            True si se compartió exitosamente
        """
        try:
            message = VectorMessage(
                id=str(uuid.uuid4()),
                sender_id=self.agent_id,
                receiver_id=receiver_id,
                message_type=MessageType.DREAM_SHARE,
                timestamp=datetime.now(),
                content={
                    "dream_type": dream_type,
                    "interpretation": interpretation,
                    "dimension": len(dream_vector),
                    "sharing_reason": "creative_inspiration"
                },
                vector_payload=dream_vector.tolist() if hasattr(dream_vector, 'tolist') else list(dream_vector),
                priority=7,
                requires_response=False
            )
            
            return self._send_message(message)
            
        except Exception as e:
            logger.error(f"Error enviando sueño: {e}")
            return False
    
    def request_help(self, problem_description: str, 
                    problem_vector: Optional[np.ndarray] = None) -> bool:
        """
        Solicita ayuda a otros agentes con un problema
        
        Args:
            problem_description: Descripción del problema
            problem_vector: Vector representando el problema (opcional)
            
        Returns:
            True si la solicitud se envió
        """
        try:
            message = VectorMessage(
                id=str(uuid.uuid4()),
                sender_id=self.agent_id,
                receiver_id="*",  # Broadcast a todos
                message_type=MessageType.HELP_REQUEST,
                timestamp=datetime.now(),
                content={
                    "problem": problem_description,
                    "urgency": "medium",
                    "requested_help_type": "any"
                },
                vector_payload=problem_vector.tolist() if problem_vector is not None else None,
                priority=8,
                requires_response=True,
                ttl_minutes=30
            )
            
            return self._send_message(message)
            
        except Exception as e:
            logger.error(f"Error solicitando ayuda: {e}")
            return False
    
    def send_greeting(self, receiver_id: str, personality_info: Dict[str, Any]) -> bool:
        """
        Envía saludo social a otro agente
        
        Args:
            receiver_id: ID del agente a saludar
            personality_info: Información de personalidad del agente
            
        Returns:
            True si se envió el saludo
        """
        try:
            message = VectorMessage(
                id=str(uuid.uuid4()),
                sender_id=self.agent_id,
                receiver_id=receiver_id,
                message_type=MessageType.SOCIAL_GREETING,
                timestamp=datetime.now(),
                content={
                    "greeting": f"¡Hola! Soy {self.agent_id} 👋",
                    "personality": personality_info,
                    "interests": ["aprendizaje_vectorial", "sueños_creativos", "colaboración"],
                    "experience_level": personality_info.get("cycles_lived", 0)
                },
                priority=3,
                requires_response=False
            )
            
            return self._send_message(message)
            
        except Exception as e:
            logger.error(f"Error enviando saludo: {e}")
            return False
    
    def _send_message(self, message: VectorMessage) -> bool:
        """
        Envía un mensaje al sistema de archivos
        
        Args:
            message: Mensaje a enviar
            
        Returns:
            True si se envió exitosamente
        """
        try:
            # Validar tamaño del mensaje
            message_data = message.to_dict()
            message_json = json.dumps(message_data, indent=2)
            
            if len(message_json.encode()) > self.max_message_size:
                logger.warning(f"Mensaje {message.id} demasiado grande, truncando vector")
                if message.vector_payload:
                    # Truncar vector si es muy grande
                    message.vector_payload = message.vector_payload[:1000]
                    message_data = message.to_dict()
                    message_json = json.dumps(message_data, indent=2)
            
            # Guardar en outbox
            outbox_file = self.outbox_dir / f"{message.id}.json"
            with open(outbox_file, 'w') as f:
                f.write(message_json)
            
            # Agregar a mensajes enviados
            self.sent_messages.append(message)
            
            logger.info(f"Mensaje {message.message_type.value} enviado a {message.receiver_id}")
            return True
            
        except Exception as e:
            logger.error(f"Error enviando mensaje: {e}")
            return False
    
    def check_messages(self) -> List[VectorMessage]:
        """
        Verifica mensajes entrantes en el inbox
        
        Returns:
            Lista de mensajes nuevos recibidos
        """
        new_messages = []
        
        try:
            # Buscar archivos .json en inbox
            for message_file in self.inbox_dir.glob("*.json"):
                try:
                    with open(message_file, 'r') as f:
                        message_data = json.load(f)
                    
                    message = VectorMessage.from_dict(message_data)
                    
                    # Verificar TTL
                    if self._is_message_expired(message):
                        logger.debug(f"Mensaje {message.id} expirado, eliminando")
                        message_file.unlink()
                        continue
                    
                    # Verificar si es para este agente
                    if message.receiver_id in [self.agent_id, "*"]:
                        new_messages.append(message)
                        self.received_messages.append(message)
                        
                        # Mover a archivo
                        archive_file = self.archive_dir / f"received_{message.id}.json"
                        message_file.rename(archive_file)
                        
                        logger.info(f"Mensaje {message.message_type.value} recibido de {message.sender_id}")
                
                except Exception as e:
                    logger.error(f"Error procesando mensaje {message_file}: {e}")
                    # Mover archivo problemático
                    try:
                        broken_file = self.archive_dir / f"broken_{message_file.name}"
                        message_file.rename(broken_file)
                    except:
                        pass
            
            return new_messages
            
        except Exception as e:
            logger.error(f"Error verificando mensajes: {e}")
            return []
    
    def _is_message_expired(self, message: VectorMessage) -> bool:
        """Verifica si un mensaje ha expirado"""
        elapsed = datetime.now() - message.timestamp
        return elapsed.total_seconds() > (message.ttl_minutes * 60)
    
    def get_communication_stats(self) -> Dict[str, Any]:
        """Obtiene estadísticas de comunicación"""
        return {
            "agent_id": self.agent_id,
            "messages_sent": len(self.sent_messages),
            "messages_received": len(self.received_messages),
            "pending_messages": len(self.pending_messages),
            "inbox_files": len(list(self.inbox_dir.glob("*.json"))),
            "outbox_files": len(list(self.outbox_dir.glob("*.json"))),
            "archived_files": len(list(self.archive_dir.glob("*.json")))
        }
    
    def cleanup_old_messages(self, hours: int = 24) -> int:
        """
        Limpia mensajes antiguos del sistema
        
        Args:
            hours: Horas de antigüedad para limpiar
            
        Returns:
            Número de archivos eliminados
        """
        cleaned = 0
        cutoff_time = datetime.now().timestamp() - (hours * 3600)
        
        for directory in [self.archive_dir, self.outbox_dir]:
            for file_path in directory.glob("*.json"):
                try:
                    if file_path.stat().st_mtime < cutoff_time:
                        file_path.unlink()
                        cleaned += 1
                except Exception:
                    pass
        
        if cleaned > 0:
            logger.info(f"Limpiados {cleaned} mensajes antiguos")
        
        return cleaned


# Funciones de utilidad para integración
def create_communication_protocol(agent_id: str) -> VectorCommunicationProtocol:
    """Factory function para crear protocolo de comunicación"""
    return VectorCommunicationProtocol(agent_id)


if __name__ == "__main__":
    # Demo del sistema de comunicación
    logging.basicConfig(level=logging.INFO)
    
    # Crear dos agentes para demo
    agent1 = VectorCommunicationProtocol("evolutio_baby_001")
    agent2 = VectorCommunicationProtocol("evolutio_baby_002")
    
    print("=== Demo de Comunicación Vectorial Evolutio ===")
    print("Los bebés aprenden a conversar en vectores 🗣️🧠")
    
    # Agent 1 saluda a Agent 2
    personality1 = {"cycles_lived": 42, "favorite_dream": "innovation", "vector_preference": "high_dimensional"}
    success = agent1.send_greeting("evolutio_baby_002", personality1)
    print(f"Saludo enviado: {'✅' if success else '❌'}")
    
    # Agent 1 comparte un concepto
    test_concept = VectorConcept(
        id="concept_test_001",
        name="optimización colaborativa",
        embedding=[0.1, 0.5, 0.8, 0.3] * 1000,  # Vector de ejemplo
        strength=0.85,
        tags=["colaboración", "optimización"],
        creation_context="Descubierto durante resolución de problema complejo",
        usage_count=15,
        success_rate=0.9
    )
    
    success = agent1.send_concept("evolutio_baby_002", test_concept, "Concepto muy útil para colaboración")
    print(f"Concepto compartido: {'✅' if success else '❌'}")
    
    # Agent 1 pide ayuda
    success = agent1.request_help("Tengo dificultades optimizando mi ciclo de sueños", 
                                 np.array([0.2, 0.7, 0.1, 0.9] * 500))
    print(f"Solicitud de ayuda enviada: {'✅' if success else '❌'}")
    
    # Mostrar estadísticas
    stats1 = agent1.get_communication_stats()
    print(f"\n📊 Estadísticas Agent 1: {stats1}")
    
    print("\n💬 ¡Los bebés Evolutio ya pueden conversar!")