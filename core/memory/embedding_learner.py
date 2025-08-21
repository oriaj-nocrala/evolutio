#!/usr/bin/env python3
"""
Sistema de Aprendizaje Vectorial Evolutivo para Evolutio
Usa modelo Qwen local para embeddings con capacidad de auto-mejora

Este módulo permite que Evolutio desarrolle comprensión semántica
a través de vectores, sin depender de tokens directos.
"""

import os
import json
import logging
import numpy as np
from typing import Dict, List, Tuple, Optional, Any
from dataclasses import dataclass, asdict
from pathlib import Path

from .qwen_model_manager import get_qwen_manager

logger = logging.getLogger(__name__)


@dataclass
class VectorConcept:
    """Concepto vectorial aprendido por Evolutio"""
    id: str
    name: str
    embedding: List[float]
    strength: float  # Qué tan bien desarrollado está este concepto
    connections: List[str]  # IDs de conceptos relacionados
    creation_cycle: int
    last_reinforced: int
    usage_count: int


@dataclass
class ConceptRelation:
    """Relación entre conceptos vectoriales"""
    concept_a: str
    concept_b: str
    relation_type: str  # "similar", "opposite", "causal", "temporal"
    strength: float
    discovered_cycle: int


class QwenEmbeddingEngine:
    """Motor de embeddings usando Qwen local via singleton manager"""
    
    def __init__(self, model_path: str):
        self.model_path = model_path
        self.qwen_manager = get_qwen_manager()
        
    def load_model(self) -> bool:
        """Carga el modelo Qwen para embeddings usando singleton"""
        return self.qwen_manager.load_model(self.model_path)
    
    def get_embedding(self, text: str) -> Optional[np.ndarray]:
        """Obtiene embedding de un texto usando Qwen singleton"""
        # Asegurar que el modelo esté cargado
        if not self.qwen_manager.is_loaded():
            if not self.load_model():
                return None
        
        # Usar el singleton para generar embedding
        return self.qwen_manager.get_embedding(text)
    
    @property
    def is_loaded(self) -> bool:
        """Verifica si el modelo está cargado"""
        return self.qwen_manager.is_loaded()


class EmbeddingLearner:
    """
    Sistema de Aprendizaje Vectorial Evolutivo
    
    Permite que Evolutio desarrolle conceptos semánticos
    a través de experiencias vectoriales acumuladas.
    """
    
    def __init__(self, evolutio_id: str, qwen_model_path: str):
        self.evolutio_id = evolutio_id
        self.current_cycle = 0
        
        # Motor de embeddings Qwen
        self.qwen_engine = QwenEmbeddingEngine(qwen_model_path)
        
        # Conceptos aprendidos
        self.concepts: Dict[str, VectorConcept] = {}
        self.relations: List[ConceptRelation] = []
        
        # Métricas de aprendizaje
        self.learning_stats = {
            "concepts_discovered": 0,
            "relations_found": 0,
            "reinforcements": 0,
            "semantic_drift": 0.0,
            "learning_velocity": 0.0
        }
        
        # Configuración
        self.similarity_threshold = 0.7  # Para detectar conceptos similares
        self.concept_strength_decay = 0.98  # Decaimiento por falta de uso
        self.max_concepts = 1000  # Límite de conceptos por criatura
        
        # Rutas de persistencia
        self.data_dir = Path(f"memory/{evolutio_id}_vector_learning")
        self.data_dir.mkdir(exist_ok=True)
        
        self._load_learning_state()
    
    def _load_learning_state(self):
        """Carga el estado de aprendizaje persistido"""
        concepts_file = self.data_dir / "concepts.json"
        relations_file = self.data_dir / "relations.json"
        stats_file = self.data_dir / "learning_stats.json"
        
        try:
            if concepts_file.exists():
                with open(concepts_file, 'r') as f:
                    concepts_data = json.load(f)
                    self.concepts = {
                        cid: VectorConcept(**cdata)
                        for cid, cdata in concepts_data.items()
                    }
                logger.info(f"Cargados {len(self.concepts)} conceptos vectoriales")
            
            if relations_file.exists():
                with open(relations_file, 'r') as f:
                    relations_data = json.load(f)
                    self.relations = [ConceptRelation(**rdata) for rdata in relations_data]
                logger.info(f"Cargadas {len(self.relations)} relaciones conceptuales")
            
            if stats_file.exists():
                with open(stats_file, 'r') as f:
                    self.learning_stats = json.load(f)
                    
        except Exception as e:
            logger.warning(f"Error cargando estado de aprendizaje: {e}")
    
    def _save_learning_state(self):
        """Guarda el estado de aprendizaje"""
        try:
            # Guardar conceptos
            concepts_data = {cid: asdict(concept) for cid, concept in self.concepts.items()}
            with open(self.data_dir / "concepts.json", 'w') as f:
                json.dump(concepts_data, f, indent=2)
            
            # Guardar relaciones
            relations_data = [asdict(relation) for relation in self.relations]
            with open(self.data_dir / "relations.json", 'w') as f:
                json.dump(relations_data, f, indent=2)
            
            # Guardar estadísticas
            with open(self.data_dir / "learning_stats.json", 'w') as f:
                json.dump(self.learning_stats, f, indent=2)
                
        except Exception as e:
            logger.error(f"Error guardando estado de aprendizaje: {e}")
    
    def observe_experience(self, experience_text: str, context: Dict[str, Any]) -> Optional[str]:
        """
        Observa una experiencia y extrae conceptos vectoriales
        
        Args:
            experience_text: Descripción textual de la experiencia
            context: Contexto adicional (situación, resultado, etc.)
            
        Returns:
            ID del concepto creado/reforzado o None
        """
        # Obtener embedding de la experiencia
        embedding = self.qwen_engine.get_embedding(experience_text)
        if embedding is None:
            # Si Qwen falla, continúa sin crear conceptos pero no falla el sistema
            logger.debug(f"No se pudo generar embedding para: '{experience_text[:50]}...'")
            return None
        
        # Buscar conceptos similares existentes
        similar_concept = self._find_similar_concept(embedding)
        
        if similar_concept:
            # Reforzar concepto existente
            return self._reinforce_concept(similar_concept, embedding, context)
        else:
            # Crear nuevo concepto
            return self._create_new_concept(experience_text, embedding, context)
    
    def _find_similar_concept(self, embedding: np.ndarray) -> Optional[str]:
        """Busca conceptos similares por proximidad vectorial"""
        best_similarity = 0.0
        best_concept_id = None
        
        # Asegurar que embedding sea 1D
        if embedding.ndim > 1:
            embedding = embedding.flatten()
        
        for concept_id, concept in self.concepts.items():
            concept_embedding = np.array(concept.embedding)
            
            # Asegurar que concept_embedding sea 1D
            if concept_embedding.ndim > 1:
                concept_embedding = concept_embedding.flatten()
            
            # Verificar dimensiones compatibles
            if embedding.shape != concept_embedding.shape:
                logger.warning(f"Dimensiones incompatibles: {embedding.shape} vs {concept_embedding.shape}")
                continue
                
            similarity = np.dot(embedding, concept_embedding) / (
                np.linalg.norm(embedding) * np.linalg.norm(concept_embedding)
            )
            
            if similarity > self.similarity_threshold and similarity > best_similarity:
                best_similarity = similarity
                best_concept_id = concept_id
        
        return best_concept_id
    
    def _create_new_concept(self, name: str, embedding: np.ndarray, context: Dict[str, Any]) -> str:
        """Crea un nuevo concepto vectorial"""
        concept_id = f"concept_{len(self.concepts)}_{self.current_cycle}"
        
        # Asegurar que embedding sea 1D antes de guardar
        if embedding.ndim > 1:
            embedding = embedding.flatten()
        
        concept = VectorConcept(
            id=concept_id,
            name=name[:100],  # Limitar longitud
            embedding=embedding.tolist(),
            strength=1.0,
            connections=[],
            creation_cycle=self.current_cycle,
            last_reinforced=self.current_cycle,
            usage_count=1
        )
        
        self.concepts[concept_id] = concept
        self.learning_stats["concepts_discovered"] += 1
        
        # Buscar relaciones con conceptos existentes
        self._discover_relations(concept_id, embedding)
        
        logger.info(f"Nuevo concepto creado: {concept_id[:20]}...")
        return concept_id
    
    def _reinforce_concept(self, concept_id: str, new_embedding: np.ndarray, context: Dict[str, Any]) -> str:
        """Refuerza un concepto existente"""
        concept = self.concepts[concept_id]
        
        # Asegurar que new_embedding sea 1D
        if new_embedding.ndim > 1:
            new_embedding = new_embedding.flatten()
        
        # Actualizar embedding promediando con experiencias previas
        old_embedding = np.array(concept.embedding)
        if old_embedding.ndim > 1:
            old_embedding = old_embedding.flatten()
            
        weight = min(concept.usage_count, 10) / 10  # Peso máximo 10 experiencias
        
        updated_embedding = (old_embedding * weight + new_embedding) / (weight + 1)
        
        # Actualizar concepto
        concept.embedding = updated_embedding.tolist()
        concept.strength = min(concept.strength + 0.1, 2.0)  # Máximo 2.0
        concept.last_reinforced = self.current_cycle
        concept.usage_count += 1
        
        self.learning_stats["reinforcements"] += 1
        
        logger.debug(f"Concepto reforzado: {concept_id} (fuerza: {concept.strength:.2f})")
        return concept_id
    
    def _discover_relations(self, new_concept_id: str, embedding: np.ndarray):
        """Descubre relaciones entre el nuevo concepto y existentes"""
        new_concept = self.concepts[new_concept_id]
        
        # Asegurar que embedding sea 1D
        if embedding.ndim > 1:
            embedding = embedding.flatten()
        
        for concept_id, concept in self.concepts.items():
            if concept_id == new_concept_id:
                continue
                
            concept_embedding = np.array(concept.embedding)
            
            # Asegurar que concept_embedding sea 1D
            if concept_embedding.ndim > 1:
                concept_embedding = concept_embedding.flatten()
            
            # Verificar dimensiones compatibles
            if embedding.shape != concept_embedding.shape:
                continue
                
            similarity = np.dot(embedding, concept_embedding) / (
                np.linalg.norm(embedding) * np.linalg.norm(concept_embedding)
            )
            
            # Crear relación si hay suficiente similitud pero no demasiada
            if 0.4 < similarity < 0.7:
                relation = ConceptRelation(
                    concept_a=new_concept_id,
                    concept_b=concept_id,
                    relation_type="similar",
                    strength=similarity,
                    discovered_cycle=self.current_cycle
                )
                
                self.relations.append(relation)
                new_concept.connections.append(concept_id)
                concept.connections.append(new_concept_id)
                
                self.learning_stats["relations_found"] += 1
    
    def query_semantic_space(self, query_text: str, top_k: int = 5) -> List[Tuple[str, float]]:
        """
        Consulta el espacio semántico aprendido
        
        Args:
            query_text: Texto de consulta
            top_k: Número de resultados a devolver
            
        Returns:
            Lista de (concept_id, similarity_score)
        """
        query_embedding = self.qwen_engine.get_embedding(query_text)
        if query_embedding is None:
            return []
        
        # Asegurar que query_embedding sea 1D
        if query_embedding.ndim > 1:
            query_embedding = query_embedding.flatten()
        
        results = []
        
        for concept_id, concept in self.concepts.items():
            concept_embedding = np.array(concept.embedding)
            
            # Asegurar que concept_embedding sea 1D
            if concept_embedding.ndim > 1:
                concept_embedding = concept_embedding.flatten()
            
            # Verificar dimensiones compatibles
            if query_embedding.shape != concept_embedding.shape:
                logger.warning(f"Dimensiones incompatibles en consulta: {query_embedding.shape} vs {concept_embedding.shape}")
                continue
                
            similarity = np.dot(query_embedding, concept_embedding) / (
                np.linalg.norm(query_embedding) * np.linalg.norm(concept_embedding)
            )
            
            # Ajustar por fuerza del concepto
            adjusted_score = similarity * concept.strength
            results.append((concept_id, adjusted_score))
        
        # Ordenar por puntuación y devolver top_k
        results.sort(key=lambda x: x[1], reverse=True)
        return results[:top_k]
    
    def evolve_concepts(self):
        """Evoluciona los conceptos - decaimiento, poda, fusión"""
        concepts_to_remove = []
        
        for concept_id, concept in self.concepts.items():
            # Decaimiento por falta de uso
            cycles_since_use = self.current_cycle - concept.last_reinforced
            if cycles_since_use > 50:  # No usado en 50 ciclos
                concept.strength *= self.concept_strength_decay
            
            # Marcar para eliminación si muy débil
            if concept.strength < 0.1:
                concepts_to_remove.append(concept_id)
        
        # Eliminar conceptos débiles
        for concept_id in concepts_to_remove:
            del self.concepts[concept_id]
            self.relations = [r for r in self.relations 
                           if r.concept_a != concept_id and r.concept_b != concept_id]
        
        if concepts_to_remove:
            logger.info(f"Evolución: {len(concepts_to_remove)} conceptos débiles eliminados")
    
    def get_learning_summary(self) -> Dict[str, Any]:
        """Obtiene resumen del estado de aprendizaje"""
        return {
            "total_concepts": len(self.concepts),
            "total_relations": len(self.relations),
            "avg_concept_strength": np.mean([c.strength for c in self.concepts.values()]) if self.concepts else 0,
            "learning_stats": self.learning_stats,
            "qwen_model_loaded": self.qwen_engine.is_loaded
        }
    
    def advance_cycle(self, new_cycle: int):
        """Avanza al siguiente ciclo y evoluciona conceptos"""
        self.current_cycle = new_cycle
        
        # Evolucionar conceptos cada 10 ciclos
        if new_cycle % 10 == 0:
            self.evolve_concepts()
        
        # Guardar estado cada 25 ciclos
        if new_cycle % 25 == 0:
            self._save_learning_state()