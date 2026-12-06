# estado_simulacion.py
from dataclasses import dataclass, field


@dataclass
class ConfiguracionEscenario:
    cantidad_personas: int = 20
    salidas_cantidad: int = 2
    velocidad_base: float = 1.2       # m/s
    variacion_velocidad: float = 0.3  # ± m/s
    distribucion_inicial: str = "Distribución aleatoria"
    es_editado: bool = False

    # Salas y pasillos normalizados (0.0 a 1.0): dict con tipo ("sala" | "pasillo")
    salas_pasillos: list = field(
        default_factory=lambda: [
            {"id": "SALA-1", "tipo": "sala", "x": 0.06, "y": 0.14, "w": 0.34, "h": 0.28},
            {"id": "SALA-2", "tipo": "sala", "x": 0.42, "y": 0.14, "w": 0.44, "h": 0.28},
            {"id": "PAS-1", "tipo": "pasillo", "x": 0.06, "y": 0.45, "w": 0.80, "h": 0.17},
            {"id": "SALA-3", "tipo": "sala", "x": 0.06, "y": 0.65, "w": 0.38, "h": 0.23},
            {"id": "SALA-4", "tipo": "sala", "x": 0.46, "y": 0.65, "w": 0.40, "h": 0.23},
        ]
    )

    # Puertas internas normalizadas
    puertas: list = field(
        default_factory=lambda: [
            {"id": "P-01", "x": 0.22, "y": 0.415, "w": 0.06, "h": 0.042, "abierta": True},
            {"id": "P-02", "x": 0.62, "y": 0.415, "w": 0.06, "h": 0.042, "abierta": True},
            {"id": "P-03", "x": 0.22, "y": 0.615, "w": 0.06, "h": 0.042, "abierta": True},
            {"id": "P-04", "x": 0.62, "y": 0.615, "w": 0.06, "h": 0.042, "abierta": True},
        ]
    )

    # Salidas de emergencia normalizadas
    salidas: list = field(
        default_factory=lambda: [
            {"id": "S-01", "x": 0.855, "y": 0.24, "w": 0.016, "h": 0.12, "label": "SALIDA 2"},
            {"id": "S-02", "x": 0.22, "y": 0.875, "w": 0.09, "h": 0.016, "label": "SALIDA 1"},
        ]
    )

    # Obstáculos bloqueantes normalizados
    obstaculos: list = field(
        default_factory=lambda: [
            {"id": "O-01", "x": 0.11, "y": 0.24, "w": 0.11, "h": 0.05},
            {"id": "O-02", "x": 0.62, "y": 0.75, "w": 0.13, "h": 0.05},
        ]
    )