#!/usr/bin/env python3
"""
Prueba del QwenModelManager singleton
Para verificar que no hay cargas múltiples
"""

import sys
import os
import threading
import time
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from core.memory.qwen_model_manager import get_qwen_manager
from core.memory.embedding_learner import EmbeddingLearner

# Configurar logging
import logging
logging.basicConfig(level=logging.INFO)

def test_singleton_behavior():
    print("🧪 Probando comportamiento singleton del QwenModelManager")
    
    # Test 1: Múltiples instancias del manager
    print("\n=== Test 1: Múltiples instancias del manager ===")
    manager1 = get_qwen_manager()
    manager2 = get_qwen_manager()
    manager3 = get_qwen_manager()
    
    print(f"Manager 1 ID: {id(manager1)}")
    print(f"Manager 2 ID: {id(manager2)}")
    print(f"Manager 3 ID: {id(manager3)}")
    
    if id(manager1) == id(manager2) == id(manager3):
        print("✅ Singleton funciona: todas las instancias son la misma")
    else:
        print("❌ Singleton falla: instancias diferentes")
    
    # Test 2: Carga del modelo
    print("\n=== Test 2: Carga del modelo ===")
    model_path = "/home/oriaj/Prog/Python/evolutio/ml-models/Qwen3-Embedding-8B-Q6_K.gguf"
    
    success = manager1.load_model(model_path)
    if success:
        print("✅ Modelo cargado exitosamente")
        print(f"📊 Info del modelo: {manager1.get_model_info()}")
    else:
        print("❌ Error cargando modelo")
        return
    
    # Test 3: Múltiples EmbeddingLearners usando el mismo modelo
    print("\n=== Test 3: Múltiples EmbeddingLearners ===")
    
    learner1 = EmbeddingLearner("test_1", model_path)
    learner2 = EmbeddingLearner("test_2", model_path)
    learner3 = EmbeddingLearner("test_3", model_path)
    
    print(f"Learner 1 modelo cargado: {learner1.qwen_engine.is_loaded}")
    print(f"Learner 2 modelo cargado: {learner2.qwen_engine.is_loaded}")
    print(f"Learner 3 modelo cargado: {learner3.qwen_engine.is_loaded}")
    
    # Test 4: Generación concurrente de embeddings
    print("\n=== Test 4: Generación concurrente de embeddings ===")
    
    texts = [
        "Este es el primer texto de prueba",
        "Segundo texto para embedding",
        "Tercera cadena de caracteres",
    ]
    
    results = []
    def generate_embedding(learner, text, index):
        embedding = learner.qwen_engine.get_embedding(text)
        if embedding is not None:
            results.append((index, len(embedding), embedding[:3]))  # Solo primeros 3 valores
            print(f"🔢 Learner {index}: embedding generado, dim={len(embedding)}")
        else:
            results.append((index, None, None))
            print(f"❌ Learner {index}: falló generación")
    
    # Ejecutar en paralelo
    threads = []
    for i, (learner, text) in enumerate(zip([learner1, learner2, learner3], texts)):
        thread = threading.Thread(target=generate_embedding, args=(learner, text, i+1))
        threads.append(thread)
        thread.start()
    
    # Esperar a que terminen
    for thread in threads:
        thread.join()
    
    print(f"\n📊 Resultados de generación concurrente:")
    for index, dim, preview in results:
        if dim:
            print(f"  Learner {index}: dim={dim}, preview={preview}")
        else:
            print(f"  Learner {index}: FALLÓ")
    
    # Test 5: Verificar que es el mismo modelo
    print("\n=== Test 5: Verificación de instancia única ===")
    manager_info = manager1.get_model_info()
    print(f"📊 Manager final: {manager_info}")

def test_threading_safety():
    print("\n🔒 Probando thread safety")
    
    model_path = "/home/oriaj/Prog/Python/evolutio/ml-models/Qwen3-Embedding-8B-Q6_K.gguf"
    
    def worker(worker_id):
        manager = get_qwen_manager()
        success = manager.load_model(model_path)
        embedding = manager.get_embedding(f"Worker {worker_id} text")
        print(f"🔧 Worker {worker_id}: carga={success}, embedding={'✅' if embedding is not None else '❌'}")
    
    # Crear 5 workers concurrentes
    threads = []
    for i in range(5):
        thread = threading.Thread(target=worker, args=(i+1,))
        threads.append(thread)
        thread.start()
    
    for thread in threads:
        thread.join()

if __name__ == "__main__":
    test_singleton_behavior()
    test_threading_safety()
    print("\n🎯 Prueba singleton completa")