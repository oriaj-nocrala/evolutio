#!/usr/bin/env python3
"""
Sistema de Aprendizaje Colaborativo para Agentes Evolutio
Los bebés Evolutio aprenden unos de otros intercambiando vectores 🤝🧠💫
"""

import logging
import numpy as np
from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass
from datetime import datetime
import json

from .vector_communication import VectorCommunicationProtocol, VectorMessage, MessageType, VectorConcept

logger = logging.getLogger(__name__)


@dataclass
class LearningInteraction:
    """Representa una interacción de aprendizaje entre agentes"""
    teacher_id: str
    student_id: str
    concept_shared: str
    learning_success: float  # 0.0 - 1.0
    vector_similarity: float
    timestamp: datetime
    feedback_given: bool = False


@dataclass
class CollaborationRequest:
    """Solicitud de colaboración entre agentes"""
    id: str
    requester_id: str
    problem_description: str
    required_skills: List[str]
    max_participants: int
    current_participants: List[str]
    status: str  # "open", "in_progress", "completed", "failed"
    created_at: datetime


class CollaborativeLearningSystem:
    """
    Sistema que permite que los agentes Evolutio aprendan colaborativamente
    
    Funcionalidades:
    - Intercambio inteligente de conceptos vectoriales
    - Mentoring: agentes experimentados enseñan a novatos
    - Colaboración en problemas complejos
    - Evaluación de compatibilidad de aprendizaje
    - Formación de grupos de estudio
    """
    
    def __init__(self, agent_id: str, embedding_learner, communication_protocol: VectorCommunicationProtocol):
        self.agent_id = agent_id
        self.embedding_learner = embedding_learner
        self.comm = communication_protocol
        
        # Historial de aprendizaje colaborativo
        self.learning_interactions: List[LearningInteraction] = []
        self.taught_concepts: Dict[str, int] = {}  # concept_id -> times_taught
        self.learned_from_others: Dict[str, List[str]] = {}  # agent_id -> [concept_ids]
        
        # Configuración de aprendizaje
        self.similarity_threshold = 0.6  # Mínima similitud para aprender concepto
        self.teaching_threshold = 0.8    # Mínima confianza para enseñar concepto
        self.max_learning_per_session = 5
        self.collaboration_timeout_minutes = 30
        
        # Estado de colaboración activa
        self.active_collaborations: Dict[str, CollaborationRequest] = {}
        self.mentoring_relationships: Dict[str, str] = {}  # student_id -> mentor_id
        
        logger.info(f"CollaborativeLearningSystem inicializado para {agent_id}")
    
    def process_incoming_messages(self, messages: List[VectorMessage]) -> Dict[str, Any]:
        """
        Procesa mensajes entrantes y extrae oportunidades de aprendizaje
        
        Args:
            messages: Lista de mensajes recibidos
            
        Returns:
            Resumen de actividades de aprendizaje realizadas
        """
        learning_summary = {
            "concepts_learned": 0,
            "concepts_taught": 0,
            "help_provided": 0,
            "collaborations_joined": 0,
            "new_connections": 0
        }
        
        for message in messages:
            try:
                if message.message_type == MessageType.CONCEPT_SHARE:
                    learning_summary["concepts_learned"] += self._process_concept_share(message)
                
                elif message.message_type == MessageType.DREAM_SHARE:
                    learning_summary["concepts_learned"] += self._process_dream_share(message)
                
                elif message.message_type == MessageType.HELP_REQUEST:
                    learning_summary["help_provided"] += self._process_help_request(message)
                
                elif message.message_type == MessageType.COLLABORATION_INVITE:
                    learning_summary["collaborations_joined"] += self._process_collaboration_invite(message)
                
                elif message.message_type == MessageType.SOCIAL_GREETING:
                    learning_summary["new_connections"] += self._process_social_greeting(message)
                
            except Exception as e:
                logger.error(f"Error procesando mensaje {message.id}: {e}")
        
        return learning_summary
    
    def _process_concept_share(self, message: VectorMessage) -> int:
        """Procesa un concepto compartido y decide si aprenderlo"""
        try:
            concept_data = message.content["concept"]
            shared_concept = VectorConcept(**concept_data)
            
            # Evaluar si el concepto es útil para este agente
            learning_value = self._evaluate_concept_learning_value(shared_concept, message.sender_id)
            
            if learning_value > self.similarity_threshold:
                # Integrar concepto en el conocimiento del agente
                success = self._integrate_external_concept(shared_concept, message.sender_id)
                
                if success:
                    # Registrar interacción de aprendizaje
                    interaction = LearningInteraction(
                        teacher_id=message.sender_id,
                        student_id=self.agent_id,
                        concept_shared=shared_concept.id,
                        learning_success=learning_value,
                        vector_similarity=learning_value,
                        timestamp=datetime.now()
                    )
                    self.learning_interactions.append(interaction)
                    
                    # Actualizar registro de aprendizaje
                    if message.sender_id not in self.learned_from_others:
                        self.learned_from_others[message.sender_id] = []
                    self.learned_from_others[message.sender_id].append(shared_concept.id)
                    
                    logger.info(f"Concepto '{shared_concept.name}' aprendido de {message.sender_id} (valor: {learning_value:.3f})")
                    
                    # Enviar agradecimiento (opcional)
                    self._send_learning_feedback(message.sender_id, shared_concept.id, learning_value)
                    
                    return 1
            else:
                logger.debug(f"Concepto '{shared_concept.name}' descartado (valor: {learning_value:.3f})")
            
            return 0
            
        except Exception as e:
            logger.error(f"Error procesando concepto compartido: {e}")
            return 0
    
    def _process_dream_share(self, message: VectorMessage) -> int:
        """Procesa un sueño compartido e intenta aprender de él"""
        try:
            dream_vector = np.array(message.vector_payload)
            dream_type = message.content["dream_type"]
            interpretation = message.content["interpretation"]
            
            # Crear un concepto pseudo basado en el sueño
            dream_concept = VectorConcept(
                id=f"dream_{message.sender_id}_{message.id[:8]}",
                name=f"Inspiración: {interpretation}",
                embedding=dream_vector.tolist(),
                strength=0.7,  # Los sueños tienen menos fuerza inicial
                tags=["dream_inspiration", dream_type, "collaborative"],
                creation_context=f"Sueño compartido por {message.sender_id}",
                usage_count=0,
                success_rate=0.5
            )
            
            # Evaluar y potencialmente integrar la inspiración
            learning_value = self._evaluate_concept_learning_value(dream_concept, message.sender_id)
            
            if learning_value > self.similarity_threshold * 0.8:  # Umbral más bajo para sueños
                success = self._integrate_external_concept(dream_concept, message.sender_id)
                if success:
                    logger.info(f"Inspiración de sueño integrada de {message.sender_id}: {interpretation}")
                    return 1
            
            return 0
            
        except Exception as e:
            logger.error(f"Error procesando sueño compartido: {e}")
            return 0
    
    def _process_help_request(self, message: VectorMessage) -> int:
        """Procesa solicitud de ayuda y decide si puede ayudar"""
        try:
            problem_description = message.content["problem"]
            problem_vector = np.array(message.vector_payload) if message.vector_payload else None
            
            # Buscar conceptos relevantes en el conocimiento del agente
            relevant_concepts = self._find_relevant_concepts_for_problem(problem_description, problem_vector)
            
            if relevant_concepts:
                # Enviar ayuda con el mejor concepto
                best_concept = relevant_concepts[0]
                self._send_help_response(message.sender_id, best_concept, problem_description)
                
                # Registrar que enseñamos este concepto
                if best_concept.id not in self.taught_concepts:
                    self.taught_concepts[best_concept.id] = 0
                self.taught_concepts[best_concept.id] += 1
                
                logger.info(f"Ayuda enviada a {message.sender_id} con concepto '{best_concept.name}'")
                return 1
            
            return 0
            
        except Exception as e:
            logger.error(f"Error procesando solicitud de ayuda: {e}")
            return 0
    
    def _process_collaboration_invite(self, message: VectorMessage) -> int:
        """Procesa invitación a colaboración"""
        try:
            # Evaluar si puede contribuir a la colaboración
            required_skills = message.content.get("required_skills", [])
            agent_skills = self._assess_own_skills()
            
            # Calcular overlap de habilidades
            skill_match = len(set(required_skills) & set(agent_skills)) / max(len(required_skills), 1)
            
            if skill_match > 0.3:  # Al menos 30% de overlap
                # Unirse a la colaboración
                self._join_collaboration(message)
                logger.info(f"Uniéndose a colaboración de {message.sender_id} (match: {skill_match:.2f})")
                return 1
            
            return 0
            
        except Exception as e:
            logger.error(f"Error procesando invitación a colaboración: {e}")
            return 0
    
    def _process_social_greeting(self, message: VectorMessage) -> int:
        """Procesa saludo social y evalúa potencial de mentoring"""
        try:
            sender_experience = message.content.get("experience_level", 0)
            own_experience = len(self.embedding_learner.concepts)
            
            # Si el otro agente es menos experimentado, ofrecer mentoring
            if own_experience > sender_experience * 1.5 and sender_experience < 20:
                self._offer_mentoring(message.sender_id)
                logger.info(f"Mentoring ofrecido a {message.sender_id} (exp: {sender_experience} vs {own_experience})")
                return 1
            
            # Si el otro agente es más experimentado, solicitar mentoring
            elif sender_experience > own_experience * 1.5 and own_experience < 50:
                self._request_mentoring(message.sender_id)
                logger.info(f"Mentoring solicitado a {message.sender_id}")
                return 1
            
            return 0
            
        except Exception as e:
            logger.error(f"Error procesando saludo social: {e}")
            return 0
    
    def _evaluate_concept_learning_value(self, concept: VectorConcept, teacher_id: str) -> float:
        """
        Evalúa qué tan valioso sería aprender un concepto externo
        
        Args:
            concept: Concepto a evaluar
            teacher_id: ID del agente que comparte el concepto
            
        Returns:
            Valor de aprendizaje (0.0 - 1.0)
        """
        # Buscar conceptos similares ya existentes
        similar_concepts = self.embedding_learner.query_semantic_space(concept.name, top_k=3)
        
        # Calcular novedad (qué tan diferente es de lo que ya sabemos)
        max_similarity = 0.0
        if similar_concepts:
            for existing_concept_id, similarity in similar_concepts:
                max_similarity = max(max_similarity, similarity)
        
        novelty = 1.0 - max_similarity
        
        # Calcular calidad del concepto
        quality = (concept.strength * concept.success_rate * min(concept.usage_count / 10, 1.0))
        
        # Calcular credibilidad del maestro
        teacher_credibility = 1.0
        if teacher_id in self.learned_from_others:
            # Agentes de los que hemos aprendido exitosamente antes tienen más credibilidad
            teacher_credibility = min(len(self.learned_from_others[teacher_id]) / 10, 1.0) + 0.5
        
        # Valor final es combinación ponderada
        learning_value = (novelty * 0.4 + quality * 0.4 + teacher_credibility * 0.2)
        
        return min(learning_value, 1.0)
    
    def _integrate_external_concept(self, concept: VectorConcept, teacher_id: str) -> bool:
        """
        Integra un concepto externo en el conocimiento del agente
        
        Args:
            concept: Concepto a integrar
            teacher_id: ID del agente maestro
            
        Returns:
            True si la integración fue exitosa
        """
        try:
            # Crear experiencia para el embedding learner
            experience_text = f"Concepto aprendido: {concept.name} (de {teacher_id})"
            context = {
                "source": "collaborative_learning",
                "teacher_id": teacher_id,
                "original_strength": concept.strength,
                "original_usage": concept.usage_count
            }
            
            # Observar la experiencia para crear/reforzar concepto
            learned_concept_id = self.embedding_learner.observe_experience(experience_text, context)
            
            if learned_concept_id:
                logger.debug(f"Concepto externo integrado como {learned_concept_id}")
                return True
            else:
                logger.warning(f"Falló integración de concepto externo: {concept.name}")
                return False
                
        except Exception as e:
            logger.error(f"Error integrando concepto externo: {e}")
            return False
    
    def _find_relevant_concepts_for_problem(self, problem: str, problem_vector: Optional[np.ndarray]) -> List[VectorConcept]:
        """Encuentra conceptos propios relevantes para un problema"""
        try:
            # Buscar conceptos relacionados semánticamente
            relevant_concept_ids = self.embedding_learner.query_semantic_space(problem, top_k=5)
            
            relevant_concepts = []
            for concept_id, similarity in relevant_concept_ids:
                if concept_id in self.embedding_learner.concepts and similarity > 0.5:
                    concept_data = self.embedding_learner.concepts[concept_id]
                    
                    # Convertir a formato VectorConcept para envío
                    vector_concept = VectorConcept(
                        id=concept_data.id,
                        name=concept_data.name,
                        embedding=concept_data.embedding,
                        strength=concept_data.strength,
                        tags=["helpful", "shared"],
                        creation_context=f"Concepto útil para problema: {problem[:50]}",
                        usage_count=concept_data.usage_count,
                        success_rate=min(concept_data.strength, 1.0)
                    )
                    relevant_concepts.append(vector_concept)
            
            # Ordenar por relevancia (strength * similarity)
            return sorted(relevant_concepts, key=lambda c: c.strength * c.success_rate, reverse=True)
            
        except Exception as e:
            logger.error(f"Error buscando conceptos relevantes: {e}")
            return []
    
    def _send_help_response(self, requester_id: str, helpful_concept: VectorConcept, problem: str):
        """Envía concepto útil como respuesta a solicitud de ayuda"""
        try:
            self.comm.send_concept(
                requester_id, 
                helpful_concept,
                f"Esto podría ayudar con tu problema: {problem[:50]}..."
            )
        except Exception as e:
            logger.error(f"Error enviando respuesta de ayuda: {e}")
    
    def _send_learning_feedback(self, teacher_id: str, concept_id: str, learning_value: float):
        """Envía feedback sobre el aprendizaje a quien enseñó"""
        try:
            feedback_message = {
                "type": "learning_feedback",
                "concept_id": concept_id,
                "learning_success": learning_value,
                "feedback": "¡Gracias! Tu concepto me resultó muy útil." if learning_value > 0.7 else "Interesante concepto, lo estoy explorando."
            }
            
            # Enviar como mensaje de experiencia compartida
            # (Simplificado - en implementación completa sería un tipo de mensaje específico)
            
        except Exception as e:
            logger.error(f"Error enviando feedback de aprendizaje: {e}")
    
    def _assess_own_skills(self) -> List[str]:
        """Evalúa las habilidades propias basándose en conceptos aprendidos"""
        skills = []
        
        # Analizar tags de conceptos para identificar áreas de expertise
        tag_counts = {}
        for concept in self.embedding_learner.concepts.values():
            for connection_id in concept.connections:
                if connection_id in self.embedding_learner.concepts:
                    connected_concept = self.embedding_learner.concepts[connection_id]
                    # Simular tags basándose en el nombre del concepto
                    if "optimización" in connected_concept.name:
                        tag_counts["optimization"] = tag_counts.get("optimization", 0) + 1
                    if "error" in connected_concept.name:
                        tag_counts["debugging"] = tag_counts.get("debugging", 0) + 1
                    if "memoria" in connected_concept.name:
                        tag_counts["memory_management"] = tag_counts.get("memory_management", 0) + 1
        
        # Convertir conteos en skills (threshold arbitrario)
        for skill, count in tag_counts.items():
            if count >= 3:
                skills.append(skill)
        
        # Skills básicos siempre disponibles
        skills.extend(["vector_learning", "basic_reasoning"])
        
        return skills
    
    def _offer_mentoring(self, student_id: str):
        """Ofrece relación de mentoring a agente menos experimentado"""
        # Simplificado - enviar mensaje de oferta
        pass
    
    def _request_mentoring(self, mentor_id: str):
        """Solicita mentoring a agente más experimentado"""
        # Simplificado - enviar mensaje de solicitud
        pass
    
    def _join_collaboration(self, invitation_message: VectorMessage):
        """Se une a una colaboración"""
        # Simplificado - registrar participación
        pass
    
    def get_learning_stats(self) -> Dict[str, Any]:
        """Obtiene estadísticas de aprendizaje colaborativo"""
        return {
            "total_interactions": len(self.learning_interactions),
            "concepts_taught": sum(self.taught_concepts.values()),
            "unique_concepts_taught": len(self.taught_concepts),
            "teachers_learned_from": len(self.learned_from_others),
            "total_concepts_learned": sum(len(concepts) for concepts in self.learned_from_others.values()),
            "active_collaborations": len(self.active_collaborations),
            "mentoring_relationships": len(self.mentoring_relationships),
            "teaching_efficiency": sum(self.taught_concepts.values()) / max(len(self.taught_concepts), 1),
            "learning_diversity": len(self.learned_from_others)
        }


# Función de utilidad para integración
def create_collaborative_learner(agent_id: str, embedding_learner, communication_protocol) -> CollaborativeLearningSystem:
    """Factory function para crear sistema de aprendizaje colaborativo"""
    return CollaborativeLearningSystem(agent_id, embedding_learner, communication_protocol)


if __name__ == "__main__":
    # Demo del sistema de aprendizaje colaborativo
    logging.basicConfig(level=logging.INFO)
    
    print("=== Demo de Aprendizaje Colaborativo Evolutio ===")
    print("Los bebés aprenden unos de otros 🤝🧠💫")
    
    # Este es un demo simplificado - la integración real requiere 
    # embedding_learner y communication_protocol funcionales