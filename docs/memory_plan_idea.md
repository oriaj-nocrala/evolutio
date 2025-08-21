---

🧠 memory_strategy.md — Estrategia Cognitiva para Evolutio

> Gestión jerárquica de la memoria + consolidación tipo sueño + creatividad estructurada.




---

📚 1. Memoria Jerárquica (Estructura Base)

Evolutio utiliza una estructura en forma de árbol inspirada en la organización humana del recuerdo narrativo.
Cada MemoryNode tiene:

content: contenido significativo (texto, código, evento, etc.)

importance: valor entre 0.0 y 1.0 (cuánto pesa esta memoria)

usage_count: cuántas veces se ha consultado

connected_to: lista de nodos relacionados semánticamente

last_used: timestamp de última vez accedido

was_useful: si ayudó a resolver un plan exitosamente


El árbol tiene parámetros cognitivos:

K = 4: máx. ramas por nodo

D = 4: profundidad de memoria activa



---

😴 2. Ciclo de Sueño (Consolidación)

Cada N ciclos de ejecución o cuando el agente está en modo pasivo (energía baja), se ejecuta:

sleep_cycle.consolidate_memory():

1. Calcular retention_score para cada nodo:

retention_score = (
    importance * 0.4 +
    log1p(usage_count) * 0.3 +
    len(connected_to) * 0.2 +
    (1 if was_useful else 0) * 0.1
)


2. Purgar memorias:

Si retention_score < threshold y last_used es antiguo → eliminar



3. Reorganizar árbol:

Reconectar nodos huérfanos

Compactar ramas dispersas



4. Resumir nodos relacionados:

Si 3+ nodos similares → crear nodo resumen padre

Actualizar enlaces





---

💡 3. Creatividad Estructurada (Sueños Cognitivos)

Durante la fase de sueño también se activa:

sleep_cycle.dream():

1. Seleccionar 2 caminos aleatorios del árbol de memoria


2. Identificar puntos semánticos en común (clustering de embeddings)


3. Generar nodo nuevo combinando elementos relevantes de ambos


4. Etiquetar como "dreamed" para posible validación futura



Estos nodos pueden ser:

Ideas nuevas

Estrategias híbridas

Reformulaciones creativas


Creatividad basada en patrones previos. Evolutio no inventa de la nada, sino que recombina para innovar.


---

📦 4. Estructura recomendada

evolutio/
├── memory/
│   ├── tree_memory.py
│   ├── vector_memory.py
│   └── sleep_cycle.py   # ← Consolidación + Creatividad
├── core/
│   └── main.py


---

🔁 5. Activación del sueño

Activar sleep_cycle.consolidate() cada:

N ciclos de pensamiento (configurable)

Si el energy_manager detecta <10W libres

Manualmente desde el tutor (para análisis)



---

🎯 Objetivo del sistema

Reducir ruido cognitivo, potenciar memoria significativa y fomentar creatividad útil a partir de la experiencia.
Al igual que el ser humano, Evolutio debe:

Olvidar lo irrelevante

Consolidar lo esencial

Soñar con soluciones nuevas



---
