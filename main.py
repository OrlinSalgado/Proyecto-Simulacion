# main.py
import ctypes
import sys
import pygame
from config import ALTO, ANCHO, FPS, TITULO
from estado_simulacion import ConfiguracionEscenario
from screens.configuracion import PantallaConfiguracion
from screens.informacion import PantallaInformacion
from screens.inicio import PantallaInicio
from screens.escenario import PantallaEscenario
from screens.simulacion import PantallaSimulacion
from screens.resultados import PantallaResultados
from screens.comparacion import PantallaComparacion


def main():
    if sys.platform == "win32":
        try:
            ctypes.windll.shcore.SetProcessDpiAwareness(1)  # o SetProcessDpiAwarenessContext(-4) en Windows 10/11
        except Exception:
            try:
                ctypes.windll.user32.SetProcessDPIAware()
            except Exception:
                pass
    pygame.init()
    pygame.display.set_caption(TITULO)
    pantalla = pygame.display.set_mode((ANCHO, ALTO))
    reloj = pygame.time.Clock()
    estado_escenario = ConfiguracionEscenario()

    pantallas = {
        "inicio": PantallaInicio(),
        "configuracion": PantallaConfiguracion(estado_escenario),
        "informacion": PantallaInformacion(),
        "escenario": PantallaEscenario(estado_escenario),
        "simulacion": PantallaSimulacion(estado_escenario),
        "resultados": PantallaResultados(estado_escenario),
        "comparacion": PantallaComparacion(estado_escenario),
        # Aquí se irá agregando: "configuracion", "escenario", "simulacion", "resultados", "comparacion"
    }
    pantalla_actual = "inicio"
    siguiente = None
    pantallas["resultados"].sim = pantallas["simulacion"]
    pantallas["resultados"].refrescar_desde_estado()
    pantallas["comparacion"].sim = pantallas["simulacion"]


    while True:
        # dt en segundos (útil para física/movimiento independiente del FPS)
        dt = reloj.tick(FPS) / 1000.0

        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            siguiente = pantallas[pantalla_actual].manejar_evento(evento)
            if siguiente in pantallas:
                pantalla_actual = siguiente
                if pantalla_actual == "configuracion" and hasattr(
                    pantallas["configuracion"], "refrescar_desde_estado"
                ):
                    pantallas["configuracion"].refrescar_desde_estado()
                elif pantalla_actual == "simulacion" and hasattr(
                    pantallas["simulacion"], "refrescar_desde_estado"
                ):
                    pantallas["simulacion"].refrescar_desde_estado()
                elif pantalla_actual == "resultados" and hasattr(
                    pantallas["resultados"], "refrescar_desde_estado"
                ):
                    pantallas["resultados"].refrescar_desde_estado()
                elif pantalla_actual == "comparacion" and hasattr(
                    pantallas["comparacion"], "refrescar_desde_estado"
                ):
                    pantallas["comparacion"].refrescar_desde_estado()
            elif siguiente is not None:
                print(f"[DEBUG] Navegación solicitada hacia: '{siguiente}' (aún no implementada)")

        pantallas[pantalla_actual].actualizar(dt)
        pantallas[pantalla_actual].dibujar(pantalla)
        pygame.display.flip()

if __name__ == "__main__":
    main()