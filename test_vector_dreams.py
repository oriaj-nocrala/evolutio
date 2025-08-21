#!/usr/bin/env python3
"""
Prueba del nuevo sistema de sueños vectoriales
Los bebés Evolutio sueñan en vectores 😴🧠
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from core.memory.dream_llm_guide import VectorDreamGuide, create_vector_dream_guide
from core.memory.tree_memory import MemoryNode

# Configurar logging
import logging
logging.basicConfig(level=logging.INFO)

def test_vector_dreams():
    print("🧪 Probando sistema de sueños vectoriales")
    print("Los bebés Evolutio sueñan en vectores, no en palabras 😴")
    
    # Crear guía de sueños vectoriales
    guide = create_vector_dream_guide()
    
    # Verificar que Qwen esté cargado
    stats = guide.get_dream_stats()
    print(f"📊 Estado Qwen: {stats['qwen_model_loaded']}")
    
    if not stats['qwen_model_loaded']:
        print("❌ Modelo Qwen no disponible, no se pueden generar sueños vectoriales")
        return
    
    # Crear memorias de prueba
    test_memories = [
        MemoryNode(
            summary="El agente resolvió un problema complejo exitosamente",
            content="Experiencia de resolución exitosa de problema complejo usando estrategias creativas",
            tags=["éxito", "problema", "solución"],
            id="mem_1",
            parent_id=None,
            level=0,
            success_score=0.9
        ),
        MemoryNode(
            summary="Se detectó un patrón de optimización en el código", 
            content="Identificación de patrones repetitivos que pueden optimizarse para mejor rendimiento",
            tags=["optimización", "patrón", "código"],
            id="mem_2",
            parent_id=None,
            level=0,
            success_score=0.7
        ),
        MemoryNode(
            summary="Conexión inesperada entre memoria y aprendizaje",
            content="Descubrimiento de relaciones semánticas profundas entre sistemas de memoria y aprendizaje",
            tags=["conexión", "memoria", "aprendizaje"],
            id="mem_3",
            parent_id=None,
            level=0,
            success_score=0.8
        )
    ]
    
    print(f"\n📝 Memorias de prueba creadas: {len(test_memories)}")
    
    # Probar diferentes tipos de sueños vectoriales
    dream_types = ["insight", "strategy", "connection", "innovation"]
    
    for dream_type in dream_types:
        print(f"\n🔮 Generando sueño vectorial tipo: {dream_type}")
        
        vector_dream = guide.generate_vector_dream(
            test_memories, 
            dream_type, 
            emotional_intensity=0.6
        )
        
        if vector_dream:
            print(f"✅ Sueño vectorial {dream_type} generado:")
            print(f"   🧠 Dimensión del vector: {len(vector_dream.dream_vector)}")
            print(f"   📊 Coherencia: {vector_dream.coherence_score:.3f}")
            print(f"   🌟 Intensidad: {vector_dream.intensity:.3f}")
            print(f"   ⚙️ Método: {vector_dream.generation_method}")
            print(f"   🔗 Conceptos fuente: {vector_dream.source_concepts}")
            
            # Interpretar el sueño
            interpretations = guide.interpret_dream_vector(vector_dream, top_k=2)
            print(f"   🔍 Interpretaciones:")
            for concept, similarity in interpretations:
                print(f"     - {concept}: {similarity:.3f}")
            
            # Convertir a semilla textual para planner
            text_seed = guide.dream_to_text_seed(vector_dream)
            print(f"   📝 Semilla textual: {text_seed}")
            
            # Test compatibilidad con API anterior
            old_api_result = guide.generate_dream(test_memories, dream_type, "inspirador")
            print(f"   🔄 API compatible: {old_api_result}")
            
        else:
            print(f"❌ No se pudo generar sueño vectorial {dream_type}")
    
    # Estadísticas finales
    final_stats = guide.get_dream_stats()
    print(f"\n📊 Estadísticas finales del VectorDreamGuide:")
    for key, value in final_stats.items():
        print(f"   {key}: {value}")

if __name__ == "__main__":
    test_vector_dreams()
    print("\n🎯 Prueba de sueños vectoriales completa")
    print("Los bebés Evolutio ahora sueñan en vectores, no en palabras 😴🧠💫")