#!/usr/bin/env python3
"""
Intervención Cognitiva para Evolutio
Rompe bucles de especialización excesiva inyectando diversidad situacional
"""
import json
import random
from pathlib import Path

def inject_cognitive_diversity():
    """Inyecta diversidad en el estado de Evolutio para romper bucles"""
    
    # Leer estado actual
    state_file = Path("seeds/evolutio_baby_001_state.json")
    with open(state_file, 'r') as f:
        data = json.load(f)
    
    # Backup del estado original
    backup_file = Path("seeds/evolutio_baby_001_state_pre_intervention.json")
    with open(backup_file, 'w') as f:
        json.dump(data, f, indent=2)
    
    print("🔧 INTERVENCIÓN COGNITIVA INICIADA")
    print(f"📄 Backup creado: {backup_file}")
    
    # Intervención 1: Inyectar errores artificiales para reactivar circuitos de manejo de errores
    data["state"]["errors_in_session"] = 3
    data["state"]["successes_in_session"] = 200  # Reducir un poco el sesgo de éxito
    
    # Intervención 2: Aumentar confusión para activar circuitos de exploración
    data["state"]["confusion_level"] = 0.4
    
    # Intervención 3: Resetear tasa de aprendizaje para reactivar plasticidad
    data["state"]["learning_rate"] = 1.2
    
    # Intervención 4: Simular tiempo sin progreso para activar circuitos de estancamiento
    data["state"]["cycle_count"] = 175  # Simular 5 ciclos adicionales
    
    # Intervención 5: Inyectar contexto de descubrimiento
    data["state"]["discoveries_in_session"] = 2
    
    print("🧠 Modificaciones aplicadas:")
    print(f"   - Errores inyectados: 3")
    print(f"   - Confusión introducida: 0.4")
    print(f"   - Aprendizaje resetado: 1.2")
    print(f"   - Descubrimientos simulados: 2")
    
    # Guardar estado modificado
    with open(state_file, 'w') as f:
        json.dump(data, f, indent=2)
    
    print(f"💾 Estado modificado guardado en: {state_file}")
    print("🔄 Evolutio ahora debería explorar nuevos patrones cognitivos")

if __name__ == "__main__":
    inject_cognitive_diversity()