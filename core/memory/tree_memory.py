"""
Sistema de Memoria Jerárquica de Evolutio
Implementa el árbol semántico con K=4 hijos, D=4 niveles de profundidad.
"""
from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass, field
from datetime import datetime
import json
import uuid
import logging

logger = logging.getLogger(__name__)


@dataclass
class MemoryNode:
    """
    Nodo individual del árbol de memoria jerárquica.
    Representa una experiencia, conocimiento o evento aprendido.
    """
    summary: str
    tags: List[str]
    id: str = ""
    parent_id: Optional[str] = None
    children_ids: List[str] = field(default_factory=list)
    level: int = 0
    content: str = ""
    metadata: Dict[str, Any] = field(default_factory=dict)
    embedding: Optional[List[float]] = None
    created_at: datetime = field(default_factory=datetime.now)
    accessed_count: int = 0
    last_accessed: Optional[datetime] = None
    success_score: float = 0.0  # Qué tan exitosa fue esta experiencia
    
    def __post_init__(self):
        if not self.id:
            self.id = str(uuid.uuid4())[:8]
    
    def access(self):
        """Registra acceso al nodo para estadísticas"""
        self.accessed_count += 1
        self.last_accessed = datetime.now()
    
    def add_child(self, child_id: str) -> bool:
        """
        Añade un hijo si no excede el límite K=4.
        
        Returns:
            True si se añadió exitosamente, False si ya tiene 4 hijos
        """
        if len(self.children_ids) >= 4:
            logger.warning(f"Nodo {self.id} ya tiene 4 hijos máximos")
            return False
        
        if child_id not in self.children_ids:
            self.children_ids.append(child_id)
            return True
        return False
    
    def to_dict(self) -> Dict:
        """Convierte el nodo a diccionario para serialización"""
        return {
            "id": self.id,
            "summary": self.summary,
            "tags": self.tags,
            "parent_id": self.parent_id,
            "children_ids": self.children_ids,
            "level": self.level,
            "content": self.content,
            "metadata": self.metadata,
            "embedding": self.embedding,
            "created_at": self.created_at.isoformat(),
            "accessed_count": self.accessed_count,
            "last_accessed": self.last_accessed.isoformat() if self.last_accessed else None,
            "success_score": self.success_score
        }
    
    @classmethod
    def from_dict(cls, data: Dict) -> "MemoryNode":
        """Crea un nodo desde diccionario"""
        node = cls(
            summary=data["summary"],
            tags=data["tags"],
            id=data["id"],
            parent_id=data.get("parent_id"),
            children_ids=data.get("children_ids", []),
            level=data.get("level", 0),
            content=data.get("content", ""),
            metadata=data.get("metadata", {}),
            embedding=data.get("embedding"),
            created_at=datetime.fromisoformat(data["created_at"]),
            accessed_count=data.get("accessed_count", 0),
            success_score=data.get("success_score", 0.0)
        )
        
        if data.get("last_accessed"):
            node.last_accessed = datetime.fromisoformat(data["last_accessed"])
        
        return node


class TreeMemory:
    """
    Sistema de memoria jerárquica con estructura de árbol K=4, D=4.
    
    Estructura:
    - Nivel 0: Raíz (conceptos fundamentales)
    - Nivel 1: Categorías principales  
    - Nivel 2: Subcategorías específicas
    - Nivel 3: Experiencias concretas
    """
    
    MAX_CHILDREN = 4
    MAX_DEPTH = 4
    
    def __init__(self):
        """Inicializa el sistema de memoria jerárquica"""
        self.nodes: Dict[str, MemoryNode] = {}
        self.root_nodes: List[str] = []  # Nodos raíz (nivel 0)
        self._create_initial_structure()
        
        logger.info("TreeMemory inicializada con estructura base")
    
    def _create_initial_structure(self):
        """Crea la estructura inicial del árbol de memoria"""
        # Nodos raíz fundamentales
        root_categories = [
            ("errors", "Errores y fallos encontrados", ["error", "fallo", "debug"]),
            ("successes", "Éxitos y logros", ["éxito", "logro", "funcionó"]),
            ("knowledge", "Conocimiento adquirido", ["aprendizaje", "concepto", "regla"]),
            ("strategies", "Estrategias y planes", ["estrategia", "plan", "método"])
        ]
        
        for category_id, summary, tags in root_categories:
            root_node = MemoryNode(
                summary=summary,
                tags=tags,
                id=category_id,
                level=0,
                content=f"Categoría raíz para organizar: {summary.lower()}"
            )
            self.nodes[root_node.id] = root_node
            self.root_nodes.append(root_node.id)
    
    def create_memory(self, summary: str, content: str, tags: List[str], 
                     parent_id: Optional[str] = None, 
                     success_score: float = 0.0,
                     metadata: Dict[str, Any] = None) -> Optional[MemoryNode]:
        """
        Crea un nuevo nodo de memoria.
        
        Args:
            summary: Resumen corto de la experiencia
            content: Contenido detallado
            tags: Etiquetas para categorización
            parent_id: ID del nodo padre (opcional)
            success_score: Puntuación de éxito (0.0 a 1.0)
            metadata: Metadatos adicionales
            
        Returns:
            El nodo creado o None si no se pudo crear
        """
        if not summary or not content:
            logger.warning("No se puede crear memoria sin summary o content")
            return None
        
        # Determinar nivel y padre
        level = 0
        if parent_id:
            parent = self.nodes.get(parent_id)
            if not parent:
                logger.warning(f"Padre {parent_id} no encontrado")
                return None
            
            if parent.level >= self.MAX_DEPTH - 1:
                logger.warning(f"No se puede crear hijo de nodo en nivel máximo {parent.level}")
                return None
            
            if len(parent.children_ids) >= self.MAX_CHILDREN:
                logger.warning(f"Padre {parent_id} ya tiene {self.MAX_CHILDREN} hijos")
                return None
            
            level = parent.level + 1
        
        # Crear nuevo nodo
        new_node = MemoryNode(
            summary=summary,
            content=content,
            tags=tags or [],
            parent_id=parent_id,
            level=level,
            success_score=success_score,
            metadata=metadata or {}
        )
        
        # Registrar en el árbol
        self.nodes[new_node.id] = new_node
        
        # Vincular con padre
        if parent_id:
            parent = self.nodes[parent_id]
            parent.add_child(new_node.id)
        else:
            # Es un nodo raíz nuevo
            self.root_nodes.append(new_node.id)
        
        logger.info(f"Memoria creada: {new_node.id} en nivel {level}")
        return new_node
    
    def get_memory(self, node_id: str) -> Optional[MemoryNode]:
        """
        Obtiene un nodo de memoria y registra el acceso.
        
        Args:
            node_id: ID del nodo a obtener
            
        Returns:
            El nodo encontrado o None
        """
        node = self.nodes.get(node_id)
        if node:
            node.access()
        return node
    
    def search_by_tags(self, tags: List[str], max_results: int = 10) -> List[MemoryNode]:
        """
        Busca nodos por etiquetas.
        
        Args:
            tags: Lista de etiquetas a buscar
            max_results: Máximo número de resultados
            
        Returns:
            Lista de nodos encontrados ordenados por relevancia
        """
        if not tags:
            return []
        
        matching_nodes = []
        tags_lower = [tag.lower() for tag in tags]
        
        for node in self.nodes.values():
            node_tags_lower = [tag.lower() for tag in node.tags]
            
            # Calcular coincidencias
            matches = len(set(tags_lower) & set(node_tags_lower))
            if matches > 0:
                # Puntuación: coincidencias + frecuencia de acceso + éxito
                score = matches + (node.accessed_count * 0.1) + (node.success_score * 0.5)
                matching_nodes.append((score, node))
        
        # Ordenar por puntuación descendente
        matching_nodes.sort(key=lambda x: x[0], reverse=True)
        
        return [node for _, node in matching_nodes[:max_results]]
    
    def get_children(self, node_id: str) -> List[MemoryNode]:
        """Obtiene todos los hijos directos de un nodo"""
        node = self.nodes.get(node_id)
        if not node:
            return []
        
        children = []
        for child_id in node.children_ids:
            child = self.nodes.get(child_id)
            if child:
                children.append(child)
        
        return children
    
    def get_siblings(self, node_id: str) -> List[MemoryNode]:
        """Obtiene todos los hermanos de un nodo"""
        node = self.nodes.get(node_id)
        if not node or not node.parent_id:
            return []
        
        parent = self.nodes.get(node.parent_id)
        if not parent:
            return []
        
        siblings = []
        for sibling_id in parent.children_ids:
            if sibling_id != node_id:
                sibling = self.nodes.get(sibling_id)
                if sibling:
                    siblings.append(sibling)
        
        return siblings
    
    def get_path_to_root(self, node_id: str) -> List[MemoryNode]:
        """Obtiene el camino desde un nodo hasta la raíz"""
        path = []
        current_id = node_id
        
        while current_id:
            node = self.nodes.get(current_id)
            if not node:
                break
            
            path.append(node)
            current_id = node.parent_id
            
            # Evitar ciclos infinitos
            if len(path) > self.MAX_DEPTH + 1:
                logger.warning("Posible ciclo detectado en get_path_to_root")
                break
        
        return path
    
    def consolidate_branch(self, root_id: str) -> Dict[str, Any]:
        """
        Consolida una rama del árbol, resumiendo información redundante.
        
        Args:
            root_id: ID del nodo raíz de la rama a consolidar
            
        Returns:
            Diccionario con estadísticas de la consolidación
        """
        root = self.nodes.get(root_id)
        if not root:
            return {"error": "Nodo raíz no encontrado"}
        
        # Recopilar estadísticas de la rama
        branch_nodes = self._get_subtree(root_id)
        total_nodes = len(branch_nodes)
        
        # Identificar nodos con bajo acceso y poca importancia
        candidates_for_removal = []
        for node in branch_nodes:
            if (node.accessed_count == 0 and 
                node.success_score < 0.3 and 
                len(node.children_ids) == 0 and
                node.id != root_id):  # No eliminar la raíz
                candidates_for_removal.append(node.id)
        
        # Remover nodos candidatos
        removed_count = 0
        for node_id in candidates_for_removal:
            if self._remove_node(node_id):
                removed_count += 1
        
        # Consolidar tags duplicados en la rama
        remaining_nodes = self._get_subtree(root_id)
        self._consolidate_tags(remaining_nodes)
        
        logger.info(f"Consolidación completada: {removed_count}/{total_nodes} nodos removidos")
        
        return {
            "nodes_before": total_nodes,
            "nodes_removed": removed_count,
            "nodes_after": len(remaining_nodes),
            "branch_root": root_id,
            "efficiency_gain": removed_count / total_nodes if total_nodes > 0 else 0
        }
    
    def _get_subtree(self, root_id: str) -> List[MemoryNode]:
        """Obtiene todos los nodos de un subárbol"""
        nodes = []
        to_visit = [root_id]
        visited = set()
        
        while to_visit:
            current_id = to_visit.pop(0)
            if current_id in visited:
                continue
            
            visited.add(current_id)
            node = self.nodes.get(current_id)
            
            if node:
                nodes.append(node)
                to_visit.extend(node.children_ids)
        
        return nodes
    
    def _remove_node(self, node_id: str) -> bool:
        """Remueve un nodo del árbol"""
        node = self.nodes.get(node_id)
        if not node:
            return False
        
        # Remover del padre
        if node.parent_id:
            parent = self.nodes.get(node.parent_id)
            if parent and node_id in parent.children_ids:
                parent.children_ids.remove(node_id)
        else:
            # Es nodo raíz
            if node_id in self.root_nodes:
                self.root_nodes.remove(node_id)
        
        # Reasignar hijos al padre (o convertir en raíces)
        for child_id in node.children_ids:
            child = self.nodes.get(child_id)
            if child:
                if node.parent_id:
                    # Reasignar al abuelo
                    child.parent_id = node.parent_id
                    parent = self.nodes.get(node.parent_id)
                    if parent:
                        parent.add_child(child_id)
                else:
                    # Convertir en raíz
                    child.parent_id = None
                    child.level = 0
                    self.root_nodes.append(child_id)
        
        # Remover del diccionario
        del self.nodes[node_id]
        return True
    
    def _consolidate_tags(self, nodes: List[MemoryNode]):
        """Consolida tags similares en un conjunto de nodos"""
        # Recopilar todos los tags
        all_tags = []
        for node in nodes:
            all_tags.extend(node.tags)
        
        # Encontrar tags similares (simple: mismas 3 primeras letras)
        tag_groups = {}
        for tag in set(all_tags):
            key = tag[:3].lower()
            if key not in tag_groups:
                tag_groups[key] = []
            tag_groups[key].append(tag)
        
        # Crear mapeo de consolidación
        tag_mapping = {}
        for group in tag_groups.values():
            if len(group) > 1:
                # Usar el tag más común como representante
                representative = max(group, key=lambda t: all_tags.count(t))
                for tag in group:
                    tag_mapping[tag] = representative
        
        # Aplicar consolidación
        for node in nodes:
            new_tags = []
            for tag in node.tags:
                consolidated_tag = tag_mapping.get(tag, tag)
                if consolidated_tag not in new_tags:
                    new_tags.append(consolidated_tag)
            node.tags = new_tags
    
    def get_memory_stats(self) -> Dict[str, Any]:
        """Obtiene estadísticas del sistema de memoria"""
        total_nodes = len(self.nodes)
        
        # Estadísticas por nivel
        level_counts = {}
        access_counts = []
        success_scores = []
        
        for node in self.nodes.values():
            level = node.level
            level_counts[level] = level_counts.get(level, 0) + 1
            access_counts.append(node.accessed_count)
            success_scores.append(node.success_score)
        
        avg_access = sum(access_counts) / len(access_counts) if access_counts else 0
        avg_success = sum(success_scores) / len(success_scores) if success_scores else 0
        
        return {
            "total_nodes": total_nodes,
            "root_nodes": len(self.root_nodes),
            "levels_distribution": level_counts,
            "average_access_count": avg_access,
            "average_success_score": avg_success,
            "max_depth_used": max(level_counts.keys()) if level_counts else 0,
            "most_accessed_node": max(self.nodes.values(), 
                                    key=lambda n: n.accessed_count).id if self.nodes else None
        }
    
    def save_to_file(self, filepath: str):
        """Guarda el árbol de memoria a archivo JSON"""
        data = {
            "nodes": {node_id: node.to_dict() for node_id, node in self.nodes.items()},
            "root_nodes": self.root_nodes,
            "created_at": datetime.now().isoformat()
        }
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        
        logger.info(f"Memoria guardada en {filepath}")
    
    def load_from_file(self, filepath: str):
        """Carga el árbol de memoria desde archivo JSON"""
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            # Cargar nodos
            self.nodes = {}
            for node_id, node_data in data["nodes"].items():
                self.nodes[node_id] = MemoryNode.from_dict(node_data)
            
            self.root_nodes = data["root_nodes"]
            
            logger.info(f"Memoria cargada desde {filepath}: {len(self.nodes)} nodos")
            
        except Exception as e:
            logger.error(f"Error cargando memoria desde {filepath}: {e}")


if __name__ == "__main__":
    # Demo del sistema de memoria jerárquica
    logging.basicConfig(level=logging.INFO)
    
    memory = TreeMemory()
    
    print("=== Demo del Sistema de Memoria Jerárquica ===")
    
    # Crear algunas memorias de ejemplo
    error_memory = memory.create_memory(
        summary="Error al verificar archivo antes de mover",
        content="Descubrí que debo verificar la existencia del archivo antes de intentar moverlo",
        tags=["error", "fs", "verificación"],
        parent_id="errors",
        success_score=0.8
    )
    
    success_memory = memory.create_memory(
        summary="Estrategia exitosa de búsqueda vectorial",
        content="Usar embeddings con similitud coseno fue muy efectivo para encontrar memorias relacionadas",
        tags=["éxito", "vectores", "búsqueda"],
        parent_id="successes",
        success_score=0.9
    )
    
    # Crear submemoria
    specific_error = memory.create_memory(
        summary="FileNotFoundError en move_file()",
        content="El error específico ocurrió al intentar mover 'temp.txt' sin verificar existencia",
        tags=["FileNotFoundError", "move_file", "temp.txt"],
        parent_id=error_memory.id,
        success_score=0.3
    )
    
    print(f"\n=== Memorias Creadas ===")
    print(f"Total de nodos: {len(memory.nodes)}")
    
    # Buscar por tags
    print(f"\n=== Búsqueda por tags ['error'] ===")
    error_results = memory.search_by_tags(["error"])
    for node in error_results:
        print(f"- {node.summary} (score: {node.success_score})")
    
    # Estadísticas
    print(f"\n=== Estadísticas ===")
    stats = memory.get_memory_stats()
    for key, value in stats.items():
        print(f"{key}: {value}")
    
    # Guardar a archivo
    memory.save_to_file("memory/test_tree_memory.json")
    print(f"\n✅ Memoria guardada en memory/test_tree_memory.json")