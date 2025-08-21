"""
Sistema de Memoria Vectorial de Evolutio
Proporciona búsqueda semántica sobre el árbol de memoria jerárquica.
"""
from typing import List, Tuple, Dict, Any, Optional
import numpy as np
import faiss
from sentence_transformers import SentenceTransformer
import pickle
import os
import logging
from dataclasses import dataclass

from .tree_memory import TreeMemory, MemoryNode
from .embedding_learner import EmbeddingLearner

logger = logging.getLogger(__name__)


@dataclass
class SearchResult:
    """Resultado de búsqueda semántica"""
    node: MemoryNode
    similarity_score: float
    distance: float


class VectorMemory:
    """
    Sistema de memoria vectorial que proporciona búsqueda semántica
    sobre la memoria jerárquica usando embeddings y FAISS.
    """
    
    def __init__(self, tree_memory: TreeMemory, 
                 model_name: str = "all-MiniLM-L6-v2",
                 dimension: int = 384,
                 evolutio_id: str = "evolutio_baby_001",
                 enable_learning: bool = True):
        """
        Inicializa el sistema de memoria vectorial.
        
        Args:
            tree_memory: Instancia del sistema de memoria jerárquica
            model_name: Nombre del modelo de sentence-transformers
            dimension: Dimensión de los embeddings
            evolutio_id: ID del agente Evolutio
            enable_learning: Habilitar aprendizaje vectorial evolutivo
        """
        self.tree_memory = tree_memory
        self.dimension = dimension
        self.model_name = model_name
        self.evolutio_id = evolutio_id
        self.enable_learning = enable_learning
        
        # Cargar modelo de embeddings
        logger.info(f"Cargando modelo de embeddings: {model_name}")
        self.embedding_model = SentenceTransformer(model_name)
        
        # Inicializar aprendizaje vectorial evolutivo
        self.vector_learner = None
        if enable_learning:
            qwen_model_path = "/home/oriaj/Prog/Python/evolutio/ml-models/Qwen3-Embedding-8B-Q6_K.gguf"
            if os.path.exists(qwen_model_path):
                self.vector_learner = EmbeddingLearner(evolutio_id, qwen_model_path)
                logger.info("🧠 Sistema de aprendizaje vectorial evolutivo activado")
            else:
                logger.warning(f"Modelo Qwen no encontrado: {qwen_model_path}")
        
        # Inicializar índice FAISS
        self.index = faiss.IndexFlatIP(dimension)  # Inner Product (cosine similarity)
        self.node_id_to_index: Dict[str, int] = {}
        self.index_to_node_id: Dict[int, str] = {}
        
        # Construir índice inicial
        self._build_initial_index()
        
        logger.info(f"VectorMemory inicializada con {self.index.ntotal} vectores")
    
    def _build_initial_index(self):
        """Construye el índice inicial con todos los nodos existentes"""
        if not self.tree_memory.nodes:
            logger.info("No hay nodos existentes para indexar")
            return
        
        # Generar embeddings para todos los nodos
        texts = []
        node_ids = []
        
        for node_id, node in self.tree_memory.nodes.items():
            # Combinar summary y content para el embedding
            text = f"{node.summary} {node.content}"
            texts.append(text)
            node_ids.append(node_id)
        
        if texts:
            embeddings = self.embedding_model.encode(texts, show_progress_bar=True)
            
            # Normalizar para similitud coseno
            embeddings = embeddings / np.linalg.norm(embeddings, axis=1, keepdims=True)
            
            # Añadir al índice FAISS
            self.index.add(embeddings.astype('float32'))
            
            # Mantener mapeo
            for i, node_id in enumerate(node_ids):
                self.node_id_to_index[node_id] = i
                self.index_to_node_id[i] = node_id
                
                # Guardar embedding en el nodo
                node = self.tree_memory.nodes[node_id]
                node.embedding = embeddings[i].tolist()
        
        logger.info(f"Índice construido con {len(texts)} nodos")
    
    def add_memory_to_index(self, node: MemoryNode):
        """
        Añade un nodo de memoria al índice vectorial.
        
        Args:
            node: Nodo de memoria a añadir
        """
        if node.id in self.node_id_to_index:
            logger.warning(f"Nodo {node.id} ya está en el índice")
            return
        
        # Generar embedding
        text = f"{node.summary} {node.content}"
        embedding = self.embedding_model.encode([text])
        
        # Aprendizaje vectorial evolutivo
        if self.vector_learner:
            context = {
                "node_type": "memory",
                "tags": node.tags,
                "level": getattr(node, 'level', 0),
                "timestamp": getattr(node, 'timestamp', 0)
            }
            self.vector_learner.observe_experience(text, context)
        
        # Normalizar
        embedding = embedding / np.linalg.norm(embedding, axis=1, keepdims=True)
        
        # Añadir al índice
        new_index = self.index.ntotal
        self.index.add(embedding.astype('float32'))
        
        # Actualizar mapeos
        self.node_id_to_index[node.id] = new_index
        self.index_to_node_id[new_index] = node.id
        
        # Guardar embedding en el nodo
        node.embedding = embedding[0].tolist()
        
        logger.debug(f"Nodo {node.id} añadido al índice vectorial")
    
    def semantic_search(self, query: str, k: int = 5, 
                       min_similarity: float = 0.3) -> List[SearchResult]:
        """
        Realiza búsqueda semántica en la memoria.
        
        Args:
            query: Consulta en lenguaje natural
            k: Número máximo de resultados
            min_similarity: Similitud mínima requerida
            
        Returns:
            Lista de resultados ordenados por similitud
        """
        if self.index.ntotal == 0:
            logger.warning("Índice vectorial vacío")
            return []
        
        # Generar embedding de la consulta
        query_embedding = self.embedding_model.encode([query])
        query_embedding = query_embedding / np.linalg.norm(query_embedding, axis=1, keepdims=True)
        
        # Usar aprendizaje evolutivo para enriquecer búsqueda
        evolutionary_concepts = []
        if self.vector_learner:
            evolutionary_concepts = self.vector_learner.query_semantic_space(query, top_k=3)
        
        # Buscar en FAISS
        k_search = min(k, self.index.ntotal)
        similarities, indices = self.index.search(query_embedding.astype('float32'), k_search)
        
        # Procesar resultados
        results = []
        for i, (similarity, idx) in enumerate(zip(similarities[0], indices[0])):
            if similarity < min_similarity:
                break
            
            node_id = self.index_to_node_id.get(idx)
            if node_id:
                node = self.tree_memory.get_memory(node_id)
                if node:
                    result = SearchResult(
                        node=node,
                        similarity_score=float(similarity),
                        distance=1.0 - float(similarity)
                    )
                    results.append(result)
        
        logger.debug(f"Búsqueda semántica: '{query}' -> {len(results)} resultados")
        return results
    
    def find_similar_memories(self, node_id: str, k: int = 5) -> List[SearchResult]:
        """
        Encuentra memorias similares a un nodo específico.
        
        Args:
            node_id: ID del nodo de referencia
            k: Número de memorias similares a encontrar
            
        Returns:
            Lista de memorias similares
        """
        node = self.tree_memory.get_memory(node_id)
        if not node:
            logger.warning(f"Nodo {node_id} no encontrado")
            return []
        
        # Usar el contenido del nodo como consulta
        query = f"{node.summary} {node.content}"
        results = self.semantic_search(query, k + 1)  # +1 porque incluirá el nodo mismo
        
        # Filtrar el nodo original
        filtered_results = [r for r in results if r.node.id != node_id]
        
        return filtered_results[:k]
    
    def get_contextual_memories(self, query: str, context_tags: List[str] = None,
                               context_level: int = None) -> List[SearchResult]:
        """
        Búsqueda semántica con filtros contextuales.
        
        Args:
            query: Consulta semántica
            context_tags: Tags para filtrar resultados
            context_level: Nivel del árbol para filtrar
            
        Returns:
            Lista de resultados filtrados
        """
        # Búsqueda semántica base
        results = self.semantic_search(query, k=20)  # Buscar más para filtrar
        
        # Aplicar filtros contextuales
        filtered_results = []
        
        for result in results:
            node = result.node
            
            # Filtro por tags
            if context_tags:
                tag_overlap = set(context_tags) & set(node.tags)
                if not tag_overlap:
                    continue
                
                # Bonus por overlap de tags
                tag_bonus = len(tag_overlap) / len(context_tags)
                result.similarity_score += tag_bonus * 0.1
            
            # Filtro por nivel
            if context_level is not None and node.level != context_level:
                continue
            
            filtered_results.append(result)
        
        # Re-ordenar por nueva similitud
        filtered_results.sort(key=lambda x: x.similarity_score, reverse=True)
        
        return filtered_results[:10]
    
    def cluster_memories(self, min_cluster_size: int = 3) -> Dict[str, List[str]]:
        """
        Agrupa memorias similares en clusters.
        
        Args:
            min_cluster_size: Tamaño mínimo de cluster
            
        Returns:
            Diccionario de clusters: {cluster_id: [node_ids]}
        """
        if self.index.ntotal < min_cluster_size:
            logger.warning("Insuficientes memorias para clustering")
            return {}
        
        # Obtener todos los embeddings
        all_embeddings = np.zeros((self.index.ntotal, self.dimension))
        for i in range(self.index.ntotal):
            all_embeddings[i] = self.index.reconstruct(i)
        
        # Clustering simple usando K-means de FAISS
        n_clusters = max(2, self.index.ntotal // min_cluster_size)
        kmeans = faiss.Kmeans(self.dimension, n_clusters, niter=20, verbose=False)
        kmeans.train(all_embeddings.astype('float32'))
        
        # Asignar cada memoria a un cluster
        _, cluster_assignments = kmeans.index.search(all_embeddings.astype('float32'), 1)
        
        # Agrupar por cluster
        clusters = {}
        for idx, cluster_id in enumerate(cluster_assignments.flatten()):
            cluster_key = f"cluster_{cluster_id}"
            if cluster_key not in clusters:
                clusters[cluster_key] = []
            
            node_id = self.index_to_node_id.get(idx)
            if node_id:
                clusters[cluster_key].append(node_id)
        
        # Filtrar clusters pequeños
        valid_clusters = {k: v for k, v in clusters.items() 
                         if len(v) >= min_cluster_size}
        
        logger.info(f"Clustering completado: {len(valid_clusters)} clusters válidos")
        return valid_clusters
    
    def get_memory_insights(self, node_id: str) -> Dict[str, Any]:
        """
        Proporciona insights sobre una memoria específica.
        
        Args:
            node_id: ID del nodo a analizar
            
        Returns:
            Diccionario con insights sobre la memoria
        """
        node = self.tree_memory.get_memory(node_id)
        if not node:
            return {"error": "Nodo no encontrado"}
        
        # Encontrar memorias similares
        similar_memories = self.find_similar_memories(node_id, k=5)
        
        # Analizar tags más relacionados
        related_tags = set()
        for result in similar_memories:
            related_tags.update(result.node.tags)
        related_tags.discard("")
        
        # Calcular posición en el espacio semántico
        if node.embedding:
            embedding_norm = np.linalg.norm(node.embedding)
        else:
            embedding_norm = 0.0
        
        return {
            "node_id": node_id,
            "summary": node.summary,
            "level": node.level,
            "access_count": node.accessed_count,
            "success_score": node.success_score,
            "similar_memories_count": len(similar_memories),
            "most_similar": similar_memories[0].node.summary if similar_memories else None,
            "related_tags": list(related_tags),
            "embedding_magnitude": float(embedding_norm),
            "last_accessed": node.last_accessed.isoformat() if node.last_accessed else None
        }
    
    def rebuild_index(self):
        """
        Reconstruye completamente el índice vectorial.
        Útil después de modificaciones masivas en la memoria.
        """
        logger.info("Reconstruyendo índice vectorial...")
        
        # Limpiar índice actual
        self.index = faiss.IndexFlatIP(self.dimension)
        self.node_id_to_index.clear()
        self.index_to_node_id.clear()
        
        # Reconstruir
        self._build_initial_index()
        
        logger.info(f"Índice reconstruido con {self.index.ntotal} vectores")
    
    def save_index(self, directory: str):
        """
        Guarda el índice vectorial y mapeos a disco.
        
        Args:
            directory: Directorio donde guardar los archivos
        """
        os.makedirs(directory, exist_ok=True)
        
        # Guardar índice FAISS
        index_path = os.path.join(directory, "faiss_index.bin")
        faiss.write_index(self.index, index_path)
        
        # Guardar mapeos
        mappings_path = os.path.join(directory, "mappings.pkl")
        mappings = {
            "node_id_to_index": self.node_id_to_index,
            "index_to_node_id": self.index_to_node_id,
            "model_name": self.model_name,
            "dimension": self.dimension
        }
        
        with open(mappings_path, 'wb') as f:
            pickle.dump(mappings, f)
        
        logger.info(f"Índice vectorial guardado en {directory}")
    
    def load_index(self, directory: str):
        """
        Carga el índice vectorial desde disco.
        
        Args:
            directory: Directorio desde donde cargar
        """
        index_path = os.path.join(directory, "faiss_index.bin")
        mappings_path = os.path.join(directory, "mappings.pkl")
        
        if not os.path.exists(index_path) or not os.path.exists(mappings_path):
            logger.warning(f"Archivos de índice no encontrados en {directory}")
            return False
        
        try:
            # Cargar índice FAISS
            self.index = faiss.read_index(index_path)
            
            # Cargar mapeos
            with open(mappings_path, 'rb') as f:
                mappings = pickle.load(f)
            
            self.node_id_to_index = mappings["node_id_to_index"]
            self.index_to_node_id = mappings["index_to_node_id"]
            
            # Verificar compatibilidad
            if (mappings["model_name"] != self.model_name or 
                mappings["dimension"] != self.dimension):
                logger.warning("Incompatibilidad en modelo o dimensión, reconstruyendo...")
                self.rebuild_index()
                return True
            
            logger.info(f"Índice vectorial cargado desde {directory}")
            return True
            
        except Exception as e:
            logger.error(f"Error cargando índice: {e}")
            return False
    
    def get_stats(self) -> Dict[str, Any]:
        """
        Obtiene estadísticas del sistema vectorial.
        
        Returns:
            Diccionario con estadísticas
        """
        return {
            "total_vectors": self.index.ntotal,
            "dimension": self.dimension,
            "model_name": self.model_name,
            "index_type": type(self.index).__name__,
            "memory_usage_mb": self.index.ntotal * self.dimension * 4 / (1024 * 1024),  # float32
            "nodes_with_embeddings": len([n for n in self.tree_memory.nodes.values() 
                                         if n.embedding is not None])
        }
    
    def advance_learning_cycle(self, new_cycle: int):
        """
        Avanza el ciclo de aprendizaje evolutivo.
        
        Args:
            new_cycle: Número del nuevo ciclo
        """
        if self.vector_learner:
            self.vector_learner.advance_cycle(new_cycle)
            logger.debug(f"Ciclo de aprendizaje evolutivo avanzado a: {new_cycle}")
    
    def get_evolutionary_learning_stats(self) -> Dict[str, Any]:
        """
        Obtiene estadísticas del aprendizaje evolutivo.
        
        Returns:
            Diccionario con estadísticas de aprendizaje
        """
        if not self.vector_learner:
            return {"evolutionary_learning": False}
        
        return {
            "evolutionary_learning": True,
            **self.vector_learner.get_learning_summary()
        }
    
    def query_learned_concepts(self, query: str, top_k: int = 5) -> List[Tuple[str, float]]:
        """
        Consulta conceptos aprendidos evolutivamente.
        
        Args:
            query: Consulta semántica
            top_k: Número de conceptos a devolver
            
        Returns:
            Lista de (concept_id, score) de conceptos relevantes
        """
        if not self.vector_learner:
            return []
        
        return self.vector_learner.query_semantic_space(query, top_k)


if __name__ == "__main__":
    # Demo del sistema de memoria vectorial
    logging.basicConfig(level=logging.INFO)
    
    # Crear memoria jerárquica
    from tree_memory import TreeMemory
    tree_memory = TreeMemory()
    
    # Añadir algunas memorias de ejemplo
    memories = [
        ("Error de archivo no encontrado", 
         "El sistema falló al intentar leer un archivo que no existía en el directorio especificado",
         ["error", "archivo", "filesystem"]),
        ("Búsqueda vectorial exitosa", 
         "La implementación de búsqueda semántica con FAISS funcionó perfectamente para encontrar memorias relacionadas",
         ["éxito", "vectores", "búsqueda", "faiss"]),
        ("Optimización de memoria", 
         "Consolidar nodos poco accedidos liberó espacio y mejoró el rendimiento del sistema",
         ["optimización", "memoria", "rendimiento"]),
        ("Integración con LangChain", 
         "El tutor LangChain proporcionó orientación valiosa para resolver problemas complejos",
         ["langchain", "tutor", "integración"])
    ]
    
    for summary, content, tags in memories:
        tree_memory.create_memory(summary, content, tags)
    
    # Crear sistema vectorial
    print("=== Inicializando Sistema de Memoria Vectorial ===")
    vector_memory = VectorMemory(tree_memory)
    
    # Búsqueda semántica
    print("\n=== Búsqueda Semántica ===")
    query = "problemas con archivos"
    results = vector_memory.semantic_search(query, k=3)
    
    print(f"Consulta: '{query}'")
    for i, result in enumerate(results, 1):
        print(f"{i}. {result.node.summary} (similitud: {result.similarity_score:.3f})")
    
    # Memorias similares
    if results:
        print("\n=== Memorias Similares ===")
        similar = vector_memory.find_similar_memories(results[0].node.id, k=2)
        for i, result in enumerate(similar, 1):
            print(f"{i}. {result.node.summary} (similitud: {result.similarity_score:.3f})")
    
    # Insights
    if results:
        print("\n=== Insights de Memoria ===")
        insights = vector_memory.get_memory_insights(results[0].node.id)
        for key, value in insights.items():
            print(f"{key}: {value}")
    
    # Estadísticas
    print("\n=== Estadísticas ===")
    stats = vector_memory.get_stats()
    for key, value in stats.items():
        print(f"{key}: {value}")
    
    print("\n✅ Demo completada")