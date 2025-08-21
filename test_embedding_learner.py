#!/usr/bin/env python3
"""
Prueba específica del EmbeddingLearner con modelo Qwen
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from core.memory.embedding_learner import EmbeddingLearner

# Configurar logging
import logging
logging.basicConfig(level=logging.INFO)

def test_embedding_learner():
    print("🧪 Probando EmbeddingLearner con Qwen3-Embedding")
    
    # Crear learner
    learner = EmbeddingLearner(
        evolutio_id="test_baby",
        qwen_model_path="/home/oriaj/Prog/Python/evolutio/ml-models/Qwen3-Embedding-8B-Q6_K.gguf"
    )
    
    print(f"✅ EmbeddingLearner creado")
    print(f"📊 Estado inicial: {learner.get_learning_summary()}")
    
    # Test 1: Observar experiencias
    print("\n=== Test 1: Observando experiencias ===")
    
    experiences = [
        ("El agente completó una tarea exitosamente", {"result": "success", "type": "task"}),
        ("Se encontró un error en el sistema", {"result": "error", "type": "system"}),
        ("El usuario dio feedback positivo", {"result": "positive", "type": "feedback"}),
        ("Se optimizó el rendimiento del código", {"result": "optimization", "type": "performance"}),
        ("Detectado problema de memoria", {"result": "error", "type": "memory"}),
    ]
    
    concept_ids = []
    for i, (text, context) in enumerate(experiences):
        print(f"🔍 Experiencia {i+1}: '{text[:30]}...'")
        
        concept_id = learner.observe_experience(text, context)
        if concept_id:
            concept_ids.append(concept_id)
            print(f"  ✅ Concepto creado/reforzado: {concept_id}")
        else:
            print(f"  ❌ No se pudo procesar")
    
    print(f"\n📊 Conceptos creados: {len(concept_ids)}")
    
    # Test 2: Consultar espacio semántico
    print("\n=== Test 2: Consultas semánticas ===")
    
    queries = [
        "problema con errores",
        "tarea completada exitosamente", 
        "optimización y rendimiento",
        "feedback del usuario"
    ]
    
    for query in queries:
        print(f"🔍 Consulta: '{query}'")
        results = learner.query_semantic_space(query, top_k=3)
        for concept_id, score in results:
            if concept_id in learner.concepts:
                concept = learner.concepts[concept_id]
                print(f"  📍 {concept_id}: {score:.3f} - '{concept.name[:40]}...'")
    
    # Test 3: Estado final
    print("\n=== Test 3: Estado final ===")
    summary = learner.get_learning_summary()
    for key, value in summary.items():
        print(f"📊 {key}: {value}")
    
    # Test 4: Evolución de conceptos
    print("\n=== Test 4: Evolución de conceptos ===")
    learner.evolve_concepts()
    
    final_summary = learner.get_learning_summary()
    print(f"📊 Conceptos después de evolución: {final_summary['total_concepts']}")

if __name__ == "__main__":
    test_embedding_learner()
    print("\n🎯 Prueba completa")