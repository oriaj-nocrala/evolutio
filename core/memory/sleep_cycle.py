"""
Sistema de Sueños Cognitivos para Evolutio
Implementa consolidación de memorias tipo REM + creatividad estructurada
"""
import logging
import random
import numpy as np
from typing import List, Dict, Any, Optional, Tuple
from datetime import datetime, timedelta
from dataclasses import dataclass
from pathlib import Path
import json
import math

from .tree_memory import TreeMemory, MemoryNode
from .vector_memory import VectorMemory
from ..energy_manager import EnergyManager, OperationType
from .dream_llm_guide import VectorDreamGuide, create_dream_guide

logger = logging.getLogger(__name__)

@dataclass
class DreamResult:
    """Resultado de una sesión de sueños"""
    memories_purged: int
    memories_consolidated: int
    dreams_created: int
    insights_generated: int
    duration_seconds: float
    energy_consumed: float
    creativity_score: float

@dataclass
class CreativeDream:
    """Representa un sueño creativo generado"""
    id: str
    type: str  # "insight", "strategy", "connection", "innovation"
    content: str
    source_memories: List[str]  # IDs de memorias que lo inspiraron
    confidence: float
    potential_value: float
    created_at: datetime
    validated: bool = False

class SleepCycle:
    """
    Sistema de consolidación de memorias y creatividad estructurada
    Inspirado en el ciclo de sueño REM humano
    """
    
    def __init__(self, tree_memory: TreeMemory, vector_memory: VectorMemory, energy_manager: EnergyManager):
        self.tree_memory = tree_memory
        self.vector_memory = vector_memory
        self.energy_manager = energy_manager
        
        # Parámetros de consolidación
        self.retention_threshold = 0.3  # Umbral para mantener memorias
        self.consolidation_decay = 0.1  # Factor de decaimiento
        self.dream_rate = 0.25  # Probabilidad de generar sueños (aumentada)
        
        # Parámetros creativos
        self.creativity_threshold = 0.6  # Umbral para creatividad
        self.max_dreams_per_cycle = 5
        self.connection_strength_min = 0.2  # Reducido de 0.4 a 0.2 para generar más sueños
        
        # Registro de sueños
        self.dreams: List[CreativeDream] = []
        self.sleep_sessions: List[DreamResult] = []
        
        # Cargar patrones creativos
        self.creativity_patterns = self._load_creativity_patterns()
        
        # Inicializar guía LLM para sueños
        self.dream_guide = create_dream_guide(
            model_path=None,  # Usar modelo por defecto
            use_local=True
        )
        
        logger.info("SleepCycle inicializado para consolidación cognitiva")
    
    def _load_creativity_patterns(self) -> Dict[str, Any]:
        """Carga patrones creativos desde archivo JSON"""
        try:
            patterns_file = Path(__file__).parent / "creativity_patterns.json"
            with open(patterns_file, 'r', encoding='utf-8') as f:
                patterns = json.load(f)
            logger.info("Patrones creativos cargados exitosamente")
            return patterns
        except Exception as e:
            logger.warning(f"No se pudieron cargar patrones creativos: {e}")
            return self._get_default_patterns()
    
    def _get_default_patterns(self) -> Dict[str, Any]:
        """Patrones creativos por defecto si no se puede cargar el archivo"""
        return {
            "dream_patterns": {
                "insight": {
                    "templates": ["Al combinar {concept1} con {concept2}, descubrí que {insight}"],
                    "insights": ["una nueva solución", "una mejora de eficiencia"]
                }
            },
            "probabilistic_weights": {"insight": 1.0}
        }
    
    def should_enter_sleep(self, current_energy: float, cycles_since_last_sleep: int) -> bool:
        """Determina si es momento de entrar en ciclo de sueño"""
        
        # Condiciones para activar sueño
        energy_low = current_energy < 10.0  # Energía baja
        time_passed = cycles_since_last_sleep >= 25  # Cada 25 ciclos
        memory_full = len(self.tree_memory.nodes) > 150  # Memoria saturada
        
        should_sleep = energy_low or time_passed or memory_full
        
        if should_sleep:
            logger.info(f"Activando ciclo de sueño: energía={current_energy:.1f}, ciclos={cycles_since_last_sleep}, memorias={len(self.tree_memory.nodes)}")
        
        return should_sleep
    
    def consolidate_memory(self) -> DreamResult:
        """
        Fase 1: Consolidación de memorias
        Elimina memorias irrelevantes y fortalece las importantes
        """
        start_time = datetime.now()
        initial_count = len(self.tree_memory.nodes)
        
        # Consumir energía para consolidación
        if not self.energy_manager.consume_energy(OperationType.CONSOLIDATE_MEMORY, "Consolidación nocturna"):
            logger.warning("Energía insuficiente para consolidación")
            return DreamResult(0, 0, 0, 0, 0.0, 0.0, 0.0)
        
        memories_to_purge = []
        memories_to_strengthen = []
        
        # Evaluar cada memoria
        for node in self.tree_memory.nodes.values():
            retention_score = self._calculate_retention_score(node)
            
            if retention_score < self.retention_threshold:
                memories_to_purge.append(node.id)
            elif retention_score > 0.8:
                memories_to_strengthen.append(node.id)
        
        # Purgar memorias irrelevantes
        purged_count = 0
        for node_id in memories_to_purge:
            if self._safe_to_purge(node_id):
                self.tree_memory._remove_node(node_id)
                purged_count += 1
        
        # Fortalecer memorias importantes
        consolidated_count = 0
        for node_id in memories_to_strengthen:
            if node_id in self.tree_memory.nodes:
                node = self.tree_memory.nodes[node_id]
                node.success_score = min(1.0, node.success_score * 1.1)  # Aumentar importancia
                node.accessed_count += 1
                consolidated_count += 1
        
        # Reorganizar conexiones
        self._reorganize_tree()
        
        duration = (datetime.now() - start_time).total_seconds()
        
        logger.info(f"Consolidación completada: {purged_count} purgadas, {consolidated_count} consolidadas")
        
        return DreamResult(
            memories_purged=purged_count,
            memories_consolidated=consolidated_count,
            dreams_created=0,
            insights_generated=0,
            duration_seconds=duration,
            energy_consumed=3.0,
            creativity_score=0.0
        )
    
    def dream_creatively(self) -> DreamResult:
        """
        Fase 2: Creatividad estructurada
        Combina memorias para generar nuevas ideas y conexiones
        """
        start_time = datetime.now()
        
        # Consumir energía para soñar
        if not self.energy_manager.consume_energy(OperationType.DREAM_SYNTHESIS, "Sueños creativos"):
            logger.warning("Energía insuficiente para soñar")
            return DreamResult(0, 0, 0, 0, 0.0, 0.0, 0.0)
        
        dreams_created = 0
        insights_generated = 0
        creativity_scores = []
        
        # Generar múltiples sueños
        for attempt in range(self.max_dreams_per_cycle):
            if random.random() < self.dream_rate:
                dream = self._generate_creative_dream()
                if dream:
                    self.dreams.append(dream)
                    dreams_created += 1
                    creativity_scores.append(dream.confidence)
                    
                    # Registrar insight si es prometedor
                    if dream.potential_value > 0.7:
                        insights_generated += 1
                        self._create_insight_memory(dream)
                else:
                    logger.debug(f"No se pudo generar sueño en intento {attempt + 1}")
        
        # Generar conexiones emergentes
        self._generate_emergent_connections()
        
        duration = (datetime.now() - start_time).total_seconds()
        avg_creativity = np.mean(creativity_scores) if creativity_scores else 0.0
        
        logger.info(f"Sueños creativos: {dreams_created} sueños, {insights_generated} insights generados")
        
        return DreamResult(
            memories_purged=0,
            memories_consolidated=0,
            dreams_created=dreams_created,
            insights_generated=insights_generated,
            duration_seconds=duration,
            energy_consumed=4.0,
            creativity_score=avg_creativity
        )
    
    def full_sleep_cycle(self) -> DreamResult:
        """Ciclo completo de sueño: consolidación + creatividad"""
        logger.info("🌙 Iniciando ciclo completo de sueño cognitivo")
        
        # Fase 1: Consolidación
        consolidation_result = self.consolidate_memory()
        
        # Fase 2: Creatividad (solo si hay energía)
        if self.energy_manager.current_energy > 5.0:
            dream_result = self.dream_creatively()
            
            # Combinar resultados
            combined_result = DreamResult(
                memories_purged=consolidation_result.memories_purged,
                memories_consolidated=consolidation_result.memories_consolidated,
                dreams_created=dream_result.dreams_created,
                insights_generated=dream_result.insights_generated,
                duration_seconds=consolidation_result.duration_seconds + dream_result.duration_seconds,
                energy_consumed=consolidation_result.energy_consumed + dream_result.energy_consumed,
                creativity_score=dream_result.creativity_score
            )
        else:
            combined_result = consolidation_result
        
        # Guardar sesión de sueño
        self.sleep_sessions.append(combined_result)
        
        logger.info(f"🌅 Ciclo de sueño completado: {combined_result.dreams_created} sueños, {combined_result.insights_generated} insights")
        
        return combined_result
    
    def _calculate_retention_score(self, node: MemoryNode) -> float:
        """Calcula puntuación de retención según el algoritmo del doc"""
        
        # Tiempo desde última consulta
        time_factor = 1.0
        if node.last_accessed:
            hours_since = (datetime.now() - node.last_accessed).total_seconds() / 3600
            time_factor = max(0.1, 1.0 - (hours_since * 0.01))  # Decaimiento temporal
        
        # Cálculo según fórmula del doc (usando success_score como importance)
        retention_score = (
            node.success_score * 0.4 +
            math.log1p(node.accessed_count) * 0.3 +
            len(node.children_ids) * 0.2 +
            (1.0 if node.success_score > 0.7 else 0.0) * 0.1
        ) * time_factor
        
        return min(1.0, retention_score)
    
    def _safe_to_purge(self, node_id: str) -> bool:
        """Verifica si es seguro purgar una memoria"""
        if node_id not in self.tree_memory.nodes:
            return False
        
        node = self.tree_memory.nodes[node_id]
        
        # No purgar memorias críticas
        if node.success_score > 0.8:
            return False
        
        # No purgar memorias recientes muy exitosas
        if node.success_score > 0.8 and node.accessed_count > 3:
            return False
        
        # No purgar nodos con muchas conexiones
        if len(node.children_ids) > 3:
            return False
        
        return True
    
    def _reorganize_tree(self):
        """Reorganiza el árbol de memorias para mayor eficiencia"""
        # Identificar nodos huérfanos
        orphaned_nodes = []
        for node in self.tree_memory.nodes.values():
            if not node.parent_id and node.id != "root":
                orphaned_nodes.append(node)
        
        # Reconectar nodos huérfanos
        for node in orphaned_nodes:
            best_parent = self._find_best_parent(node)
            if best_parent:
                node.parent_id = best_parent.id
                best_parent.children_ids.append(node.id)
        
        logger.debug(f"Reorganización: {len(orphaned_nodes)} nodos huérfanos reconectados")
    
    def _find_best_parent(self, node: MemoryNode) -> Optional[MemoryNode]:
        """Encuentra el mejor padre para un nodo huérfano"""
        best_parent = None
        best_similarity = 0.0
        
        for candidate in self.tree_memory.nodes.values():
            if candidate.id != node.id and len(candidate.children_ids) < 4:  # K=4 límite
                # Calcular similitud semántica
                similarity = self._calculate_semantic_similarity(node, candidate)
                if similarity > best_similarity:
                    best_similarity = similarity
                    best_parent = candidate
        
        return best_parent if best_similarity > 0.3 else None
    
    def _calculate_semantic_similarity(self, node1: MemoryNode, node2: MemoryNode) -> float:
        """Calcula similitud semántica entre dos nodos"""
        # Tags en común
        common_tags = set(node1.tags) & set(node2.tags)
        tag_similarity = len(common_tags) / max(len(node1.tags), len(node2.tags), 1)
        
        # Similitud en contenido (simplificada)
        content_words1 = set(node1.content.lower().split())
        content_words2 = set(node2.content.lower().split())
        content_similarity = len(content_words1 & content_words2) / max(len(content_words1), len(content_words2), 1)
        
        # Bonus si ambos nodos tienen éxito alto (conexión por performance)
        success_bonus = 0.0
        if node1.success_score > 0.5 and node2.success_score > 0.5:
            success_bonus = 0.1
        
        # Bonus base para evitar 0 absoluto
        base_bonus = 0.05
        
        final_similarity = (tag_similarity * 0.6) + (content_similarity * 0.4) + success_bonus + base_bonus
        
        return min(1.0, final_similarity)
    
    def _generate_creative_dream(self) -> Optional[CreativeDream]:
        """Genera un sueño creativo combinando memorias con patrones estructurados"""
        
        # Seleccionar 2 caminos aleatorios del árbol
        path1 = self._select_random_path()
        path2 = self._select_random_path()
        
        logger.debug(f"Caminos seleccionados: path1={len(path1)} nodos, path2={len(path2)} nodos")
        
        if not path1 or not path2 or path1 == path2:
            logger.debug("Caminos inválidos o idénticos")
            return None
        
        # Encontrar puntos de conexión semántica
        connections = self._find_semantic_connections(path1, path2)
        
        if not connections:
            logger.debug("No se encontraron conexiones semánticas suficientes")
            return None
        
        # Seleccionar tipo de sueño usando pesos probabilísticos
        dream_type = self._select_dream_type()
        
        # Generar sueño usando LLM guide o fallback
        dream_content = self._generate_llm_guided_dream(connections, dream_type, path1, path2)
        
        # Calcular métricas mejoradas
        confidence = self._calculate_dream_confidence(connections, dream_type)
        potential_value = self._calculate_dream_potential(connections, dream_type)
        
        dream = CreativeDream(
            id=f"dream_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{random.randint(1000, 9999)}",
            type=dream_type,
            content=dream_content,
            source_memories=[node.id for node in path1 + path2],
            confidence=confidence,
            potential_value=potential_value,
            created_at=datetime.now()
        )
        
        return dream
    
    def _select_random_path(self) -> List[MemoryNode]:
        """Selecciona un camino aleatorio del árbol de memorias"""
        if not self.tree_memory.nodes:
            return []
        
        # Comenzar desde un nodo aleatorio
        start_node = random.choice(list(self.tree_memory.nodes.values()))
        path = [start_node]
        
        # Seguir conexiones aleatoriamente
        current = start_node
        for _ in range(3):  # Camino máximo de 3 nodos
            if current.children_ids:
                next_id = random.choice(current.children_ids)
                if next_id in self.tree_memory.nodes:
                    current = self.tree_memory.nodes[next_id]
                    path.append(current)
                else:
                    break
            else:
                break
        
        return path
    
    def _find_semantic_connections(self, path1: List[MemoryNode], path2: List[MemoryNode]) -> List[Tuple[MemoryNode, MemoryNode]]:
        """Encuentra conexiones semánticas entre dos caminos"""
        connections = []
        
        for node1 in path1:
            for node2 in path2:
                similarity = self._calculate_semantic_similarity(node1, node2)
                logger.debug(f"Similaridad entre {node1.id} y {node2.id}: {similarity:.3f}")
                if similarity > self.connection_strength_min:
                    connections.append((node1, node2))
                    logger.debug(f"Conexión encontrada: {node1.id} <-> {node2.id} (sim: {similarity:.3f})")
        
        logger.debug(f"Total conexiones encontradas: {len(connections)}")
        return connections
    
    def _generate_llm_guided_dream(self, connections: List[Tuple[MemoryNode, MemoryNode]], 
                                  dream_type: str, path1: List[MemoryNode], path2: List[MemoryNode]) -> str:
        """Genera sueño usando LLM guide con fallback a patrones"""
        
        # Combinar nodos de ambos caminos para contexto
        all_nodes = path1 + path2
        
        # Seleccionar tono emocional
        emotional_tone = self._select_emotional_tone() or "neutral"
        
        try:
            # Usar LLM guide para generar contenido
            dream_content = self.dream_guide.generate_dream(
                memory_nodes=all_nodes,
                dream_type=dream_type,
                emotional_tone=emotional_tone
            )
            
            logger.debug(f"Sueño generado con LLM guide: {dream_type}")
            return dream_content
            
        except Exception as e:
            logger.warning(f"Error en LLM guide, usando fallback: {e}")
            # Fallback a método original mejorado
            return self._synthesize_enhanced_dream_content(connections, dream_type)
    
    def _select_dream_type(self) -> str:
        """Selecciona tipo de sueño usando pesos probabilísticos"""
        weights = self.creativity_patterns.get("probabilistic_weights", {"insight": 1.0})
        
        # Crear lista ponderada
        weighted_types = []
        for dream_type, weight in weights.items():
            weighted_types.extend([dream_type] * int(weight * 100))
        
        return random.choice(weighted_types) if weighted_types else "insight"
    
    def _synthesize_enhanced_dream_content(self, connections: List[Tuple[MemoryNode, MemoryNode]], dream_type: str) -> str:
        """Sintetiza contenido del sueño usando patrones creativos avanzados"""
        
        if not connections:
            return "Sueño abstracto sin conexiones claras"
        
        # Obtener patrones para este tipo de sueño
        patterns = self.creativity_patterns.get("dream_patterns", {})
        dream_patterns = patterns.get(dream_type, {})
        
        if not dream_patterns:
            return self._synthesize_dream_content(connections, dream_type)
        
        # Seleccionar template aleatorio
        templates = dream_patterns.get("templates", [])
        if not templates:
            return self._synthesize_dream_content(connections, dream_type)
        
        template = random.choice(templates)
        connection = random.choice(connections)
        
        # Extraer conceptos mejorados
        concept1 = self._extract_enhanced_concept(connection[0])
        concept2 = self._extract_enhanced_concept(connection[1])
        
        # Obtener elementos específicos del tipo de sueño
        type_elements = self._get_type_specific_elements(dream_type, dream_patterns)
        
        # Generar contenido usando template
        try:
            dream_content = template.format(
                concept1=concept1,
                concept2=concept2,
                method1=concept1,
                method2=concept2,
                technique1=concept1,
                technique2=concept2,
                element1=concept1,
                element2=concept2,
                **type_elements
            )
            
            # Agregar tono emocional
            emotional_tone = self._select_emotional_tone()
            if emotional_tone:
                dream_content = f"{dream_content} [{emotional_tone}]"
            
            return dream_content
            
        except KeyError as e:
            logger.warning(f"Error en template de sueño: {e}")
            return self._synthesize_dream_content(connections, dream_type)
    
    def _get_type_specific_elements(self, dream_type: str, dream_patterns: Dict) -> Dict[str, str]:
        """Obtiene elementos específicos para cada tipo de sueño"""
        elements = {}
        
        if dream_type == "insight":
            insights = dream_patterns.get("insights", ["una nueva perspectiva"])
            elements["insight"] = random.choice(insights)
            
        elif dream_type == "strategy":
            methods = dream_patterns.get("methods", ["análisis", "síntesis"])
            objectives = dream_patterns.get("objectives", ["optimización"])
            elements["objective"] = random.choice(objectives)
            
        elif dream_type == "connection":
            relationships = dream_patterns.get("relationships", ["sinergia"])
            elements["relationship"] = random.choice(relationships)
            
        elif dream_type == "innovation":
            innovations = dream_patterns.get("innovations", ["nueva solución"])
            elements["innovation"] = random.choice(innovations)
        
        return elements
    
    def _extract_enhanced_concept(self, node: MemoryNode) -> str:
        """Extrae concepto mejorado de un nodo de memoria"""
        if node.tags:
            # Priorizar tags más semánticamente ricos
            semantic_tags = [tag for tag in node.tags if len(tag) > 3]
            if semantic_tags:
                return random.choice(semantic_tags)
        
        # Extraer conceptos del contenido
        words = node.content.split()
        significant_words = [w for w in words if len(w) > 4 and w.isalpha()]
        
        if significant_words:
            return random.choice(significant_words)
        
        return node.tags[0] if node.tags else "concepto"
    
    def _select_emotional_tone(self) -> Optional[str]:
        """Selecciona tono emocional para el sueño"""
        emotion_categories = self.creativity_patterns.get("emotional_tones", {})
        
        if not emotion_categories:
            return None
        
        # Seleccionar categoría aleatoria
        category = random.choice(list(emotion_categories.keys()))
        tones = emotion_categories[category]
        
        return random.choice(tones) if tones else None
    
    def _calculate_dream_confidence(self, connections: List[Tuple[MemoryNode, MemoryNode]], dream_type: str) -> float:
        """Calcula confianza mejorada del sueño"""
        base_confidence = 0.5
        
        # Bonus por número de conexiones
        connection_bonus = min(0.3, len(connections) * 0.1)
        
        # Bonus por calidad de las memorias fuente
        avg_success_score = np.mean([
            (node1.success_score + node2.success_score) / 2 
            for node1, node2 in connections
        ])
        quality_bonus = avg_success_score * 0.2
        
        # Bonus por tipo de sueño
        type_bonus = {"insight": 0.1, "innovation": 0.15, "strategy": 0.05, "connection": 0.0}.get(dream_type, 0.0)
        
        return min(1.0, base_confidence + connection_bonus + quality_bonus + type_bonus)
    
    def _calculate_dream_potential(self, connections: List[Tuple[MemoryNode, MemoryNode]], dream_type: str) -> float:
        """Calcula potencial mejorado del sueño"""
        base_potential = 0.4
        
        # Bonus por diversidad de tags
        all_tags = set()
        for node1, node2 in connections:
            all_tags.update(node1.tags + node2.tags)
        
        diversity_bonus = min(0.3, len(all_tags) * 0.05)
        
        # Bonus por tipo de sueño
        type_multiplier = {"innovation": 1.2, "insight": 1.1, "strategy": 1.0, "connection": 0.9}.get(dream_type, 1.0)
        
        return min(1.0, (base_potential + diversity_bonus) * type_multiplier)
    
    def _synthesize_dream_content(self, connections: List[Tuple[MemoryNode, MemoryNode]], dream_type: str) -> str:
        """Sintetiza contenido del sueño basado en conexiones"""
        
        if not connections:
            return "Sueño abstracto sin conexiones claras"
        
        templates = {
            "insight": "Insight: Combinando {concept1} con {concept2} podría generar {outcome}",
            "strategy": "Estrategia: Usar {method1} junto con {method2} para optimizar {objective}",
            "connection": "Conexión: {element1} y {element2} están relacionados por {relationship}",
            "innovation": "Innovación: Fusionar {technique1} con {technique2} para crear {innovation}"
        }
        
        template = templates.get(dream_type, templates["insight"])
        connection = random.choice(connections)
        
        # Extraer conceptos clave
        concept1 = self._extract_key_concept(connection[0])
        concept2 = self._extract_key_concept(connection[1])
        
        # Generar resultado creativo
        outcomes = ["nueva solución", "mejora de eficiencia", "enfoque innovador", "optimización", "descubrimiento"]
        outcome = random.choice(outcomes)
        
        return template.format(
            concept1=concept1,
            concept2=concept2,
            method1=concept1,
            method2=concept2,
            objective=outcome,
            element1=concept1,
            element2=concept2,
            relationship="sinergia cognitiva",
            technique1=concept1,
            technique2=concept2,
            innovation=outcome,
            outcome=outcome
        )
    
    def _extract_key_concept(self, node: MemoryNode) -> str:
        """Extrae concepto clave de un nodo de memoria"""
        if node.tags:
            return node.tags[0]
        
        # Extraer primera palabra significativa del contenido
        words = node.content.split()
        significant_words = [w for w in words if len(w) > 3 and w.isalpha()]
        
        return significant_words[0] if significant_words else "concepto"
    
    def _create_insight_memory(self, dream: CreativeDream):
        """Crea una memoria basada en un insight del sueño"""
        insight_memory = self.tree_memory.create_memory(
            summary=f"Insight de sueño: {dream.type}",
            content=dream.content,
            tags=["sueño", "insight", "creatividad", dream.type],
            success_score=dream.confidence
        )
        
        if insight_memory:
            # Conectar con memorias fuente (usando jerarquía padre-hijo)
            for source_id in dream.source_memories:
                if source_id in self.tree_memory.nodes:
                    # Crear conexión jerárquica si es apropiada
                    source_node = self.tree_memory.nodes[source_id]
                    if len(source_node.children_ids) < 4:  # K=4 límite
                        insight_memory.parent_id = source_id
                        source_node.children_ids.append(insight_memory.id)
                        break
            
            # Añadir al índice vectorial
            self.vector_memory.add_memory_to_index(insight_memory)
            
            logger.info(f"Insight creado: {insight_memory.id}")
    
    def _generate_emergent_connections(self):
        """Genera conexiones emergentes entre memorias distantes"""
        high_value_memories = [
            node for node in self.tree_memory.nodes.values()
            if node.success_score > 0.7 and len(node.children_ids) < 3
        ]
        
        # Crear conexiones entre memorias valiosas
        for _ in range(min(3, len(high_value_memories) // 2)):
            if len(high_value_memories) >= 2:
                node1 = random.choice(high_value_memories)
                node2 = random.choice(high_value_memories)
                
                if node1.id != node2.id and node2.id not in node1.children_ids:
                    similarity = self._calculate_semantic_similarity(node1, node2)
                    if similarity > 0.4:
                        # Crear conexión jerárquica si es apropiada
                        if len(node1.children_ids) < 4:
                            node1.children_ids.append(node2.id)
                            node2.parent_id = node1.id
                            logger.debug(f"Conexión emergente: {node1.id} → {node2.id}")
    
    def get_dream_summary(self) -> Dict[str, Any]:
        """Obtiene resumen de actividad de sueños"""
        summary = {
            "total_dreams": len(self.dreams),
            "validated_dreams": len([d for d in self.dreams if d.validated]),
            "avg_creativity": np.mean([d.confidence for d in self.dreams]) if self.dreams else 0.0,
            "sleep_sessions": len(self.sleep_sessions),
            "total_insights": sum(session.insights_generated for session in self.sleep_sessions),
            "recent_dreams": [
                {
                    "id": dream.id,
                    "type": dream.type,
                    "content": dream.content[:100] + "..." if len(dream.content) > 100 else dream.content,
                    "confidence": dream.confidence,
                    "created_at": dream.created_at.isoformat()
                }
                for dream in self.dreams[-5:]  # Últimos 5 sueños
            ]
        }
        
        # Agregar estadísticas del LLM guide
        if hasattr(self, 'dream_guide') and self.dream_guide:
            summary["vector_dream_stats"] = self.dream_guide.get_dream_stats()
        
        return summary
    
    def save_dreams_to_file(self, filepath: str):
        """Guarda sueños en archivo JSON"""
        dreams_data = {
            "dreams": [
                {
                    "id": dream.id,
                    "type": dream.type,
                    "content": dream.content,
                    "source_memories": dream.source_memories,
                    "confidence": dream.confidence,
                    "potential_value": dream.potential_value,
                    "created_at": dream.created_at.isoformat(),
                    "validated": dream.validated
                }
                for dream in self.dreams
            ],
            "sleep_sessions": [
                {
                    "memories_purged": session.memories_purged,
                    "memories_consolidated": session.memories_consolidated,
                    "dreams_created": session.dreams_created,
                    "insights_generated": session.insights_generated,
                    "duration_seconds": session.duration_seconds,
                    "energy_consumed": session.energy_consumed,
                    "creativity_score": session.creativity_score
                }
                for session in self.sleep_sessions
            ]
        }
        
        with open(filepath, 'w') as f:
            json.dump(dreams_data, f, indent=2)
        
        logger.info(f"Sueños guardados en: {filepath}")

# Función de utilidad para integración
def create_sleep_cycle(tree_memory: TreeMemory, vector_memory: VectorMemory, energy_manager: EnergyManager) -> SleepCycle:
    """Factory function para crear ciclo de sueño"""
    return SleepCycle(tree_memory, vector_memory, energy_manager)