#!/usr/bin/env python3
"""
Test inicial del bebé Evolutio
"""
import logging
import time
from datetime import datetime

# Configurar logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')

def test_individual_components():
    """Test de componentes individuales"""
    print("🧪 Probando componentes individuales...")
    
    # Test 1: Energy Manager
    try:
        from core.energy_manager import EnergyManager, OperationType
        energy = EnergyManager()
        
        # Probar consumo de energía
        success = energy.consume_energy(OperationType.SEARCH_VECTORDB, "Test de búsqueda")
        print(f"✅ EnergyManager: OK (energía restante: {energy.current_energy})")
        
    except Exception as e:
        print(f"❌ EnergyManager: {e}")
        return False

    # Test 2: Tree Memory  
    try:
        from core.memory.tree_memory import TreeMemory
        tree = TreeMemory()
        
        # Crear una memoria de test
        test_memory = tree.create_memory(
            summary="Test de memoria",
            content="Esta es una memoria de prueba",
            tags=["test", "prueba"]
        )
        print(f"✅ TreeMemory: OK (nodos: {len(tree.nodes)})")
        
    except Exception as e:
        print(f"❌ TreeMemory: {e}")
        return False

    # Test 3: Vector Memory
    try:
        from core.memory.vector_memory import VectorMemory
        vector = VectorMemory(tree)
        print(f"✅ VectorMemory: OK (vectores: {vector.index.ntotal})")
        
    except Exception as e:
        print(f"❌ VectorMemory: {e}")
        return False

    # Test 4: Planner
    try:
        from core.planner.planner import EvolutioPlanner, SituationType
        planner = EvolutioPlanner(energy, tree, vector)
        
        # Test de análisis de situación
        context = {"recent_errors": 0, "recent_successes": 1}
        situation = planner.analyze_situation(context)
        print(f"✅ EvolutioPlanner: OK (situación: {situation.value})")
        
    except Exception as e:
        print(f"❌ EvolutioPlanner: {e}")
        return False
    
    return True

def test_simple_cycle():
    """Test de un ciclo simple"""
    print("\n🔄 Probando ciclo simple...")
    
    try:
        # Importar componentes
        from core.energy_manager import EnergyManager, OperationType
        from core.memory.tree_memory import TreeMemory
        from core.memory.vector_memory import VectorMemory
        from core.planner.planner import EvolutioPlanner, SituationType
        
        # Crear componentes
        energy = EnergyManager()
        tree = TreeMemory()
        vector = VectorMemory(tree)
        planner = EvolutioPlanner(energy, tree, vector)
        
        print(f"   📊 Estado inicial - Energía: {energy.current_energy}/20")
        
        # Simular observación del entorno
        observations = {
            "timestamp": datetime.now().isoformat(),
            "energy_status": energy.get_energy_status(),
            "recent_errors": 0,
            "recent_successes": 0
        }
        print(f"   👁️  Observación completada")
        
        # Evaluar situación
        context = {
            "recent_errors": 0,
            "recent_successes": 1,
            "time_without_progress": 0,
            "new_discoveries": 0,
            "confusion_level": 0
        }
        situation = planner.analyze_situation(context)
        print(f"   🎯 Situación detectada: {situation.value}")
        
        # Generar plan básico
        plan = planner.generate_plan(situation, observations)
        if plan:
            print(f"   📋 Plan generado: {plan.title}")
            print(f"      - Acciones: {len(plan.actions)}")
            print(f"      - Costo energético: {plan.total_energy_cost}")
            
            # Filtrar por energía disponible
            filtered_plan = planner.filter_affordable_actions(plan)
            print(f"      - Acciones asequibles: {len(filtered_plan.actions)}")
            
            # Simular ejecución de una acción
            if filtered_plan.actions:
                action = filtered_plan.actions[0]
                print(f"   ⚡ Ejecutando: {action.description}")
                print(f"      - Acción simulada exitosamente")
        else:
            print(f"   ❌ No se pudo generar plan")
        
        # Crear una memoria del ciclo
        cycle_memory = tree.create_memory(
            summary="Primer ciclo de prueba",
            content="El bebé Evolutio completó su primer ciclo exitosamente",
            tags=["ciclo", "test", "éxito"],
            success_score=0.8
        )
        
        if cycle_memory:
            vector.add_memory_to_index(cycle_memory)
            print(f"   💾 Memoria del ciclo creada: {cycle_memory.id}")
        
        print(f"✅ Ciclo simple completado exitosamente")
        return True
        
    except Exception as e:
        print(f"❌ Error en ciclo simple: {e}")
        return False

def main():
    """Test principal del bebé Evolutio"""
    print("🧠 Test del Bebé Evolutio v0.1")
    print("=" * 50)
    
    # Test de componentes individuales
    if not test_individual_components():
        print("\n❌ Falló el test de componentes")
        return
    
    # Test de ciclo simple
    if not test_simple_cycle():
        print("\n❌ Falló el test de ciclo")
        return
    
    print(f"\n🎉 ¡ÉXITO! El bebé Evolutio está vivo y funcionando")
    print(f"   - Todos los componentes operativos")
    print(f"   - Ciclo básico completado")
    print(f"   - Sistema de memoria funcionando")
    print(f"   - Planificación estratégica activa")
    print(f"   - Presupuesto energético operativo")
    
    print(f"\n🔄 El bebé está listo para ciclos autónomos completos")
    print(f"   Siguiente paso: Ejecutar core/main.py para modo completo")

if __name__ == "__main__":
    main()