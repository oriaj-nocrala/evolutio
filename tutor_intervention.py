#!/usr/bin/env python3
"""
Intervención Educativa: Forzar consulta al tutor
Inyecta confusión para que Evolutio busque ayuda del tutor Linux
"""
import json
from pathlib import Path

def force_tutor_consultation():
    """Crea condiciones para que Evolutio NECESITE consultar al tutor"""
    
    # Leer estado actual
    state_file = Path("seeds/evolutio_baby_001_state.json")
    with open(state_file, 'r') as f:
        data = json.load(f)
    
    # Backup del estado
    backup_file = Path("seeds/evolutio_baby_001_state_pre_tutor.json")
    with open(backup_file, 'w') as f:
        json.dump(data, f, indent=2)
    
    print("🎓 INTERVENCIÓN EDUCATIVA: FORZAR CONSULTA AL TUTOR")
    print(f"📄 Backup creado: {backup_file}")
    
    # Intervención para activar consulta al tutor
    # El planificador consulta al tutor cuando:
    # 1. Hay > 3 errores
    # 2. Hay confusión > 0.7
    # 3. Estancamiento > 10 minutos
    
    data["state"]["errors_in_session"] = 4  # Trigger consulta por errores
    data["state"]["confusion_level"] = 0.8  # Trigger consulta por confusión
    data["state"]["successes_in_session"] = 100  # Reducir sesgo excesivo
    data["state"]["learning_rate"] = 1.0  # Reset aprendizaje
    data["state"]["cycle_count"] = 210  # Simular más tiempo
    
    # Resetear time since last tutor para permitir nueva consulta
    data["state"]["last_tutor_consultation"] = None
    
    print("🧠 Condiciones creadas para consulta al tutor:")
    print(f"   - Errores: 4 (>3 trigger)")
    print(f"   - Confusión: 0.8 (>0.7 trigger)")  
    print(f"   - Sin consulta previa al tutor")
    print(f"   - Situación que requiere orientación externa")
    
    # Guardar estado modificado
    with open(state_file, 'w') as f:
        json.dump(data, f, indent=2)
    
    print(f"💾 Estado modificado guardado")
    print("🎓 Evolutio ahora NECESITA consultar al tutor para resolver confusión")

if __name__ == "__main__":
    force_tutor_consultation()