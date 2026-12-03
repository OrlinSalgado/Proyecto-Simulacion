# estado_simulacion.py
from dataclasses import dataclass, field


@dataclass
class ConfiguracionEscenario:
    cantidad_personas: int = 50
    salidas_cantidad: int = 2
    velocidad_base: float = 1.2       # m/s
    variacion_velocidad: float = 0.3  # ± m/s
    distribucion_inicial: str = "Distribución aleatoria"
    es_editado: bool = False
    # Zonas transitables normalizadas (0.0 a 1.0): (x, y, ancho, alto)
    zonas_transitables: list = field(
        default_factory=lambda: [
            (0.06, 0.14, 0.34, 0.28),  # Habitación superior izquierda
            (0.42, 0.14, 0.44, 0.28),  # Habitación superior derecha
            (0.06, 0.45, 0.80, 0.17),  # Pasillo central
            (0.06, 0.65, 0.38, 0.23),  # Habitación inferior izquierda
            (0.46, 0.65, 0.40, 0.23),  # Habitación inferior derecha
        ]
    )
    # Obstáculos bloqueantes normalizados (0.0 a 1.0): (x, y, ancho, alto)
    obstaculos: list = field(
        default_factory=lambda: [
            (0.11, 0.24, 0.11, 0.05),
            (0.62, 0.75, 0.13, 0.05),
        ]
    )