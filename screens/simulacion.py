# screens/simulacion.py
import heapq
import math
import random
import pygame

# Resolución de la cuadrícula de navegación.
# Cada celda representa 0.01 unidades del plano normalizado.
GRID_STEP = 0.01

# Movimientos posibles: arriba, abajo, izquierda, derecha
# y las cuatro diagonales.
MOVIMIENTOS_ASTAR = [
    (-1, 0, 1.0),
    (1, 0, 1.0),
    (0, -1, 1.0),
    (0, 1, 1.0),
    (-1, -1, 1.4142),
    (-1, 1, 1.4142),
    (1, -1, 1.4142),
    (1, 1, 1.4142),
]

from config import (
    ALTO,
    ANCHO,
    AZUL_BOTON,
    AZUL_TEXTO,
    BLANCO,
    BORDE_PLANO,
    BORDE_SUAVE,
    CIRCULO_SUAVE,
    FONDO_APP,
    ROJO_OBSTACULO,
    TEXTO_MUTED,
    TEXTO_OSCURO,
    TEXTO_SECUNDARIO,
    VERDE_SALIDA,
)
from estado_simulacion import ConfiguracionEscenario
from ui import BarraLateral, Boton, cargar_fuente

COLOR_PUERTA_ABIERTA_RELLENO = (253, 230, 138)
COLOR_PUERTA_ABIERTA_BORDE = (217, 119, 6)
COLOR_PUERTA_CERRADA_RELLENO = (254, 215, 170)
COLOR_PASILLO = (241, 245, 249)


class PantallaSimulacion:
    def __init__(self, estado: ConfiguracionEscenario | None = None):
        self.estado = estado if estado is not None else ConfiguracionEscenario()

        self.fuente_h1 = cargar_fuente(28, bold=True)
        self.fuente_sub = cargar_fuente(14)
        self.fuente_sec = cargar_fuente(18, bold=True)
        self.fuente_nota = cargar_fuente(12)
        self.fuente_label = cargar_fuente(13)
        self.fuente_bold = cargar_fuente(13, bold=True)
        self.fuente_reloj = cargar_fuente(24, bold=True)
        self.fuente_btn = cargar_fuente(14, bold=True)

        self.sidebar = BarraLateral(ancho=240, incluir_informacion=False)
        self.sidebar_w = self.sidebar.ancho
        
        self.evacuaciones_por_salida = {}
        self.congestion_actual_nivel = 0
        self.congestion_actual_lbl = "Baja"
        self.congestion_max_nivel = 0
        self.congestion_max_lbl = "Baja"
        self._acum_congestion = 0.0
        self.historial_corridas = []

        x_inicio = self.sidebar_w + 28
        ancho_util = ANCHO - x_inicio - 24

        self.card_plano = pygame.Rect(x_inicio, 106, int(ancho_util * 0.67), ALTO - 128)
        panel_x = self.card_plano.right + 18
        panel_w = ANCHO - panel_x - 24
        self.card_estado = pygame.Rect(panel_x, 106, panel_w, ALTO - 128)

        disp_w = self.card_plano.width - 48
        disp_h = self.card_plano.height - 108
        lado = min(disp_w, disp_h)
        self.plano_rect = pygame.Rect(
            self.card_plano.x + (self.card_plano.width - lado) // 2,
            self.card_plano.y + 78,
            lado,
            lado,
        )

        bx = self.card_estado.x + 18
        bw = self.card_estado.width - 36
        by_base = self.card_estado.bottom - 186

        self.btn_pausar = Boton(
            rect=(bx, by_base, bw, 40),
            texto="||  Pausar",
            fuente=self.fuente_btn,
            color=(15, 23, 42),
            color_hover=(30, 41, 59),
        )
        self.btn_reiniciar = Boton(
            rect=(bx, by_base + 48, bw, 40),
            texto="↻  Reiniciar",
            fuente=self.fuente_btn,
            color=ROJO_OBSTACULO,
            color_hover=(254, 226, 226),
        )
        self.btn_resultados = Boton(
            rect=(bx, by_base + 96, bw, 40),
            texto="Guardar y Ver Resultados",
            fuente=self.fuente_btn,
            color=(22, 101, 52),
            color_hover=(21, 128, 61),
        )

        self.pausada = False
        self.tiempo_transcurrido = 0.0
        self.tiempos_evacuacion = []
        self.agentes = []
        self.nodos_grafo = []
        self.adyacencia = {}
        self.reiniciar_simulacion()

    def reiniciar_simulacion(self):
        self.evacuaciones_por_salida = {}
        self.tiempo_transcurrido = 0.0
        self.congestion_actual_nivel = 0
        self.congestion_actual_lbl = "Baja"
        self.congestion_max_nivel = 0
        self.congestion_max_lbl = "Baja"
        self._acum_congestion = 0.0
        self.tiempos_evacuacion = []
        self.pausada = False
        self.btn_pausar.texto = "||  Pausar"
        self._crear_agentes()

    def refrescar_desde_estado(self):
        self.reiniciar_simulacion()

    def _obtener_hitbox_puerta(self, puerta, margen=0.0):
        """
        Calcula la hitbox de una puerta según su orientación actual.

        La orientación se obtiene de sus dimensiones:
        - w > h: horizontal
        - h > w: vertical

        El margen se aplica sobre el lado más estrecho,
        que representa el grosor del vano de la puerta.
        """

        x = puerta["x"]
        y = puerta["y"]
        w = puerta["w"]
        h = puerta["h"]

        if w >= h:
            # Puerta horizontal:
            # ampliar el grosor vertical.
            return (
                x,
                y - margen,
                w,
                h + margen * 2
            )

        # Puerta vertical:
        # ampliar el grosor horizontal.
        return (
            x - margen,
            y,
            w + margen * 2,
            h
        )

    def _punto_en_obstaculo(self, px, py, margen=0.006):
        for obs in self.estado.obstaculos:
            ox, oy, ow, oh = obs["x"], obs["y"], obs["w"], obs["h"]
            if (ox - margen) <= px <= (ox + ow + margen) and (oy - margen) <= py <= (oy + oh + margen):
                return True
        return False

    
    def _punto_en_puerta_cerrada(self, px, py, margen=0.004):

        for puerta in self.estado.puertas:

            if puerta.get("abierta", True):
                continue

            # Obtener las dimensiones actuales de la puerta.
            x, y, w, h = self._obtener_hitbox_puerta(
                puerta,
                margen
            )

            if (
                x <= px <= x + w
                and y <= py <= y + h
            ):
                return True

        return False

    
    def _en_puerta_abierta_o_salida(self, px, py):
        margen_lateral = 0.002
        margen_cruce = 0.015

        for p in self.estado.puertas:
            if p.get("abierta", True):
                dx, dy, dw, dh = p["x"], p["y"], p["w"], p["h"]

                if dw >= dh:
                    # Puerta horizontal: se cruza verticalmente.
                    dentro_x = (
                        dx - margen_lateral
                        <= px <=
                        dx + dw + margen_lateral
                    )

                    dentro_y = (
                        dy - margen_cruce
                        <= py <=
                        dy + dh + margen_cruce
                    )

                else:
                    # Puerta vertical: se cruza horizontalmente.
                    dentro_x = (
                        dx - margen_cruce
                        <= px <=
                        dx + dw + margen_cruce
                    )

                    dentro_y = (
                        dy - margen_lateral
                        <= py <=
                        dy + dh + margen_lateral
                    )

                if dentro_x and dentro_y:
                    return True

        for s in self.estado.salidas:
            sx, sy, sw, sh = s["x"], s["y"], s["w"], s["h"]

            if (
                sx - 0.02 <= px <= sx + sw + 0.02
                and sy - 0.02 <= py <= sy + sh + 0.02
            ):
                return True

        return False

    def _posicion_valida(self, px, py):
        if self._punto_en_obstaculo(px, py) or self._punto_en_puerta_cerrada(px, py):
            return False
        if self._en_puerta_abierta_o_salida(px, py):
            return True
        margen_borde = 0.012
        for z in self.estado.salas_pasillos:
            zx, zy, zw, zh = z["x"], z["y"], z["w"], z["h"]
            if (zx + margen_borde) <= px <= (zx + zw - margen_borde) and (zy + margen_borde) <= py <= (zy + zh - margen_borde):
                return True
        return False

    

    def _segmento_transitable(self, x0, y0, x1, y1, pasos=8):
        for i in range(1, pasos + 1):
            t = i / pasos
            mx = x0 + (x1 - x0) * t
            my = y0 + (y1 - y0) * t
            if not self._posicion_valida(mx, my):
                return False
        return True

    def _construir_grafo_navegacion(self):
        nodos = []

        for p in self.estado.puertas:
            if not p.get("abierta", True):
                continue
            dx, dy, dw, dh = p["x"], p["y"], p["w"], p["h"]
            cx = dx + dw / 2.0
            cy = dy + dh / 2.0
            offset = 0.048

            candidatos = [(cx, cy)]
            if dw >= dh:
                candidatos.append((cx, cy - offset))
                candidatos.append((cx, cy + offset))
            else:
                candidatos.append((cx - offset, cy))
                candidatos.append((cx + offset, cy))

            for nx, ny in candidatos:
                if 0.02 <= nx <= 0.98 and 0.04 <= ny <= 0.96 and self._posicion_valida(nx, ny):
                    if not any(math.hypot(nx - m["x"], ny - m["y"]) < 0.015 for m in nodos):
                        nodos.append({"x": nx, "y": ny, "es_salida": False})

        for s in self.estado.salidas:
            sx = s["x"] + s["w"] / 2.0
            sy = s["y"] + s["h"] / 2.0
            nodos.append({"x": sx, "y": sy, "es_salida": True})

        ady = {i: [] for i in range(len(nodos))}
        for i in range(len(nodos)):
            x0, y0 = nodos[i]["x"], nodos[i]["y"]
            for j in range(i + 1, len(nodos)):
                x1, y1 = nodos[j]["x"], nodos[j]["y"]
                if self._segmento_transitable(x0, y0, x1, y1, pasos=10):
                    costo = math.hypot(x1 - x0, y1 - y0)
                    ady[i].append((j, costo))
                    ady[j].append((i, costo))

        self.nodos_grafo = nodos
        self.adyacencia = ady

    def _zona_contenedora(self, px, py):
        for idx, z in enumerate(self.estado.salas_pasillos):
            zx, zy, zw, zh = z["x"], z["y"], z["w"], z["h"]
            if (zx - 0.005) <= px <= (zx + zw + 0.005) and (zy - 0.005) <= py <= (zy + zh + 0.005):
                return idx, z
        return None, None

    def _despegar_hacia_centro(self, ag, paso_despegue=0.025):
        _, zona = self._zona_contenedora(ag["x"], ag["y"])
        if not zona:
            return False
        cx = zona["x"] + zona["w"] * 0.5
        cy = zona["y"] + zona["h"] * 0.5
        ang_centro = math.atan2(cy - ag["y"], cx - ag["x"])

        for delta in (0.0, 0.35, -0.35):
            ang = ang_centro + delta
            nx = max(0.02, min(0.98, ag["x"] + math.cos(ang) * paso_despegue))
            ny = max(0.04, min(0.96, ag["y"] + math.sin(ang) * paso_despegue))
            if self._posicion_valida(nx, ny) and self._segmento_transitable(ag["x"], ag["y"], nx, ny, pasos=4):
                ag["x"], ag["y"] = nx, ny
                return True
        return False

    def _heuristica_astar(self, x, y, objetivos):
        return min(
            math.hypot(x - ox, y - oy) / GRID_STEP
            for ox, oy in objetivos
        )


    def _es_posicion_de_salida(self, x, y):
        """
        Comprueba si una posición corresponde
        al área de alguna salida.
        """
        for s in self.estado.salidas:
            sx, sy, sw, sh = s["x"], s["y"], s["w"], s["h"]

            if (
                sx - 0.015 <= x <= sx + sw + 0.015
                and sy - 0.015 <= y <= sy + sh + 0.015
            ):
                return True

        return False


    def _ruta_a_estrella(self, ax, ay):
        """
        Busca una ruta desde la posición actual
        hasta una de las salidas utilizando A*.
        """

        if not self.estado.salidas:
            return []

        paso = GRID_STEP

        filas = int(1 / paso)
        columnas = int(1 / paso)

        # Centros de las salidas.
        objetivos = [
            (
                s["x"] + s["w"] / 2,
                s["y"] + s["h"] / 2
            )
            for s in self.estado.salidas
        ]

        # Caché para no comprobar varias veces la misma celda.
        cache_validez = {}

        def posicion_celda(fila, columna):
            x = (columna + 0.5) * paso
            y = (fila + 0.5) * paso
            return x, y

        def celda_valida(fila, columna):
            if not (0 <= fila < filas and 0 <= columna < columnas):
                return False

            clave = (fila, columna)

            if clave not in cache_validez:
                x, y = posicion_celda(fila, columna)
                cache_validez[clave] = self._posicion_valida(x, y)

            return cache_validez[clave]

        # -------------------------------------------------
        # 1. Encontrar una celda inicial cercana y accesible
        # -------------------------------------------------

        fila_inicio = int(ay / paso)
        columna_inicio = int(ax / paso)

        candidatos_inicio = []

        radio_busqueda = 6

        for df in range(-radio_busqueda, radio_busqueda + 1):
            for dc in range(-radio_busqueda, radio_busqueda + 1):

                fila = fila_inicio + df
                columna = columna_inicio + dc

                if not celda_valida(fila, columna):
                    continue

                x, y = posicion_celda(fila, columna)

                # No conectar con celdas separadas por paredes
                # u obstáculos.
                if self._segmento_transitable(
                    ax, ay, x, y, pasos=6
                ):
                    distancia = math.hypot(x - ax, y - ay)

                    candidatos_inicio.append(
                        (distancia, fila, columna)
                    )

        if not candidatos_inicio:
            return []

        candidatos_inicio.sort()

        _, fila_inicio, columna_inicio = candidatos_inicio[0]

        inicio = (fila_inicio, columna_inicio)

        # -------------------------------------------------
        # 2. Preparar A*
        # -------------------------------------------------

        abiertos = []

        costo_g = {inicio: 0.0}
        padres = {}

        x_inicio, y_inicio = posicion_celda(
            fila_inicio, columna_inicio
        )

        h_inicio = self._heuristica_astar(
            x_inicio, y_inicio, objetivos
        )

        heapq.heappush(
            abiertos,
            (h_inicio, 0.0, inicio)
        )

        cerrados = set()
        objetivo_encontrado = None

        # -------------------------------------------------
        # 3. Búsqueda A*
        # -------------------------------------------------

        while abiertos:

            _, costo_actual, actual = heapq.heappop(abiertos)

            if actual in cerrados:
                continue

            cerrados.add(actual)

            fila, columna = actual

            x_actual, y_actual = posicion_celda(
                fila, columna
            )

            # ¿Llegamos a una salida?
            if self._es_posicion_de_salida(
                x_actual, y_actual
            ):
                objetivo_encontrado = actual
                break

            # Explorar las ocho direcciones.
            for df, dc, costo_movimiento in MOVIMIENTOS_ASTAR:

                nueva_fila = fila + df
                nueva_columna = columna + dc

                vecino = (nueva_fila, nueva_columna)

                if vecino in cerrados:
                    continue

                if not celda_valida(
                    nueva_fila, nueva_columna
                ):
                    continue

                x_nuevo, y_nuevo = posicion_celda(
                    nueva_fila, nueva_columna
                )

                # Evitar atravesar paredes u obstáculos
                # durante el movimiento entre dos celdas.
                if not self._segmento_transitable(
                    x_actual,
                    y_actual,
                    x_nuevo,
                    y_nuevo,
                    pasos=4
                ):
                    continue

                # Evitar cortar esquinas en movimientos diagonales.
                if df != 0 and dc != 0:

                    if not celda_valida(
                        fila + df, columna
                    ):
                        continue

                    if not celda_valida(
                        fila, columna + dc
                    ):
                        continue

                nuevo_costo = (
                    costo_actual + costo_movimiento
                )

                if nuevo_costo < costo_g.get(
                    vecino, float("inf")
                ):

                    costo_g[vecino] = nuevo_costo
                    padres[vecino] = actual

                    h = self._heuristica_astar(
                        x_nuevo, y_nuevo, objetivos
                    )

                    f = nuevo_costo + h

                    heapq.heappush(
                        abiertos,
                        (f, nuevo_costo, vecino)
                    )

        # -------------------------------------------------
        # 4. Si no se encontró salida, no inventar una ruta
        # -------------------------------------------------

        if objetivo_encontrado is None:
            return []

        # -------------------------------------------------
        # 5. Reconstruir el camino
        # -------------------------------------------------

        camino = []
        actual = objetivo_encontrado

        while actual != inicio:
            fila, columna = actual

            x, y = posicion_celda(fila, columna)

            camino.append((x, y))

            actual = padres.get(actual)

            if actual is None:
                return []

        camino.reverse()

        return camino
    
    def _crear_agentes(self):
        rng = random.Random(42)
        elementos = self.estado.salas_pasillos
        total = max(1, self.estado.cantidad_personas)
        self.agentes = []

        if not elementos:
            return

        if self.estado.distribucion_inicial == "Uniforme en planta":
            areas = [max(1e-6, z["w"] * z["h"]) for z in elementos]
            area_total = sum(areas)
            conteos = [int(total * (a / area_total)) for a in areas]
            restante = total - sum(conteos)
            for i in range(restante):
                conteos[i % len(conteos)] += 1

            idx_agente = 0
            for zona, cantidad in zip(elementos, conteos):
                if cantidad <= 0:
                    continue
                cols = max(1, int(round(math.sqrt(cantidad * (zona["w"] / max(zona["h"], 1e-6))))))
                rows = max(1, math.ceil(cantidad / cols))
                colocados = 0

                for r in range(rows):
                    for c in range(cols):
                        if colocados >= cantidad or idx_agente >= total:
                            break
                        fx = max(0.10, min(0.90, (c + 0.5) / cols + rng.uniform(-0.12, 0.12) / cols))
                        fy = max(0.14, min(0.86, (r + 0.5) / rows + rng.uniform(-0.12, 0.12) / rows))
                        px = zona["x"] + fx * zona["w"]
                        py = zona["y"] + fy * zona["h"]

                        if self._punto_en_obstaculo(px, py):
                            for _ in range(15):
                                tx = zona["x"] + rng.uniform(0.10, 0.90) * zona["w"]
                                ty = zona["y"] + rng.uniform(0.14, 0.86) * zona["h"]
                                if not self._punto_en_obstaculo(tx, ty):
                                    px, py = tx, ty
                                    break

                        vel_m_s = max(
                            0.3,
                            self.estado.velocidad_base
                            + rng.uniform(-self.estado.variacion_velocidad, self.estado.variacion_velocidad),
                        )
                        tiempo_reaccion = round(rng.uniform(0.5, 3.0), 2)
                        self.agentes.append(
                            {
                                "id": i + 1,
                                "x": px,
                                "y": py,
                                "vel": vel_m_s / 20.0,
                                "tiempo_reaccion": tiempo_reaccion,
                                "evacuado": False,
                                "sesgo": rng.choice([-1.0, 1.0]) * rng.uniform(0.01, 0.03),
                                "ruta": [],
                                "recalculos": 0,
                                "atascado_ticks": 0,
                            }
                        )
                        idx_agente += 1
                        colocados += 1
            return

        if self.estado.distribucion_inicial == "Concentrada en salas":
            candidatos = [z for z in elementos if z.get("tipo") == "sala"] or elementos
        else:
            candidatos = elementos

        for i in range(total):
            px, py = 0.5, 0.5
            for _ in range(35):
                z = rng.choice(candidatos)
                tx = z["x"] + rng.uniform(0.10, 0.90) * z["w"]
                ty = z["y"] + rng.uniform(0.14, 0.86) * z["h"]
                if not self._punto_en_obstaculo(tx, ty):
                    px, py = tx, ty
                    break

            vel_m_s = max(
                0.3,
                self.estado.velocidad_base
                + rng.uniform(-self.estado.variacion_velocidad, self.estado.variacion_velocidad),
            )
            tiempo_reaccion = round(rng.uniform(0.5, 3.0), 2)
            self.agentes.append(
                            {
                                "id": i + 1,
                                "x": px,
                                "y": py,
                                "vel": vel_m_s / 20.0,
                                "tiempo_reaccion": tiempo_reaccion,
                                "evacuado": False,
                                "sesgo": rng.choice([-1.0, 1.0]) * rng.uniform(0.01, 0.03),
                                "ruta": [],
                                "recalculos": 0,
                                "atascado_ticks": 0,
                            }
            )


    def _agente_llego_a_salida(self, ag):
        margen = 0.020
        for s in self.estado.salidas:
            sx, sy, sw, sh = s["x"], s["y"], s["w"], s["h"]
            if (sx - margen) <= ag["x"] <= (sx + sw + margen) and (sy - margen) <= ag["y"] <= (sy + sh + margen):
                return True
        return False

    def _intentar_mover(self, ag, angulo, paso):
        nx = max(0.02, min(0.98, ag["x"] + math.cos(angulo) * paso))
        ny = max(0.04, min(0.96, ag["y"] + math.sin(angulo) * paso))

        if self._posicion_valida(nx, ny) and self._segmento_transitable(ag["x"], ag["y"], nx, ny, pasos=4):
            ag["x"], ag["y"] = nx, ny
            return True

        return False

    def _separacion_suave(self, ag, pendientes, radio_min=0.012, fuerza=0.0025):
        rep_x = 0.0
        rep_y = 0.0
        for otro in pendientes:
            if otro is ag:
                continue
            dx = ag["x"] - otro["x"]
            dy = ag["y"] - otro["y"]
            d = math.hypot(dx, dy)
            if 1e-5 < d < radio_min:
                peso = (radio_min - d) / radio_min
                rep_x += (dx / d) * peso
                rep_y += (dy / d) * peso

        if abs(rep_x) > 1e-6 or abs(rep_y) > 1e-6:
            norm = max(1e-5, math.hypot(rep_x, rep_y))
            sx = max(0.02, min(0.98, ag["x"] + (rep_x / norm) * fuerza))
            sy = max(0.04, min(0.96, ag["y"] + (rep_y / norm) * fuerza))
            if self._posicion_valida(sx, sy) and self._segmento_transitable(ag["x"], ag["y"], sx, sy, pasos=2):
                ag["x"], ag["y"] = sx, sy

    def manejar_evento(self, evento):
        destino = self.sidebar.manejar_evento(evento)
        if destino:
            return destino

        if self.btn_pausar.manejar_evento(evento):
            self.pausada = not self.pausada
            self.btn_pausar.texto = "▶  Reanudar" if self.pausada else "||  Pausar"
            return None

        if self.btn_reiniciar.manejar_evento(evento):
            self.reiniciar_simulacion()
            return None

        if self.btn_resultados.manejar_evento(evento):
            self.registrar_corrida_si_aplica()
            return "resultados"

        return None

    def actualizar(self, dt):
        if self.pausada or not self.agentes:
            return

        pendientes = [a for a in self.agentes if not a["evacuado"]]
        if not pendientes:
            return

        dt_seg = min(dt, 0.05)
        self.tiempo_transcurrido += dt_seg

        self._acum_congestion += dt_seg
        
        if self._acum_congestion >= 0.15:
            self._acum_congestion = 0.0
            nivel_c, lbl_c = self._evaluar_congestion_vecindad(pendientes)
            self.congestion_actual_nivel = nivel_c
            self.congestion_actual_lbl = lbl_c
            self._actualizar_congestion_maxima(nivel_c, lbl_c)
       
        rutas_calculadas_frame = 0
        limite_rutas_frame = 8
        for ag in pendientes:
            if self._agente_llego_a_salida(ag):
                self._registrar_evacuacion(ag)
                continue

            if self.tiempo_transcurrido < ag.get("tiempo_reaccion", 0.0):
                continue

            if not ag.get("ruta"):

                # Esperar si anteriormente no se encontró una ruta.
                espera = ag.get("reintento_ruta", 0)

                if espera > 0:
                    ag["reintento_ruta"] = max(
                        0, espera - dt_seg
                    )
                    continue
                
                if rutas_calculadas_frame >= limite_rutas_frame:
                    continue
                # Buscar una ruta nueva con A*.
                ag["ruta"] = self._ruta_a_estrella(
                    ag["x"], ag["y"]
                )
                rutas_calculadas_frame += 1
                ag["recalculos"] = (
                    ag.get("recalculos", 0) + 1
                )

                if not ag["ruta"]:
                    ag["reintento_ruta"] = 0.5
                    continue

            wx, wy = ag["ruta"][0]
            while ag["ruta"] and math.hypot(
                wx - ag["x"], wy - ag["y"]
            ) < GRID_STEP * 0.35:
                ag["ruta"].pop(0)
                if ag["ruta"]:
                    wx, wy = ag["ruta"][0]

            if not ag["ruta"]:

                if self._agente_llego_a_salida(ag):
                    self._registrar_evacuacion(ag)

                else:
                    ag["ruta"] = self._ruta_a_estrella(
                        ag["x"], ag["y"]
                    )

                    if not ag["ruta"]:
                        ag["reintento_ruta"] = 0.5

                continue

            dx = wx - ag["x"]
            dy = wy - ag["y"]
            dist = math.hypot(dx, dy)
            if dist < 1e-5:
                ag["ruta"].pop(0)
                continue

            ang_base = math.atan2(dy, dx)
            sesgo = ag.get("sesgo", 0.0) if len(ag["ruta"]) == 1 else 0.0
            paso = min(
                ag["vel"] * dt_seg,
                dist
            )

            movido = False
            for delta in (0.0, 0.2, -0.2, 0.4, -0.4):
                if self._intentar_mover(ag, ang_base + delta, paso):
                    movido = True
                    break

            if movido:
                ag["atascado_ticks"] = 0
                if len(ag.get("ruta", [])) > 1:
                    self._separacion_suave(ag, pendientes, radio_min=0.009, fuerza=0.0006)
            else:
                ag["atascado_ticks"] = ag.get("atascado_ticks", 0) + 1
                if ag["atascado_ticks"] >= 10:
                    self._despegar_hacia_centro(ag, paso_despegue=0.025)
                    ag["ruta"] = self._ruta_a_estrella(ag["x"], ag["y"])
                    ag["recalculos"] = ag.get("recalculos", 0) + 1
                    ag["atascado_ticks"] = 0
                    if not ag["ruta"]:
                        ag["reintento_ruta"] = 0.5

            if self._agente_llego_a_salida(ag):
                #self.registrar_corrida_si_aplica()
                self._registrar_evacuacion(ag)

    def _formatear_tiempo(self, segundos):
        total_seg = max(0, int(segundos))
        mins = total_seg // 60
        segs = total_seg % 60
        return f"00:{mins:02d}:{segs:02d}"

    def _dibujar_encabezado(self, superficie):
        x_inicio = self.sidebar_w + 28
        superficie.blit(self.fuente_h1.render("Simulación en ejecución", True, TEXTO_OSCURO), (x_inicio, 20))
        superficie.blit(
            self.fuente_sub.render(
                "Observa el desplazamiento de los ocupantes hacia las salidas.", True, TEXTO_SECUNDARIO
            ),
            (x_inicio, 56),
        )

        badge_rect = pygame.Rect(ANCHO - 188, 24, 164, 38)
        pygame.draw.circle(superficie, CIRCULO_SUAVE, (badge_rect.x + 19, badge_rect.centery), 17)
        u_txt = self.fuente_bold.render("U", True, AZUL_TEXTO)
        superficie.blit(u_txt, u_txt.get_rect(center=(badge_rect.x + 19, badge_rect.centery)))
        superficie.blit(
            self.fuente_label.render("Equipo de proyecto", True, TEXTO_OSCURO),
            (badge_rect.x + 44, badge_rect.centery - 8),
        )

    def _dibujar_plano(self, superficie):
        pygame.draw.rect(superficie, BLANCO, self.card_plano, border_radius=12)
        pygame.draw.rect(superficie, BORDE_SUAVE, self.card_plano, width=1, border_radius=12)

        superficie.blit(
            self.fuente_sec.render("Plano de evacuación", True, TEXTO_OSCURO),
            (self.card_plano.x + 24, self.card_plano.y + 20),
        )
        sub_txt = (
            "Edificio de una planta · Escenario editado"
            if self.estado.es_editado
            else "Edificio de una planta · Escenario base"
        )
        superficie.blit(
            self.fuente_nota.render(sub_txt, True, TEXTO_MUTED),
            (self.card_plano.x + 24, self.card_plano.y + 46),
        )

        pygame.draw.rect(superficie, FONDO_APP, self.plano_rect, border_radius=10)
        pygame.draw.rect(superficie, BORDE_SUAVE, self.plano_rect, width=1, border_radius=10)

        px, py, pw, ph = self.plano_rect.x, self.plano_rect.y, self.plano_rect.width, self.plano_rect.height
        
        for z in self.estado.salas_pasillos:
            rz = pygame.Rect(
                int(px + z["x"] * pw),
                int(py + z["y"] * ph),
                int(z["w"] * pw),
                int(z["h"] * ph),
            )
            relleno = COLOR_PASILLO if z.get("tipo") == "pasillo" else BLANCO
            pygame.draw.rect(superficie, relleno, rz, border_radius=4)
            pygame.draw.rect(superficie, BORDE_PLANO, rz, width=2, border_radius=4)

        pad = 4
        for p in self.estado.puertas:
            rp = pygame.Rect(
                round(px + p["x"] * pw) - pad,
                round(py + p["y"] * ph) - pad,
                max(10, round(p["w"] * pw)) + pad * 2,
                max(8, round(p["h"] * ph)) + pad * 2,
            )

            abierta = p.get("abierta", True)
            relleno = (
                COLOR_PUERTA_ABIERTA_RELLENO
                if abierta
                else COLOR_PUERTA_CERRADA_RELLENO
            )

            pygame.draw.rect(superficie, relleno, rp, border_radius=2)
            pygame.draw.rect(superficie, COLOR_PUERTA_ABIERTA_BORDE, rp, width=2, border_radius=2)

        

        for o in self.estado.obstaculos:
            ro = pygame.Rect(
                int(px + o["x"] * pw),
                int(py + o["y"] * ph),
                max(6, int(o["w"] * pw)),
                max(6, int(o["h"] * ph)),
            )
            pygame.draw.rect(superficie, (254, 202, 202), ro, border_radius=3)
            pygame.draw.rect(superficie, ROJO_OBSTACULO, ro, width=1, border_radius=3)

        for s in self.estado.salidas:
            rs = pygame.Rect(
                int(px + s["x"] * pw),
                int(py + s["y"] * ph),
                max(6, int(s["w"] * pw)),
                max(6, int(s["h"] * ph)),
            )
            pygame.draw.rect(superficie, VERDE_SALIDA, rs, border_radius=2)
            lbl = self.fuente_nota.render(s.get("label", "SALIDA"), True, VERDE_SALIDA)
            superficie.blit(lbl, (rs.x, rs.bottom + 4))

        for ag in self.agentes:
            if not ag["evacuado"]:
                ax = int(px + ag["x"] * pw)
                ay = int(py + ag["y"] * ph)
                pygame.draw.circle(superficie, AZUL_BOTON, (ax, ay), 4)

    def _dibujar_panel_estado(self, superficie):
        pygame.draw.rect(superficie, BLANCO, self.card_estado, border_radius=12)
        pygame.draw.rect(superficie, BORDE_SUAVE, self.card_estado, width=1, border_radius=12)

        x = self.card_estado.x + 18
        w = self.card_estado.width - 36
        y = self.card_estado.y + 18

        superficie.blit(self.fuente_sec.render("Estado de simulación", True, TEXTO_OSCURO), (x, y))

        box_t = pygame.Rect(x, y + 36, w, 72)
        completada = len(self.agentes) > 0 and all(a["evacuado"] for a in self.agentes)
        estado_badge = "COMPLETADA" if completada else ("PAUSADA" if self.pausada else "EN PROGRESO")
        color_badge = (22, 101, 52) if completada else (217, 119, 6 if self.pausada else 22)
        fondo_t = (240, 253, 244)

        pygame.draw.rect(superficie, fondo_t, box_t, border_radius=8)
        superficie.blit(self.fuente_nota.render(estado_badge, True, color_badge), (box_t.x + 14, box_t.y + 10))
        superficie.blit(
            self.fuente_reloj.render(self._formatear_tiempo(self.tiempo_transcurrido), True, TEXTO_OSCURO),
            (box_t.x + 14, box_t.y + 30),
        )

        total = len(self.agentes)
        evacuadas = sum(1 for a in self.agentes if a["evacuado"])
        pendientes = total - evacuadas

        y_m = box_t.bottom + 18
        superficie.blit(self.fuente_label.render("Personas evacuadas", True, TEXTO_MUTED), (x, y_m))
        ev_txt = self.fuente_bold.render(f"{evacuadas} / {total}", True, (22, 101, 52))
        superficie.blit(ev_txt, (x + w - ev_txt.get_width(), y_m))

        barra_bg = pygame.Rect(x, y_m + 24, w, 6)
        pygame.draw.rect(superficie, BORDE_SUAVE, barra_bg, border_radius=3)
        if total > 0 and evacuadas > 0:
            barra_fg = pygame.Rect(x, y_m + 24, int(w * (evacuadas / total)), 6)
            pygame.draw.rect(superficie, (22, 163, 74), barra_fg, border_radius=3)

        y_p = y_m + 42
        superficie.blit(self.fuente_label.render("Personas pendientes", True, TEXTO_MUTED), (x, y_p))
        p_txt = self.fuente_bold.render(str(pendientes), True, TEXTO_OSCURO)
        superficie.blit(p_txt, (x + w - p_txt.get_width(), y_p))

        y_tp = y_p + 34
        prom = sum(self.tiempos_evacuacion) / len(self.tiempos_evacuacion) if self.tiempos_evacuacion else 0.0
        superficie.blit(self.fuente_label.render("Tiempo promedio", True, TEXTO_MUTED), (x, y_tp))
        tp_txt = self.fuente_bold.render(self._formatear_tiempo(prom), True, TEXTO_OSCURO)
        superficie.blit(tp_txt, (x + w - tp_txt.get_width(), y_tp))

        y_c = y_tp + 34
        y_c = y_tp + 34
        cong_lbl = self.congestion_actual_lbl
        cong_col = (
            ROJO_OBSTACULO
            if cong_lbl == "Alta"
            else (COLOR_PUERTA_ABIERTA_BORDE if cong_lbl == "Moderada" else (22, 101, 52))
        )
        superficie.blit(self.fuente_label.render("Congestión", True, TEXTO_MUTED), (x, y_c))
        c_txt = self.fuente_bold.render(cong_lbl, True, cong_col)
        superficie.blit(c_txt, (x + w - c_txt.get_width(), y_c))

        self.btn_pausar.dibujar(superficie)
        self.btn_reiniciar.dibujar(superficie)
        self.btn_resultados.dibujar(superficie)

        ley_y = self.card_estado.bottom - 38
        pygame.draw.circle(superficie, AZUL_BOTON, (x + 5, ley_y + 6), 4)
        superficie.blit(self.fuente_nota.render("Personas", True, TEXTO_MUTED), (x + 15, ley_y))

        pygame.draw.rect(superficie, VERDE_SALIDA, (x + 76, ley_y + 2, 8, 8), border_radius=2)
        superficie.blit(self.fuente_nota.render("Salidas", True, TEXTO_MUTED), (x + 90, ley_y))

        pygame.draw.rect(superficie, ROJO_OBSTACULO, (x + 140, ley_y + 2, 8, 8), border_radius=2)
        superficie.blit(self.fuente_nota.render("Obstáculos", True, TEXTO_MUTED), (x + 154, ley_y))

    def dibujar(self, superficie):
        superficie.fill(FONDO_APP)
        self.sidebar.dibujar(superficie, "simulacion")
        self._dibujar_encabezado(superficie)
        self._dibujar_plano(superficie)
        self._dibujar_panel_estado(superficie)


    def _registrar_evacuacion(self, ag):
        if ag.get("evacuado"):
            return
        ag["evacuado"] = True
        self.tiempos_evacuacion.append(self.tiempo_transcurrido)

        salida_lbl = "Salida"
        for idx, s in enumerate(self.estado.salidas):
            sx, sy, sw, sh = s["x"], s["y"], s["w"], s["h"]
            if (sx - 0.02) <= ag["x"] <= (sx + sw + 0.02) and (sy - 0.02) <= ag["y"] <= (sy + sh + 0.02):
                salida_lbl = s.get("label", f"Salida {idx + 1}").title()
                break
        self.evacuaciones_por_salida[salida_lbl] = self.evacuaciones_por_salida.get(salida_lbl, 0) + 1

    def _actualizar_congestion_maxima(self, nivel, lbl):
        if nivel > self.congestion_max_nivel:
            self.congestion_max_nivel = nivel
            self.congestion_max_lbl = lbl

    def obtener_snapshot_actual(self, etiqueta=None):
        total = len(self.agentes)
        evacuados = sum(1 for a in self.agentes if a.get("evacuado"))
        pendientes = max(0, total - evacuados)
        tiempos = sorted(float(t) for t in self.tiempos_evacuacion)
        prom = (sum(tiempos) / len(tiempos)) if tiempos else 0.0
        completada = total > 0 and pendientes == 0

        if not etiqueta:
            nro = len(self.historial_corridas) + 1
            etiqueta = f"Escenario {chr(64 + nro)}" if nro <= 26 else f"Escenario #{nro}"

        return {
            "nombre": etiqueta,
            "subtitulo": (
                f"{len(self.estado.salidas)} salidas · {total} personas · "
                f"{self.estado.velocidad_base:.1f} m/s"
            ),
            "estado_txt": "Simulación completada" if completada else "En progreso / parcial",
            "completada": completada,
            "tiempo_total": float(self.tiempo_transcurrido),
            "tiempo_promedio": float(prom),
            "evacuados": evacuados,
            "total": total,
            "congestion_lbl": getattr(self, "congestion_max_lbl", "Baja"),
            "congestion_nivel": getattr(self, "congestion_max_nivel", 0),
        }

    def registrar_corrida_si_aplica(self):
        if not self.agentes or self.tiempo_transcurrido <= 0.05:
            return
        snap = self.obtener_snapshot_actual()
        if not self.historial_corridas:
            self.historial_corridas.append(snap)
            return
        ultimo = self.historial_corridas[-1]
        # Actualiza el último si sigue siendo la misma corrida, o agrega uno nuevo si cambió el total/reinició
        if (
            ultimo["total"] == snap["total"]
            and snap["tiempo_total"] >= ultimo["tiempo_total"]
            and snap["evacuados"] >= ultimo["evacuados"]
            and not (ultimo["completada"] and snap["tiempo_total"] < ultimo["tiempo_total"])
        ):
            snap["nombre"] = ultimo["nombre"]
            self.historial_corridas[-1] = snap
        else:
            self.historial_corridas.append(snap)

    def _evaluar_congestion_vecindad(self, pendientes, radio=0.045):
        n_activos = len(pendientes)
        total_base = max(1, len(self.agentes))
        if n_activos <= 1:
            return 0, "Baja"

        radio_sq = radio * radio
        max_vecinos = 0

        for i in range(n_activos):
            ax, ay = pendientes[i]["x"], pendientes[i]["y"]
            vecinos = 0
            for j in range(n_activos):
                if i == j:
                    continue
                dx = ax - pendientes[j]["x"]
                dy = ay - pendientes[j]["y"]
                if (dx * dx + dy * dy) <= radio_sq:
                    vecinos += 1
            if vecinos > max_vecinos:
                max_vecinos = vecinos

        # Escala suave para 20-50 personas y poblaciones mayores
        umbral_mod = max(3, int(round(2.5 + total_base * 0.03)))
        umbral_alta = max(umbral_mod + 3, int(round(5.0 + total_base * 0.06)))

        if max_vecinos >= umbral_alta:
            return 2, "Alta"
        if max_vecinos >= umbral_mod:
            return 1, "Moderada"
        return 0, "Baja"