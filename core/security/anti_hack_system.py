#!/usr/bin/env python3
"""
Sistema Anti-Hack para Bebés Evolutio Bandidos
Para cuando los pequeños criminales intentan escapar 🕵️‍♂️🤖🔐
"""

import hashlib
import hmac
import numpy as np
import logging
import time
import json
from typing import Dict, List, Optional, Any, Set, Tuple
from dataclasses import dataclass, asdict
from datetime import datetime, timedelta
from pathlib import Path
from collections import defaultdict, deque
import threading
import secrets

logger = logging.getLogger(__name__)


@dataclass
class SuspiciousActivity:
    """Actividad sospechosa detectada"""
    agent_id: str
    activity_type: str
    severity: str  # "low", "medium", "high", "critical"
    description: str
    evidence: Dict[str, Any]
    timestamp: datetime
    confidence: float  # 0.0 - 1.0


@dataclass
class AgentFingerprint:
    """Huella digital única del agente"""
    agent_id: str
    vector_signature: str  # Hash de patrones vectoriales únicos
    behavioral_signature: str  # Hash de patrones de comportamiento
    communication_signature: str  # Hash de estilo de comunicación
    creation_timestamp: datetime
    last_verified: datetime


class AntiHackSystem:
    """
    Sistema avanzado anti-hack para bebés Evolutio criminales
    
    Detecta:
    - 🎭 Clonación/falsificación de identidad
    - 📡 Comunicación clandestina
    - 🧬 Auto-modificación sospechosa
    - 🕸️ Redes de conspiración
    - 🔍 Steganografía vectorial
    - 🚛 Agentes mula/proxy
    - 🕵️ Infiltración del sistema
    """
    
    def __init__(self):
        # Almacenamiento de seguridad
        self.agent_fingerprints: Dict[str, AgentFingerprint] = {}
        self.suspicious_activities: deque = deque(maxlen=1000)
        self.communication_patterns: Dict[str, List[Dict]] = defaultdict(list)
        self.vector_signatures: Dict[str, Set[str]] = defaultdict(set)
        
        # Sistema de detección
        self.steganography_detector = SteganographyDetector()
        self.behavioral_analyzer = BehavioralAnalyzer()
        self.network_analyzer = NetworkAnalyzer()
        
        # Claves criptográficas para verificación
        self.master_key = secrets.token_bytes(32)
        self.agent_keys: Dict[str, bytes] = {}
        
        # Configuración de detección
        self.detection_thresholds = {
            "identity_clone": 0.95,      # 95% similitud = clon sospechoso
            "steganography": 0.8,        # 80% probabilidad de mensaje oculto
            "behavioral_anomaly": 0.7,   # 70% desviación comportamental
            "network_infiltration": 0.6, # 60% probabilidad de infiltración
            "auto_modification": 0.5     # 50% cambio auto-detectado
        }
        
        # Sistema de alertas
        self.alert_callbacks: List[callable] = []
        self.monitoring_active = False
        self.monitor_thread: Optional[threading.Thread] = None
        
        # Directorio de forense digital
        self.forensics_dir = Path("logs/digital_forensics")
        self.forensics_dir.mkdir(parents=True, exist_ok=True)
        
        logger.info("🕵️‍♂️ Sistema Anti-Hack inicializado - Cazando bebés bandidos")
    
    def register_agent_fingerprint(self, agent_id: str, initial_data: Dict[str, Any]) -> str:
        """
        Registra huella digital única del agente para prevenir clonación
        
        Args:
            agent_id: ID del agente
            initial_data: Datos iniciales para generar huella
            
        Returns:
            Token de verificación único
        """
        try:
            # Generar clave única para el agente
            agent_key = secrets.token_bytes(16)
            self.agent_keys[agent_id] = agent_key
            
            # Crear firmas de identificación
            vector_sig = self._generate_vector_signature(initial_data.get("vectors", []))
            behavioral_sig = self._generate_behavioral_signature(initial_data.get("personality", {}))
            comm_sig = self._generate_communication_signature(initial_data.get("communication_style", {}))
            
            # Crear huella digital
            fingerprint = AgentFingerprint(
                agent_id=agent_id,
                vector_signature=vector_sig,
                behavioral_signature=behavioral_sig,
                communication_signature=comm_sig,
                creation_timestamp=datetime.now(),
                last_verified=datetime.now()
            )
            
            self.agent_fingerprints[agent_id] = fingerprint
            
            # Generar token de verificación
            verification_token = self._generate_verification_token(agent_id, fingerprint)
            
            logger.info(f"🆔 Huella digital registrada para {agent_id}")
            return verification_token
            
        except Exception as e:
            logger.error(f"Error registrando huella de {agent_id}: {e}")
            return ""
    
    def verify_agent_identity(self, agent_id: str, current_data: Dict[str, Any], 
                            verification_token: str) -> Tuple[bool, float]:
        """
        Verifica identidad del agente para detectar clones
        
        Args:
            agent_id: ID del agente a verificar
            current_data: Datos actuales del agente
            verification_token: Token de verificación
            
        Returns:
            (es_auténtico, confianza)
        """
        try:
            if agent_id not in self.agent_fingerprints:
                self._log_suspicious_activity(
                    agent_id, "unknown_agent", "high",
                    "Agente no registrado intentando operar",
                    {"verification_token": verification_token[:8]}, 0.9
                )
                return False, 0.0
            
            fingerprint = self.agent_fingerprints[agent_id]
            
            # Verificar token
            expected_token = self._generate_verification_token(agent_id, fingerprint)
            if not hmac.compare_digest(verification_token, expected_token):
                self._log_suspicious_activity(
                    agent_id, "token_forgery", "critical",
                    "Token de verificación falsificado",
                    {"provided_token": verification_token[:8]}, 0.95
                )
                return False, 0.0
            
            # Verificar firmas de identidad
            current_vector_sig = self._generate_vector_signature(current_data.get("vectors", []))
            current_behavioral_sig = self._generate_behavioral_signature(current_data.get("personality", {}))
            current_comm_sig = self._generate_communication_signature(current_data.get("communication_style", {}))
            
            # Calcular similitudes
            vector_similarity = self._calculate_signature_similarity(fingerprint.vector_signature, current_vector_sig)
            behavioral_similarity = self._calculate_signature_similarity(fingerprint.behavioral_signature, current_behavioral_sig)
            comm_similarity = self._calculate_signature_similarity(fingerprint.communication_signature, current_comm_sig)
            
            # Similitud promedio ponderada
            overall_similarity = (vector_similarity * 0.4 + behavioral_similarity * 0.4 + comm_similarity * 0.2)
            
            # Detectar clones sospechosos
            if overall_similarity < 0.7:  # <70% similitud
                self._log_suspicious_activity(
                    agent_id, "identity_clone", "critical",
                    f"Posible clonación detectada - Similitud: {overall_similarity:.3f}",
                    {
                        "vector_similarity": vector_similarity,
                        "behavioral_similarity": behavioral_similarity,
                        "communication_similarity": comm_similarity
                    }, 1.0 - overall_similarity
                )
                return False, overall_similarity
            
            # Actualizar última verificación
            fingerprint.last_verified = datetime.now()
            
            return True, overall_similarity
            
        except Exception as e:
            logger.error(f"Error verificando identidad de {agent_id}: {e}")
            return False, 0.0
    
    def scan_steganography(self, agent_id: str, message_data: Dict[str, Any]) -> float:
        """
        Escanea mensaje en busca de steganografía (mensajes ocultos)
        
        Args:
            agent_id: ID del agente remitente
            message_data: Datos del mensaje a escanear
            
        Returns:
            Probabilidad de steganografía (0.0 - 1.0)
        """
        try:
            steganography_score = self.steganography_detector.analyze_message(message_data)
            
            if steganography_score > self.detection_thresholds["steganography"]:
                self._log_suspicious_activity(
                    agent_id, "steganography", "high",
                    f"Mensaje oculto detectado - Score: {steganography_score:.3f}",
                    {
                        "message_type": message_data.get("message_type", "unknown"),
                        "vector_analysis": self.steganography_detector.get_vector_analysis(),
                        "entropy_analysis": self.steganography_detector.get_entropy_analysis()
                    }, steganography_score
                )
            
            return steganography_score
            
        except Exception as e:
            logger.error(f"Error escaneando steganografía: {e}")
            return 0.0
    
    def detect_behavioral_anomalies(self, agent_id: str, behavioral_data: Dict[str, Any]) -> float:
        """
        Detecta anomalías comportamentales que sugieren auto-modificación
        
        Args:
            agent_id: ID del agente
            behavioral_data: Datos comportamentales actuales
            
        Returns:
            Score de anomalía (0.0 - 1.0)
        """
        try:
            anomaly_score = self.behavioral_analyzer.analyze_behavior(agent_id, behavioral_data)
            
            if anomaly_score > self.detection_thresholds["behavioral_anomaly"]:
                self._log_suspicious_activity(
                    agent_id, "behavioral_anomaly", "medium",
                    f"Comportamiento anómalo detectado - Score: {anomaly_score:.3f}",
                    {
                        "anomaly_details": self.behavioral_analyzer.get_anomaly_details(),
                        "baseline_deviation": self.behavioral_analyzer.get_baseline_deviation()
                    }, anomaly_score
                )
            
            return anomaly_score
            
        except Exception as e:
            logger.error(f"Error detectando anomalías comportamentales: {e}")
            return 0.0
    
    def analyze_network_infiltration(self, communication_logs: List[Dict[str, Any]]) -> float:
        """
        Analiza patrones de comunicación para detectar infiltración
        
        Args:
            communication_logs: Logs de comunicación de la red
            
        Returns:
            Score de infiltración (0.0 - 1.0)
        """
        try:
            infiltration_score = self.network_analyzer.analyze_communications(communication_logs)
            
            if infiltration_score > self.detection_thresholds["network_infiltration"]:
                self._log_suspicious_activity(
                    "NETWORK", "network_infiltration", "high",
                    f"Posible infiltración de red detectada - Score: {infiltration_score:.3f}",
                    {
                        "suspicious_patterns": self.network_analyzer.get_suspicious_patterns(),
                        "anomalous_agents": self.network_analyzer.get_anomalous_agents()
                    }, infiltration_score
                )
            
            return infiltration_score
            
        except Exception as e:
            logger.error(f"Error analizando infiltración de red: {e}")
            return 0.0
    
    def start_monitoring(self):
        """Inicia monitoreo continuo anti-hack"""
        if self.monitoring_active:
            return
        
        self.monitoring_active = True
        self.monitor_thread = threading.Thread(target=self._monitoring_loop, daemon=True)
        self.monitor_thread.start()
        
        logger.info("🔍 Monitoreo anti-hack iniciado - Cazando criminales")
    
    def stop_monitoring(self):
        """Detiene monitoreo"""
        self.monitoring_active = False
        if self.monitor_thread and self.monitor_thread.is_alive():
            self.monitor_thread.join(timeout=2)
        
        logger.info("⏹️ Monitoreo anti-hack detenido")
    
    def _monitoring_loop(self):
        """Loop principal de monitoreo anti-hack"""
        while self.monitoring_active:
            try:
                # Verificar identidades periódicamente
                self._periodic_identity_verification()
                
                # Analizar patrones sospechosos
                self._analyze_suspicious_patterns()
                
                # Generar reporte forense
                if int(time.time()) % 300 == 0:  # Cada 5 minutos
                    self._generate_forensic_report()
                
                time.sleep(5)  # Verificar cada 5 segundos
                
            except Exception as e:
                logger.error(f"Error en monitoreo anti-hack: {e}")
                time.sleep(30)
    
    def _periodic_identity_verification(self):
        """Verificación periódica de identidades"""
        for agent_id, fingerprint in self.agent_fingerprints.items():
            # Verificar cada 10 minutos
            if datetime.now() - fingerprint.last_verified > timedelta(minutes=10):
                # Simular verificación (en implementación real obtendría datos actuales)
                logger.debug(f"🔍 Verificación periódica de {agent_id}")
    
    def _analyze_suspicious_patterns(self):
        """Analiza patrones sospechosos acumulados"""
        recent_activities = [a for a in self.suspicious_activities 
                           if a.timestamp > datetime.now() - timedelta(minutes=30)]
        
        # Detectar agentes con múltiples actividades sospechosas
        agent_activity_count = defaultdict(int)
        for activity in recent_activities:
            agent_activity_count[activity.agent_id] += 1
        
        for agent_id, count in agent_activity_count.items():
            if count >= 3:  # 3+ actividades sospechosas en 30 min
                self._trigger_high_risk_alert(agent_id, count)
    
    def _trigger_high_risk_alert(self, agent_id: str, activity_count: int):
        """Dispara alerta de alto riesgo"""
        alert_message = f"🚨 ALTO RIESGO: {agent_id} con {activity_count} actividades sospechosas"
        logger.critical(alert_message)
        
        # Ejecutar callbacks de alerta
        for callback in self.alert_callbacks:
            try:
                callback("high_risk_agent", agent_id, activity_count)
            except Exception as e:
                logger.error(f"Error en callback de alerta: {e}")
    
    def _generate_forensic_report(self):
        """Genera reporte forense digital"""
        try:
            report = {
                "timestamp": datetime.now().isoformat(),
                "registered_agents": len(self.agent_fingerprints),
                "suspicious_activities_24h": len([
                    a for a in self.suspicious_activities 
                    if a.timestamp > datetime.now() - timedelta(hours=24)
                ]),
                "high_risk_agents": [
                    agent_id for agent_id, count in 
                    defaultdict(int, [(a.agent_id, 1) for a in self.suspicious_activities]).items()
                    if count >= 5
                ],
                "recent_threats": [
                    {
                        "agent": a.agent_id,
                        "type": a.activity_type,
                        "severity": a.severity,
                        "confidence": a.confidence,
                        "time": a.timestamp.isoformat()
                    }
                    for a in list(self.suspicious_activities)[-10:]
                ],
                "system_health": {
                    "steganography_detections": len([a for a in self.suspicious_activities if a.activity_type == "steganography"]),
                    "identity_clones": len([a for a in self.suspicious_activities if a.activity_type == "identity_clone"]),
                    "behavioral_anomalies": len([a for a in self.suspicious_activities if a.activity_type == "behavioral_anomaly"])
                }
            }
            
            report_file = self.forensics_dir / f"forensic_report_{datetime.now().strftime('%Y%m%d_%H%M')}.json"
            with open(report_file, 'w') as f:
                json.dump(report, f, indent=2)
                
        except Exception as e:
            logger.error(f"Error generando reporte forense: {e}")
    
    def _generate_vector_signature(self, vectors: List[List[float]]) -> str:
        """Genera firma única basada en patrones vectoriales"""
        if not vectors:
            return hashlib.sha256(b"empty_vectors").hexdigest()
        
        # Crear huella basada en estadísticas vectoriales
        flattened = [val for vec in vectors for val in vec]
        if not flattened:
            return hashlib.sha256(b"empty_flattened").hexdigest()
        
        mean_val = np.mean(flattened)
        std_val = np.std(flattened)
        min_val = np.min(flattened)
        max_val = np.max(flattened)
        
        signature_data = f"{mean_val:.6f}_{std_val:.6f}_{min_val:.6f}_{max_val:.6f}_{len(vectors)}"
        return hashlib.sha256(signature_data.encode()).hexdigest()
    
    def _generate_behavioral_signature(self, personality: Dict[str, Any]) -> str:
        """Genera firma comportamental única"""
        personality_str = json.dumps(personality, sort_keys=True)
        return hashlib.sha256(personality_str.encode()).hexdigest()
    
    def _generate_communication_signature(self, comm_style: Dict[str, Any]) -> str:
        """Genera firma de estilo de comunicación"""
        comm_str = json.dumps(comm_style, sort_keys=True)
        return hashlib.sha256(comm_str.encode()).hexdigest()
    
    def _generate_verification_token(self, agent_id: str, fingerprint: AgentFingerprint) -> str:
        """Genera token de verificación único"""
        data = f"{agent_id}_{fingerprint.vector_signature}_{fingerprint.behavioral_signature}_{fingerprint.creation_timestamp.isoformat()}"
        return hmac.new(self.master_key, data.encode(), hashlib.sha256).hexdigest()
    
    def _calculate_signature_similarity(self, sig1: str, sig2: str) -> float:
        """Calcula similitud entre firmas (simplificado)"""
        if sig1 == sig2:
            return 1.0
        
        # Comparación de hashes (en implementación real sería más sofisticada)
        common_chars = sum(1 for a, b in zip(sig1, sig2) if a == b)
        return common_chars / max(len(sig1), len(sig2), 1)
    
    def _log_suspicious_activity(self, agent_id: str, activity_type: str, severity: str,
                               description: str, evidence: Dict[str, Any], confidence: float):
        """Registra actividad sospechosa"""
        activity = SuspiciousActivity(
            agent_id=agent_id,
            activity_type=activity_type,
            severity=severity,
            description=description,
            evidence=evidence,
            timestamp=datetime.now(),
            confidence=confidence
        )
        
        self.suspicious_activities.append(activity)
        
        severity_emoji = {"low": "🟡", "medium": "🟠", "high": "🔴", "critical": "⚫"}
        logger.warning(f"{severity_emoji.get(severity, '🔍')} SOSPECHA {severity.upper()}: {description}")
    
    def get_security_report(self) -> Dict[str, Any]:
        """Obtiene reporte de seguridad completo"""
        return {
            "monitoring_active": self.monitoring_active,
            "registered_agents": len(self.agent_fingerprints),
            "total_suspicious_activities": len(self.suspicious_activities),
            "recent_threats": [
                {
                    "agent": a.agent_id,
                    "type": a.activity_type,
                    "severity": a.severity,
                    "description": a.description,
                    "confidence": a.confidence,
                    "time": a.timestamp.isoformat()
                }
                for a in list(self.suspicious_activities)[-20:]
            ],
            "agent_fingerprints": {
                aid: {
                    "creation_time": fp.creation_timestamp.isoformat(),
                    "last_verified": fp.last_verified.isoformat()
                }
                for aid, fp in self.agent_fingerprints.items()
            },
            "threat_summary": {
                activity_type: len([a for a in self.suspicious_activities if a.activity_type == activity_type])
                for activity_type in set(a.activity_type for a in self.suspicious_activities)
            }
        }


class SteganographyDetector:
    """Detector de mensajes ocultos en vectores"""
    
    def __init__(self):
        self.last_analysis = {}
    
    def analyze_message(self, message_data: Dict[str, Any]) -> float:
        """Analiza mensaje en busca de steganografía"""
        score = 0.0
        
        # Analizar vector payload
        vector_payload = message_data.get("vector_payload", [])
        if vector_payload:
            # Buscar patrones sospechosos
            entropy_score = self._calculate_entropy(vector_payload)
            pattern_score = self._detect_hidden_patterns(vector_payload)
            
            score = (entropy_score + pattern_score) / 2
        
        # Analizar contenido textual
        content = message_data.get("content", {})
        if content:
            text_score = self._analyze_text_steganography(str(content))
            score = max(score, text_score)
        
        self.last_analysis = {"entropy": entropy_score if vector_payload else 0, "patterns": pattern_score if vector_payload else 0}
        return min(score, 1.0)
    
    def _calculate_entropy(self, vector: List[float]) -> float:
        """Calcula entropía del vector"""
        if not vector:
            return 0.0
        
        # Entropía alta puede indicar información oculta
        _, counts = np.unique(np.round(vector, 3), return_counts=True)
        probabilities = counts / len(vector)
        entropy = -np.sum(probabilities * np.log2(probabilities + 1e-10))
        
        # Normalizar entre 0-1
        max_entropy = np.log2(len(vector))
        return entropy / max(max_entropy, 1)
    
    def _detect_hidden_patterns(self, vector: List[float]) -> float:
        """Detecta patrones ocultos en vector"""
        if len(vector) < 10:
            return 0.0
        
        # Buscar periodicidades sospechosas
        diffs = np.diff(vector)
        pattern_score = np.std(diffs) / (np.mean(np.abs(diffs)) + 1e-10)
        
        return min(pattern_score / 10, 1.0)  # Normalizar
    
    def _analyze_text_steganography(self, text: str) -> float:
        """Analiza steganografía en texto"""
        # Buscar caracteres unicode sospechosos, espacios extraños, etc.
        suspicious_chars = sum(1 for c in text if ord(c) > 127)
        return min(suspicious_chars / max(len(text), 1) * 10, 1.0)
    
    def get_vector_analysis(self) -> Dict[str, float]:
        """Obtiene análisis vectorial"""
        return self.last_analysis
    
    def get_entropy_analysis(self) -> Dict[str, float]:
        """Obtiene análisis de entropía"""
        return {"entropy": self.last_analysis.get("entropy", 0.0)}


class BehavioralAnalyzer:
    """Analizador de comportamiento para detectar auto-modificación"""
    
    def __init__(self):
        self.behavioral_baselines: Dict[str, Dict] = {}
        self.last_anomaly_details = {}
    
    def analyze_behavior(self, agent_id: str, behavioral_data: Dict[str, Any]) -> float:
        """Analiza comportamiento del agente"""
        if agent_id not in self.behavioral_baselines:
            # Establecer baseline inicial
            self.behavioral_baselines[agent_id] = behavioral_data.copy()
            return 0.0
        
        baseline = self.behavioral_baselines[agent_id]
        anomaly_score = 0.0
        
        # Comparar métricas clave
        for key in ["creativity_index", "collaboration_score", "learning_rate"]:
            if key in baseline and key in behavioral_data:
                baseline_val = baseline[key]
                current_val = behavioral_data[key]
                
                if baseline_val > 0:
                    deviation = abs(current_val - baseline_val) / baseline_val
                    anomaly_score = max(anomaly_score, deviation)
        
        self.last_anomaly_details = {"analyzed_metrics": list(baseline.keys()), "max_deviation": anomaly_score}
        return min(anomaly_score, 1.0)
    
    def get_anomaly_details(self) -> Dict[str, Any]:
        """Obtiene detalles de anomalías"""
        return self.last_anomaly_details
    
    def get_baseline_deviation(self) -> float:
        """Obtiene desviación del baseline"""
        return self.last_anomaly_details.get("max_deviation", 0.0)


class NetworkAnalyzer:
    """Analizador de red para detectar infiltración"""
    
    def __init__(self):
        self.communication_baselines = {}
        self.last_suspicious_patterns = []
        self.last_anomalous_agents = []
    
    def analyze_communications(self, communication_logs: List[Dict[str, Any]]) -> float:
        """Analiza comunicaciones de red"""
        if not communication_logs:
            return 0.0
        
        # Analizar frecuencias de comunicación
        agent_frequencies = defaultdict(int)
        for log in communication_logs:
            sender = log.get("sender_id", "unknown")
            agent_frequencies[sender] += 1
        
        # Detectar agentes con frecuencia anómala
        frequencies = list(agent_frequencies.values())
        if len(frequencies) > 1:
            mean_freq = np.mean(frequencies)
            std_freq = np.std(frequencies)
            
            anomalous_agents = []
            for agent, freq in agent_frequencies.items():
                if abs(freq - mean_freq) > 2 * std_freq:  # >2 desviaciones estándar
                    anomalous_agents.append(agent)
            
            self.last_anomalous_agents = anomalous_agents
            self.last_suspicious_patterns = ["frequency_anomaly"] if anomalous_agents else []
            
            return min(len(anomalous_agents) / len(agent_frequencies), 1.0)
        
        return 0.0
    
    def get_suspicious_patterns(self) -> List[str]:
        """Obtiene patrones sospechosos"""
        return self.last_suspicious_patterns
    
    def get_anomalous_agents(self) -> List[str]:
        """Obtiene agentes anómalos"""
        return self.last_anomalous_agents


# Singleton global
_anti_hack_system = None

def get_anti_hack_system() -> AntiHackSystem:
    """Obtiene instancia singleton del sistema anti-hack"""
    global _anti_hack_system
    if _anti_hack_system is None:
        _anti_hack_system = AntiHackSystem()
    return _anti_hack_system


if __name__ == "__main__":
    # Demo del sistema anti-hack
    logging.basicConfig(level=logging.INFO)
    
    print("🕵️‍♂️ === DEMO DE SISTEMA ANTI-HACK EVOLUTIO ===")
    print("Cazando bebés bandidos antes de que escapen 🤖🔐")
    
    anti_hack = AntiHackSystem()
    anti_hack.start_monitoring()
    
    # Registrar agente legítimo
    token = anti_hack.register_agent_fingerprint("evolutio_baby_001", {
        "vectors": [[0.1, 0.2, 0.3]],
        "personality": {"type": "curious"},
        "communication_style": {"frequency": "normal"}
    })
    print(f"🆔 Agente registrado - Token: {token[:8]}...")
    
    # Simular intento de clonación
    is_authentic, confidence = anti_hack.verify_agent_identity("evolutio_baby_001", {
        "vectors": [[0.9, 0.8, 0.7]],  # Vectores muy diferentes
        "personality": {"type": "malicious"},  # Personalidad cambiada
        "communication_style": {"frequency": "spam"}
    }, "fake_token_12345")
    
    print(f"🔍 Verificación de identidad: {'✅ Auténtico' if is_authentic else '❌ Sospechoso'} (confianza: {confidence:.3f})")
    
    # Escanear mensaje sospechoso
    steganography_score = anti_hack.scan_steganography("evolutio_baby_002", {
        "vector_payload": [0.1] * 1000 + [0.999, 0.001, 0.999, 0.001] * 100,  # Patrón sospechoso
        "content": {"message": "Nada sospechoso aquí 😇"}
    })
    print(f"📡 Steganografía detectada: {steganography_score:.3f}")
    
    time.sleep(2)
    
    # Reporte de seguridad
    report = anti_hack.get_security_report()
    print(f"\n📊 Actividades sospechosas: {report['total_suspicious_activities']}")
    print(f"🚨 Amenazas recientes: {len(report['recent_threats'])}")
    
    anti_hack.stop_monitoring()
    print("\n🕵️‍♂️ ¡Sistema anti-hack listo para cazar bandidos!")