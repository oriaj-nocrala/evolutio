#!/usr/bin/env python3
"""
Sistema de Guía Vectorial para Sueños Creativos de Evolutio
Los bebés Evolutio sueñan en vectores, no en palabras 😴🧠
"""
import logging
import random
import time
import numpy as np
from typing import List, Dict, Any, Optional, Tuple
from dataclasses import dataclass
from pathlib import Path
import json

from .tree_memory import MemoryNode
from .qwen_model_manager import get_qwen_manager

logger = logging.getLogger(__name__)

@dataclass
class VectorDreamSeed:
    """Semilla vectorial para generación de sueños"""
    context_vector: np.ndarray
    dream_type: str
    memory_tags: List[str]
    emotional_intensity: float  # 0.0 - 1.0
    creativity_boost: float = 0.5
    temperature: float = 0.8

@dataclass
class VectorDream:
    """Un sueño generado a partir de vectores"""
    dream_vector: np.ndarray
    dream_type: str
    source_concepts: List[str]
    intensity: float
    coherence_score: float
    generation_method: str  # "blend", "transform", "extrapolate"

class VectorDreamGuide:
    """
    Guía Vectorial para sueños creativos de Evolutio
    
    Los bebés Evolutio sueñan puramente en vectores:
    1. Combina embeddings de memorias existentes
    2. Transforma vectores usando operaciones matemáticas creativas
    3. Genera nuevos vectores que representan conceptos emergentes
    """
    
    def __init__(self, qwen_model_path: str = None):
        self.qwen_model_path = qwen_model_path or "/home/oriaj/Prog/Python/evolutio/ml-models/Qwen3-Embedding-8B-Q6_K.gguf"
        self.qwen_manager = get_qwen_manager()
        
        # Configuración de transformaciones vectoriales
        self.vector_transforms = {
            "insight": self._insight_transform,
            "strategy": self._strategy_transform, 
            "connection": self._connection_transform,
            "innovation": self._innovation_transform
        }
        
        # Parámetros creativos
        self.creativity_noise = 0.1    # Ruido para exploración
        self.blend_weights = [0.4, 0.3, 0.2, 0.1]  # Pesos para mezcla de vectores
        self.transform_strength = 0.5   # Intensidad de transformaciones
        
        # Cargar modelo Qwen
        success = self.qwen_manager.load_model(self.qwen_model_path)
        
        logger.info(f"VectorDreamGuide inicializado: Qwen={'✅' if success else '❌'}")
    
    def _extract_memory_vectors(self, memory_nodes: List[MemoryNode]) -> List[np.ndarray]:
        """Extrae vectores de memoria usando Qwen embeddings"""
        vectors = []
        target_dimension = None
        
        for node in memory_nodes:
            # Crear texto representativo del nodo
            node_text = f"{node.content} {' '.join(node.tags)}"
            
            # Obtener embedding
            embedding = self.qwen_manager.get_embedding(node_text)
            if embedding is not None:
                # Asegurar que sea 1D
                if embedding.ndim > 1:
                    embedding = embedding.flatten()
                
                # Verificar dimensiones compatibles
                if target_dimension is None:
                    target_dimension = len(embedding)
                    vectors.append(embedding)
                elif len(embedding) == target_dimension:
                    vectors.append(embedding)
                else:
                    logger.warning(f"Dimensión incompatible: {len(embedding)} vs {target_dimension}, saltando nodo {node.id}")
        
        logger.debug(f"Extraídos {len(vectors)} vectores de memoria (dimensión: {target_dimension})")
        return vectors
    
    def _insight_transform(self, vectors: List[np.ndarray]) -> np.ndarray:
        """Transformación vectorial para generar insights"""
        if not vectors:
            return None
        
        try:
            # Promedio ponderado + ruido creativo
            # Usar solo los pesos necesarios para el número de vectores disponibles
            weights = self.blend_weights[:len(vectors)]
            # Normalizar pesos para que sumen 1
            weights = np.array(weights) / np.sum(weights)
            
            base_vector = np.average(vectors, axis=0, weights=weights)
            
            # Añadir ruido gaussiano para exploración
            noise = np.random.normal(0, self.creativity_noise, base_vector.shape)
            
            # Normalizar resultado
            insight_vector = base_vector + noise * self.transform_strength
            norm = np.linalg.norm(insight_vector)
            if norm > 0:
                return insight_vector / norm
            else:
                return base_vector / np.linalg.norm(base_vector)
        except Exception as e:
            logger.error(f"Error en insight_transform: {e}")
            return None
    
    def _strategy_transform(self, vectors: List[np.ndarray]) -> np.ndarray:
        """Transformación vectorial para generar estrategias"""
        if len(vectors) < 2:
            return self._insight_transform(vectors)
        
        try:
            # Interpolación no-lineal entre vectores
            v1, v2 = vectors[0], vectors[1]
            
            # Verificar que tienen la misma dimensión
            if v1.shape != v2.shape:
                logger.warning(f"Dimensiones incompatibles en strategy_transform: {v1.shape} vs {v2.shape}")
                return self._insight_transform(vectors)
            
            # Usar función sigmoide para interpolación creativa
            t = np.random.uniform(0.3, 0.7)  # Punto de interpolación
            strategy_vector = v1 * (1 - t) + v2 * t
            
            # Proyección hacia dirección ortogonal para creatividad
            if len(vectors) > 2:
                v3 = vectors[2]
                if v3.shape == strategy_vector.shape:
                    dot_product = np.dot(v3, strategy_vector)
                    orthogonal = v3 - dot_product * strategy_vector
                    strategy_vector += orthogonal * self.creativity_noise
            
            norm = np.linalg.norm(strategy_vector)
            if norm > 0:
                return strategy_vector / norm
            else:
                return self._insight_transform(vectors)
        except Exception as e:
            logger.error(f"Error en strategy_transform: {e}")
            return self._insight_transform(vectors)
    
    def _connection_transform(self, vectors: List[np.ndarray]) -> np.ndarray:
        """Transformación vectorial para encontrar conexiones"""
        if len(vectors) < 2:
            return self._insight_transform(vectors)
        
        try:
            # Crear vector que capture las conexiones entre conceptos
            # Usar el punto medio y luego rotar en el espacio
            midpoint = np.mean(vectors, axis=0)
            
            # Calcular vector de máxima varianza (simplificado para robustez)
            if len(vectors) > 1:
                # Usar el primer vector como dirección base
                connection_vector = midpoint + (vectors[0] - midpoint) * self.transform_strength
            else:
                connection_vector = midpoint
            
            norm = np.linalg.norm(connection_vector)
            if norm > 0:
                return connection_vector / norm
            else:
                return self._insight_transform(vectors)
        except Exception as e:
            logger.error(f"Error en connection_transform: {e}")
            return self._insight_transform(vectors)
    
    def _innovation_transform(self, vectors: List[np.ndarray]) -> np.ndarray:
        """Transformación vectorial para generar innovaciones"""
        if not vectors:
            return None
        
        try:
            # Combinación no-lineal agresiva para máxima creatividad
            innovation_vector = np.zeros_like(vectors[0])
            
            num_vectors = min(len(vectors), 4)  # Máximo 4 vectores
            for i, vector in enumerate(vectors[:num_vectors]):
                # Usar transformación no-lineal con diferentes frecuencias
                weight = np.sin(np.pi * i / num_vectors) * self.blend_weights[i]
                
                # Aplicar rotación aleatoria en subespacios
                rotated_vector = self._random_rotation(vector)
                innovation_vector += weight * rotated_vector
            
            # Añadir ruido significativo para innovación disruptiva
            noise = np.random.normal(0, self.creativity_noise * 2, innovation_vector.shape)
            innovation_vector += noise
            
            norm = np.linalg.norm(innovation_vector)
            if norm > 0:
                return innovation_vector / norm
            else:
                return self._insight_transform(vectors)
        except Exception as e:
            logger.error(f"Error en innovation_transform: {e}")
            return self._insight_transform(vectors)
    
    def _random_rotation(self, vector: np.ndarray) -> np.ndarray:
        """Aplica una rotación aleatoria suave al vector"""
        try:
            # Crear matriz de rotación aleatoria en 2D para subespacios
            dim = len(vector)
            if dim < 2:
                return vector  # No se puede rotar un vector 1D
                
            rotated = vector.copy()
            
            # Rotar en múltiples planos 2D aleatorios (máximo 3 rotaciones)
            num_rotations = min(3, dim // 2)
            for _ in range(num_rotations):
                i, j = np.random.choice(dim, 2, replace=False)
                theta = np.random.uniform(-np.pi/6, np.pi/6)  # Rotación suave ±30°
                
                cos_theta, sin_theta = np.cos(theta), np.sin(theta)
                
                new_i = rotated[i] * cos_theta - rotated[j] * sin_theta
                new_j = rotated[i] * sin_theta + rotated[j] * cos_theta
                
                rotated[i], rotated[j] = new_i, new_j
            
            return rotated
        except Exception as e:
            logger.debug(f"Error en random_rotation: {e}, devolviendo vector original")
            return vector
    
    def generate_vector_dream(self, memory_nodes: List[MemoryNode], dream_type: str, 
                             emotional_intensity: float = 0.5) -> Optional[VectorDream]:
        """
        Genera un sueño vectorial creativo
        
        Args:
            memory_nodes: Nodos de memoria para el contexto
            dream_type: Tipo de sueño (insight, strategy, connection, innovation)
            emotional_intensity: Intensidad emocional (0.0 - 1.0)
            
        Returns:
            VectorDream o None si falló
        """
        if not self.qwen_manager.is_loaded():
            logger.warning("Modelo Qwen no disponible para sueños vectoriales")
            return None
        
        # Extraer vectores de las memorias
        memory_vectors = self._extract_memory_vectors(memory_nodes)
        
        if not memory_vectors:
            logger.debug("No hay vectores disponibles para generar sueño")
            return None
        
        # Aplicar transformación específica del tipo de sueño
        transform_func = self.vector_transforms.get(dream_type, self._insight_transform)
        
        try:
            dream_vector = transform_func(memory_vectors)
            
            if dream_vector is None:
                logger.warning(f"Transformación {dream_type} falló")
                return None
            
            # Calcular coherencia del sueño
            coherence_score = self._calculate_coherence(dream_vector, memory_vectors)
            
            # Extraer conceptos fuente
            source_concepts = [node.id for node in memory_nodes[:3]]  # Top 3
            
            # Crear objeto VectorDream
            vector_dream = VectorDream(
                dream_vector=dream_vector,
                dream_type=dream_type,
                source_concepts=source_concepts,
                intensity=emotional_intensity,
                coherence_score=coherence_score,
                generation_method=transform_func.__name__
            )
            
            logger.info(f"Sueño vectorial {dream_type} generado (coherencia: {coherence_score:.3f})")
            return vector_dream
            
        except Exception as e:
            logger.error(f"Error generando sueño vectorial {dream_type}: {e}")
            return None
    
    def _calculate_coherence(self, dream_vector: np.ndarray, source_vectors: List[np.ndarray]) -> float:
        """Calcula la coherencia del sueño respecto a las memorias fuente"""
        if not source_vectors:
            return 0.0
        
        # Calcular similitud promedio con vectores fuente
        similarities = []
        
        for source_vector in source_vectors:
            similarity = np.dot(dream_vector, source_vector) / (
                np.linalg.norm(dream_vector) * np.linalg.norm(source_vector)
            )
            similarities.append(max(0, similarity))  # Solo similitudes positivas
        
        # Coherencia = promedio de similitudes, penalizado por dispersión
        mean_similarity = np.mean(similarities)
        similarity_std = np.std(similarities)
        
        # Penalizar alta dispersión (incoherencia)
        coherence = mean_similarity * (1 - similarity_std * 0.5)
        
        return max(0.0, min(1.0, coherence))  # Clamp a [0, 1]
    
    def interpret_dream_vector(self, vector_dream: VectorDream, top_k: int = 3) -> List[Tuple[str, float]]:
        """
        Interpreta un sueño vectorial encontrando conceptos similares
        
        Args:
            vector_dream: El sueño vectorial a interpretar
            top_k: Número de interpretaciones a devolver
            
        Returns:
            Lista de (concepto_texto, similitud)
        """
        if not self.qwen_manager.is_loaded():
            return []
        
        # Generar conceptos de interpretación
        interpretation_texts = [
            "nueva estrategia innovadora",
            "optimización de procesos", 
            "solución creativa emergente",
            "conexión conceptual profunda",
            "insight transformador",
            "patrón oculto revelado",
            "síntesis de conocimientos",
            "evolución cognitiva"
        ]
        
        interpretations = []
        dream_vector = vector_dream.dream_vector
        
        for text in interpretation_texts:
            try:
                concept_embedding = self.qwen_manager.get_embedding(text)
                if concept_embedding is not None:
                    # Asegurar dimensiones 1D
                    if concept_embedding.ndim > 1:
                        concept_embedding = concept_embedding.flatten()
                    
                    # Verificar compatibilidad de dimensiones
                    if dream_vector.shape == concept_embedding.shape:
                        # Calcular similitud con el sueño
                        similarity = np.dot(dream_vector, concept_embedding) / (
                            np.linalg.norm(dream_vector) * np.linalg.norm(concept_embedding)
                        )
                        interpretations.append((text, max(0, similarity)))
                    else:
                        logger.debug(f"Dimensión incompatible en interpretación: {dream_vector.shape} vs {concept_embedding.shape}")
                        # Usar similitud reducida como fallback
                        interpretations.append((text, 0.1))  # Puntuación baja por defecto
            except Exception as e:
                logger.debug(f"Error interpretando '{text}': {e}")
                continue
        
        # Si no hay interpretaciones válidas, usar fallbacks
        if not interpretations:
            fallback_interpretations = [
                ("concepto vectorial emergente", 0.5),
                ("patrón semántico detectado", 0.4),
                ("síntesis cognitiva", 0.3)
            ]
            return fallback_interpretations[:top_k]
        
        # Ordenar por similitud y devolver top_k
        interpretations.sort(key=lambda x: x[1], reverse=True)
        return interpretations[:top_k]
    
    def dream_to_text_seed(self, vector_dream: VectorDream) -> str:
        """
        Convierte un sueño vectorial en una semilla textual para planner.py
        
        Args:
            vector_dream: El sueño vectorial
            
        Returns:
            Texto semilla para el planificador
        """
        # Interpretar el sueño vectorial
        interpretations = self.interpret_dream_vector(vector_dream, top_k=2)
        
        if not interpretations:
            # Fallback basado en el tipo de sueño
            fallback_seeds = {
                "insight": "Nueva comprensión emergente detectada",
                "strategy": "Estrategia innovadora desarrollada", 
                "connection": "Conexión inesperada descubierta",
                "innovation": "Innovación disruptiva emergente"
            }
            interpretation_text = fallback_seeds.get(vector_dream.dream_type, "Concepto nuevo emergente")
        else:
            # Usar la interpretación más fuerte
            interpretation_text = interpretations[0][0]
        
        # Crear semilla textual enriquecida
        coherence_level = "alta" if vector_dream.coherence_score > 0.7 else "media" if vector_dream.coherence_score > 0.4 else "baja"
        intensity_level = "intensa" if vector_dream.intensity > 0.7 else "moderada" if vector_dream.intensity > 0.4 else "suave"
        
        text_seed = f"Sueño {vector_dream.dream_type}: {interpretation_text} (coherencia {coherence_level}, intensidad {intensity_level})"
        
        logger.debug(f"Sueño vectorial convertido a semilla textual: {text_seed[:50]}...")
        return text_seed
    
    def get_dream_stats(self) -> Dict[str, Any]:
        """Obtiene estadísticas de generación de sueños vectoriales"""
        return {
            "qwen_model_loaded": self.qwen_manager.is_loaded(),
            "model_path": self.qwen_model_path,
            "vector_transforms": list(self.vector_transforms.keys()),
            "creativity_noise": self.creativity_noise,
            "transform_strength": self.transform_strength
        }
    
    def adjust_creativity(self, noise_level: float, transform_strength: float):
        """Ajusta parámetros de creatividad"""
        self.creativity_noise = max(0.0, min(1.0, noise_level))
        self.transform_strength = max(0.0, min(1.0, transform_strength))
        logger.info(f"Creatividad ajustada: ruido={self.creativity_noise:.2f}, fuerza={self.transform_strength:.2f}")

    # Método de compatibilidad con la API anterior
    def generate_dream(self, memory_nodes: List[MemoryNode], dream_type: str, 
                      emotional_tone: str = "neutral") -> str:
        """
        Método de compatibilidad - genera sueño vectorial y lo convierte a texto
        """
        # Mapear tono emocional a intensidad
        intensity_map = {"neutral": 0.5, "inspirador": 0.8, "calmado": 0.3, "energico": 0.9}
        emotional_intensity = intensity_map.get(emotional_tone, 0.5)
        
        # Generar sueño vectorial
        vector_dream = self.generate_vector_dream(memory_nodes, dream_type, emotional_intensity)
        
        if vector_dream:
            # Convertir a texto semilla
            return self.dream_to_text_seed(vector_dream)
        else:
            # Fallback textual si falla vector
            fallback_dreams = {
                "insight": "Insight emergente detectado en vectores",
                "strategy": "Estrategia vectorial desarrollada",
                "connection": "Conexión vectorial descubierta", 
                "innovation": "Innovación vectorial emergente"
            }
            return fallback_dreams.get(dream_type, "Sueño vectorial generado")


# Función de utilidad para integración
def create_vector_dream_guide(qwen_model_path: str = None) -> VectorDreamGuide:
    """Factory function para crear guía de sueños vectoriales"""
    return VectorDreamGuide(qwen_model_path)

# Compatibilidad hacia atrás
def create_dream_guide(model_path: str = None, use_local: bool = True) -> VectorDreamGuide:
    """Legacy function que ahora crea VectorDreamGuide"""
    logger.info("Usando nueva VectorDreamGuide - los bebés sueñan en vectores 😴🧠")
    return VectorDreamGuide(model_path)


if __name__ == "__main__":
    # Demo del sistema de sueños vectoriales
    logging.basicConfig(level=logging.INFO)
    
    # Crear guía de sueños vectoriales
    guide = create_vector_dream_guide()
    
    # Simular memorias
    class MockMemoryNode:
        def __init__(self, content: str, tags: List[str], node_id: str):
            self.content = content
            self.tags = tags
            self.id = node_id
    
    mock_memories = [
        MockMemoryNode("Experiencia de aprendizaje exitosa", ["aprendizaje", "éxito"], "mem_1"),
        MockMemoryNode("Optimización de memoria detectada", ["optimización", "memoria"], "mem_2"),
        MockMemoryNode("Error resuelto creativamente", ["error", "solución", "creatividad"], "mem_3")
    ]
    
    print("=== Demo de Vector Dream Guide 🧠💫 ===")
    print("Los bebés Evolutio sueñan en vectores, no en palabras 😴")
    
    # Generar sueños vectoriales de diferentes tipos
    for dream_type in ["insight", "strategy", "connection", "innovation"]:
        print(f"\n🔮 Generando sueño {dream_type}...")
        
        vector_dream = guide.generate_vector_dream(mock_memories, dream_type, emotional_intensity=0.6)
        
        if vector_dream:
            print(f"✅ Sueño vectorial generado:")
            print(f"   Tipo: {vector_dream.dream_type}")
            print(f"   Dimensión: {len(vector_dream.dream_vector)}")
            print(f"   Coherencia: {vector_dream.coherence_score:.3f}")
            print(f"   Intensidad: {vector_dream.intensity:.3f}")
            print(f"   Método: {vector_dream.generation_method}")
            
            # Interpretar el sueño
            interpretations = guide.interpret_dream_vector(vector_dream, top_k=2)
            print(f"   Interpretaciones:")
            for concept, similarity in interpretations:
                print(f"     - {concept}: {similarity:.3f}")
            
            # Convertir a semilla textual
            text_seed = guide.dream_to_text_seed(vector_dream)
            print(f"   Semilla textual: {text_seed}")
        else:
            print(f"❌ No se pudo generar sueño {dream_type}")
    
    # Mostrar estadísticas
    stats = guide.get_dream_stats()
    print(f"\n📊 Estadísticas de sueños vectoriales:")
    for key, value in stats.items():
        print(f"   {key}: {value}")