#!/usr/bin/env python3
"""
Prueba aislada del modelo Qwen3-Embedding
Para diagnosticar problemas de carga y configuración
"""

import os
import sys
import traceback

try:
    from llama_cpp import Llama
    print("✅ llama-cpp-python importado correctamente")
except ImportError as e:
    print(f"❌ Error importando llama-cpp-python: {e}")
    sys.exit(1)

# Ruta del modelo
model_path = "/home/oriaj/Prog/Python/evolutio/ml-models/Qwen3-Embedding-8B-Q6_K.gguf"

print(f"🔍 Verificando modelo en: {model_path}")
if not os.path.exists(model_path):
    print(f"❌ Archivo no encontrado: {model_path}")
    sys.exit(1)

print(f"✅ Archivo encontrado, tamaño: {os.path.getsize(model_path) / (1024**3):.2f} GB")

# Test 1: Intentar cargar con embedding=True
print("\n=== TEST 1: Carga con embedding=True ===")
try:
    model_embed = Llama(
        model_path=model_path,
        n_ctx=512,
        n_gpu_layers=20,
        n_batch=128,
        embedding=True,
        verbose=True,  # Para ver qué pasa
        n_threads=4
    )
    print("✅ Modelo cargado exitosamente con embedding=True")
    
    # Probar embedding
    text = "Hola, esto es una prueba"
    print(f"🧪 Probando embedding de: '{text}'")
    
    embedding = model_embed.create_embedding(text)
    print(f"✅ Embedding generado, dimensión: {len(embedding['data'][0]['embedding'])}")
    
    model_embed.close()
    
except Exception as e:
    print(f"❌ Error con embedding=True: {e}")
    print("📜 Traceback completo:")
    traceback.print_exc()

# Test 2: Intentar cargar sin embedding=True
print("\n=== TEST 2: Carga sin embedding=True ===")
try:
    model_text = Llama(
        model_path=model_path,
        n_ctx=512,
        n_gpu_layers=20,
        n_batch=128,
        embedding=False,
        verbose=True,
        n_threads=4
    )
    print("✅ Modelo cargado exitosamente sin embedding=True")
    
    # Probar generación de texto
    text = "Hola"
    print(f"🧪 Probando generación de texto: '{text}'")
    
    output = model_text(text, max_tokens=10, echo=False)
    print(f"✅ Texto generado: {output['choices'][0]['text']}")
    
    model_text.close()
    
except Exception as e:
    print(f"❌ Error sin embedding=True: {e}")
    print("📜 Traceback completo:")
    traceback.print_exc()

# Test 3: Información del modelo
print("\n=== TEST 3: Información del modelo ===")
try:
    # Cargar solo para obtener metadata
    model_info = Llama(
        model_path=model_path,
        n_ctx=256,
        n_gpu_layers=0,  # Solo CPU para info
        embedding=False,
        verbose=False
    )
    
    print("✅ Información del modelo obtenida")
    # Intentar obtener info si está disponible
    try:
        print(f"📊 Contexto máximo: {model_info.n_ctx}")
        print(f"📊 Vocab size: {model_info.n_vocab()}")
    except:
        print("ℹ️ No se pudo obtener metadata adicional")
    
    model_info.close()
    
except Exception as e:
    print(f"❌ Error obteniendo info: {e}")

print("\n🎯 Prueba completa")