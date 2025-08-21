#!/usr/bin/env python3
"""
Gestor Singleton del Modelo Qwen3-Embedding
Evita cargas múltiples y conflictos de recursos
"""

import os
import logging
import threading
from typing import Optional
import numpy as np

try:
    from llama_cpp import Llama
except ImportError:
    Llama = None

logger = logging.getLogger(__name__)


class QwenModelManager:
    """
    Gestor singleton del modelo Qwen3-Embedding
    Garantiza una sola instancia del modelo en memoria
    """
    
    _instance = None
    _lock = threading.Lock()
    _model = None
    _model_path = None
    _is_loaded = False
    _load_lock = threading.Lock()
    _inference_lock = threading.Lock()  # Lock para serializar inferencia
    
    def __new__(cls):
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = super(QwenModelManager, cls).__new__(cls)
        return cls._instance
    
    def __init__(self):
        # Solo inicializar una vez
        if not hasattr(self, '_initialized'):
            self._initialized = True
            logger.info("QwenModelManager singleton inicializado")
    
    def load_model(self, model_path: str) -> bool:
        """
        Carga el modelo Qwen si no está ya cargado
        
        Args:
            model_path: Ruta al modelo GGUF
            
        Returns:
            True si el modelo está cargado, False si falló
        """
        with self._load_lock:
            # Si ya está cargado con la misma ruta, retornar True
            if self._is_loaded and self._model_path == model_path:
                return True
            
            # Si está cargado con diferente ruta, cerrar primero
            if self._is_loaded and self._model_path != model_path:
                self._close_model()
            
            # Verificar si el archivo existe
            if not os.path.exists(model_path):
                logger.error(f"Modelo no encontrado: {model_path}")
                return False
            
            if Llama is None:
                logger.error("llama-cpp-python no disponible")
                return False
            
            try:
                logger.info(f"Cargando modelo Qwen3-Embedding: {model_path}")
                
                # Configuración optimizada para embeddings
                self._model = Llama(
                    model_path=model_path,
                    n_ctx=512,    # Contexto pequeño para embeddings
                    n_gpu_layers=25,  # GPU layers para performance
                    n_batch=128,  # Batch pequeño para embeddings
                    embedding=True,  # Modo embedding específico
                    verbose=False,
                    n_threads=4,
                    use_mmap=True,
                    use_mlock=False,
                    logits_all=False
                )
                
                self._model_path = model_path
                self._is_loaded = True
                
                logger.info(f"✅ Modelo Qwen3-Embedding cargado exitosamente (singleton)")
                return True
                
            except Exception as e:
                logger.error(f"Error cargando modelo Qwen3-Embedding: {e}")
                self._model = None
                self._is_loaded = False
                self._model_path = None
                return False
    
    def get_embedding(self, text: str) -> Optional[np.ndarray]:
        """
        Obtiene embedding de un texto usando el modelo singleton
        Thread-safe con serialización de inferencia
        
        Args:
            text: Texto para procesar
            
        Returns:
            Array numpy con el embedding o None si falló
        """
        if not self._is_loaded or self._model is None:
            logger.debug("Modelo no cargado para generar embedding")
            return None
        
        # Serializar acceso al modelo para evitar conflictos de concurrencia
        with self._inference_lock:
            try:
                # Generar embedding con el modelo singleton
                embedding = self._model.create_embedding(text)
                embedding_vec = np.array(embedding['data'][0]['embedding'])
                
                # Log dimensiones solo en el primer uso por instancia
                if not hasattr(self, '_dimension_logged'):
                    logger.info(f"Qwen embedding dimensión detectada: {len(embedding_vec)} (singleton)")
                    self._dimension_logged = True
                
                return embedding_vec
                
            except Exception as e:
                logger.error(f"Error generando embedding con Qwen singleton: {e}")
                return None
    
    def _close_model(self):
        """Cierra el modelo actual"""
        if self._model is not None:
            try:
                self._model.close()
                logger.info("Modelo Qwen cerrado")
            except Exception as e:
                logger.warning(f"Error cerrando modelo: {e}")
            finally:
                self._model = None
                self._is_loaded = False
                self._model_path = None
    
    def is_loaded(self) -> bool:
        """Verifica si el modelo está cargado"""
        return self._is_loaded and self._model is not None
    
    def get_model_info(self) -> dict:
        """Obtiene información del modelo cargado"""
        return {
            "is_loaded": self._is_loaded,
            "model_path": self._model_path,
            "model_instance": self._model is not None
        }
    
    def __del__(self):
        """Cleanup al destruir la instancia"""
        self._close_model()


# Función de conveniencia para obtener la instancia singleton
def get_qwen_manager() -> QwenModelManager:
    """Obtiene la instancia singleton del gestor Qwen"""
    return QwenModelManager()