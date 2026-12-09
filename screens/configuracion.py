# screens/configuracion.py
import random
import math
from ui import BarraLateral
import pygame
from config import (
    ALTO,
    ANCHO,
    AZUL_BOTON,
    AZUL_BOTON_HOVER,
    AZUL_ITEM_ACTIVO,
    AZUL_SIDEBAR,
    AZUL_TEXTO,
    BANNER_AZUL,
    BLANCO,
    BORDE_PLANO,
    BORDE_SUAVE,
    CIRCULO_SUAVE,
    FONDO_APP,
    NARANJA_PUERTA,
    ROJO_OBSTACULO,
    TEXTO_MUTED,
    TEXTO_OSCURO,
    TEXTO_SECUNDARIO,
    VERDE_SALIDA,
)
from estado_simulacion import ConfiguracionEscenario
from ui import Boton, cargar_fuente


class PantallaConfiguracion:
    DISTRIBUCIONES = [
        "Distribución aleatoria",
        "Concentrada en salas",
        "Uniforme en planta",
    ]

    def __init__(self, estado: ConfiguracionEscenario | None = None):
        self.estado = estado if estado is not None else ConfiguracionEscenario()
        self._semilla_preview = 42
        self._puntos_preview = []
        self._regenerar_puntos_preview()

        self.fuente_brand = cargar_fuente(18, bold=True)
        self.fuente_brand_sub = cargar_fuente(10, bold=True)
        self.fuente_nav = cargar_fuente(14, bold=True)
        self.fuente_h1 = cargar_fuente(28, bold=True)
        self.fuente_sub = cargar_fuente(14)
        self.fuente_sec = cargar_fuente(18, bold=True)
        self.fuente_label = cargar_fuente(14, bold=True)
        self.fuente_valor = cargar_fuente(15)
        self.fuente_ayuda = cargar_fuente(12)
        self.fuente_btn = cargar_fuente(14, bold=True)
        self.fuente_mini = cargar_fuente(11)
        self.fuente_footer = cargar_fuente(11)

        self.campo_activo = None  # None | "personas" | "velocidad"
        self.texto_edicion = ""

        self.sidebar = BarraLateral(ancho=240, incluir_informacion=False)  
        self.sidebar_w = self.sidebar.ancho

        self.sidebar_w = 240
        self.items_nav = [
            ("Inicio", "inicio", "home"),
            ("Configuración", "configuracion", "gear"),
            ("Simulación", "simulacion", "play"),
            ("Resultados", "resultados", "list"),
            ("Comparar escenarios", "comparacion", "compare"),
        ]
        self.rects_nav = []
        y_nav = 148
        for label, clave, icono in self.items_nav:
            self.rects_nav.append(
                (pygame.Rect(16, y_nav, self.sidebar_w - 32, 42), label, clave, icono)
            )
            y_nav += 52

        x_main = self.sidebar_w + 36
        w_main = ANCHO - x_main - 36
        gap_cols = 28
        w_izq = int((w_main - gap_cols) * 0.64)
        w_der = w_main - gap_cols - w_izq

        self.card_izq = pygame.Rect(x_main, 102, w_izq, ALTO - 126)
        self.card_der = pygame.Rect(x_main + w_izq + gap_cols, 102, w_der, ALTO - 126)

        # Campos interactivos en columna izquierda
        col1_x = self.card_izq.x + 28
        col2_x = self.card_izq.x + (w_izq // 2) + 10
        campo_w = (w_izq // 2) - 42
        campo_h = 44

        self.rect_personas = pygame.Rect(col1_x, 226, campo_w, campo_h)
        self.btn_personas_menos = pygame.Rect(self.rect_personas.right - 64, self.rect_personas.y + 8, 28, 28)
        self.btn_personas_mas = pygame.Rect(self.rect_personas.right - 34, self.rect_personas.y + 8, 28, 28)

        self.rect_salidas = pygame.Rect(col2_x, 226, campo_w, campo_h)

        self.rect_velocidad = pygame.Rect(col1_x, 342, campo_w, campo_h)
        self.btn_vel_menos = pygame.Rect(self.rect_velocidad.right - 64, self.rect_velocidad.y + 8, 28, 28)
        self.btn_vel_mas = pygame.Rect(self.rect_velocidad.right - 34, self.rect_velocidad.y + 8, 28, 28)

        self.rect_variacion = pygame.Rect(col2_x, 342, campo_w, campo_h)
        self.slider_track = pygame.Rect(col2_x, 412, campo_w, 6)
        self.arrastrando_slider = False

        self.rect_distribucion = pygame.Rect(col1_x, 458, campo_w, campo_h)

        # Botón "Abrir editor de escenario"
        self.btn_editor = Boton(
            rect=(col1_x, self.card_izq.bottom - 72, 240, 44),
            texto="Abrir editor de escenario",
            fuente=self.fuente_btn,
            color=AZUL_BOTON,
            color_hover=AZUL_BOTON_HOVER,
        )

        # Plano de vista previa en columna derecha
        plano_w = w_der - 56
        plano_h = int(plano_w * 1.12)
        self.plano_rect = pygame.Rect(self.card_der.x + 28, self.card_der.y + 82, plano_w, plano_h)

        # Botón "Iniciar simulación"
        self.btn_iniciar = Boton(
            rect=(self.card_der.x + 28, self.card_der.bottom - 86, w_der - 56, 46),
            texto="Iniciar simulación",
            fuente=self.fuente_btn,
            color=AZUL_BOTON,
            color_hover=AZUL_BOTON_HOVER,
        )

    
    # puntos obstaculos

    def _punto_en_obstaculo(self, px, py, margen=0.012):
        for obs in self.estado.obstaculos:
            ox, oy, ow, oh = obs["x"], obs["y"], obs["w"], obs["h"]
            if (ox - margen) <= px <= (ox + ow + margen) and (oy - margen) <= py <= (oy + oh + margen):
                return True
        return False
    #VALIDAR LOS PUNTOS
    def _punto_en_zona_valida(self, px, py, margen=0.015):
        for z in self.estado.salas_pasillos:
            zx, zy, zw, zh = z["x"], z["y"], z["w"], z["h"]
            if (zx + margen) <= px <= (zx + zw - margen) and (zy + margen) <= py <= (zy + zh - margen):
                return True
        return False

    def _filtrar_puntos_validos(self, puntos):
        return [
            (px, py)
            for px, py in puntos
            if self._punto_en_zona_valida(px, py) and not self._punto_en_obstaculo(px, py)
        ]

    
    # generar los puntos segun distribucion elegida
    def _regenerar_puntos_preview(self):
        rng = random.Random(self._semilla_preview)
        puntos = []
        elementos = self.estado.salas_pasillos
        n_dibujar = min(self.estado.cantidad_personas, 500)

        if not elementos or n_dibujar <= 0:
            self._puntos_preview = []
            return

        zonas = [(z["x"], z["y"], z["w"], z["h"]) for z in elementos]

        if self.estado.distribucion_inicial == "Uniforme en planta":
            areas = [max(1e-6, zw * zh) for _, _, zw, zh in zonas]
            area_total = sum(areas)

            conteos = [int(n_dibujar * (a / area_total)) for a in areas]
            restante = n_dibujar - sum(conteos)
            for i in range(restante):
                conteos[i % len(conteos)] += 1

            for (zx, zy, zw, zh), cantidad in zip(zonas, conteos):
                if cantidad <= 0:
                    continue
                cols = max(1, int(round(math.sqrt(cantidad * (zw / max(zh, 1e-6))))))
                rows = max(1, math.ceil(cantidad / cols))

                colocados = 0
                for r in range(rows):
                    for c in range(cols):
                        if colocados >= cantidad:
                            break
                        fx = (c + 0.5) / cols + rng.uniform(-0.25, 0.25) / cols
                        fy = (r + 0.5) / rows + rng.uniform(-0.25, 0.25) / rows
                        fx = max(0.05, min(0.95, fx))
                        fy = max(0.10, min(0.90, fy))

                        px = zx + fx * zw
                        py = zy + fy * zh
                        if self._punto_en_zona_valida(px, py) and not self._punto_en_obstaculo(px, py):
                            puntos.append((px, py))
                        colocados += 1

            self._puntos_preview = self._filtrar_puntos_validos(puntos)[:n_dibujar]
            return

        if self.estado.distribucion_inicial == "Concentrada en salas":
            salas = [
                (z["x"], z["y"], z["w"], z["h"])
                for z in elementos
                if z.get("tipo") == "sala"
            ]
            zonas_candidatas = salas or zonas
        else:
            zonas_candidatas = zonas

        # Si no encontró hueco tras varios intentos, se omite
        max_intentos_por_punto = 30
        for _ in range(n_dibujar):
            for _ in range(max_intentos_por_punto):
                zx, zy, zw, zh = rng.choice(zonas_candidatas)
                px = zx + rng.uniform(0.03, 0.97) * zw
                py = zy + rng.uniform(0.08, 0.92) * zh
                if self._punto_en_zona_valida(px, py) and not self._punto_en_obstaculo(px, py):
                    puntos.append((px, py))
                    break

        self._puntos_preview = self._filtrar_puntos_validos(puntos)[:n_dibujar]

    def refrescar_desde_estado(self):
        if getattr(self.estado, "es_editado", False):
            self._semilla_preview += 1
        self._regenerar_puntos_preview()

    def _actualizar_variacion_desde_x(self, mouse_x):
        rel = (mouse_x - self.slider_track.x) / max(1, self.slider_track.width)
        rel = max(0.0, min(1.0, rel))
        # Rango de variación de 0.0 a 1.0 m/s en pasos de 0.1
        self.estado.variacion_velocidad = round(rel * 1.0, 1)

    def manejar_evento(self, evento):
        destino_nav = self.sidebar.manejar_evento(evento)
        if destino_nav:
            self._confirmar_edicion_activa()
            return destino_nav

        if self.btn_editor.manejar_evento(evento):
            self._confirmar_edicion_activa()
            return "escenario"

        if self.btn_iniciar.manejar_evento(evento):
            self._confirmar_edicion_activa()
            return "simulacion"

        if evento.type == pygame.KEYDOWN and self.campo_activo is not None:
            if evento.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                self._confirmar_edicion_activa()
                return None
            if evento.key == pygame.K_ESCAPE:
                self._cancelar_edicion_activa()
                return None
            if evento.key == pygame.K_BACKSPACE:
                self.texto_edicion = self.texto_edicion[:-1]
                return None

            ch = evento.unicode
            if self.campo_activo == "personas":
                if ch.isdigit() and len(self.texto_edicion) < 3:
                    self.texto_edicion += ch
            elif self.campo_activo == "velocidad":
                if ch.isdigit() and len(self.texto_edicion) < 4:
                    self.texto_edicion += ch
                elif ch in (".", ",") and "." not in self.texto_edicion and "," not in self.texto_edicion:
                    if not self.texto_edicion:
                        self.texto_edicion = "0."
                    elif len(self.texto_edicion) < 4:
                        self.texto_edicion += "."
            return None

        if evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
            clic_en_campo_editable = False

            # Navegación lateral
            for rect, _, clave, _ in self.rects_nav:
                if rect.collidepoint(evento.pos):
                    self._confirmar_edicion_activa()
                    return clave

            # Cantidad de personas (+/- o clic en campo para escribir)
            if self.btn_personas_menos.collidepoint(evento.pos):
                self._cancelar_edicion_activa()
                self.estado.cantidad_personas = max(5, self.estado.cantidad_personas - 1)
                self._regenerar_puntos_preview()
            elif self.btn_personas_mas.collidepoint(evento.pos):
                self._cancelar_edicion_activa()
                self.estado.cantidad_personas = min(500, self.estado.cantidad_personas + 1)
                self._regenerar_puntos_preview()
            elif self.rect_personas.collidepoint(evento.pos):
                self._confirmar_edicion_activa()
                self.campo_activo = "personas"
                self.texto_edicion = str(self.estado.cantidad_personas)
                clic_en_campo_editable = True

            # Velocidad base (+/- o clic en campo para escribir)
            elif self.btn_vel_menos.collidepoint(evento.pos):
                self._cancelar_edicion_activa()
                self.estado.velocidad_base = max(0.4, round(self.estado.velocidad_base - 0.1, 1))
            elif self.btn_vel_mas.collidepoint(evento.pos):
                self._cancelar_edicion_activa()
                self.estado.velocidad_base = min(3.0, round(self.estado.velocidad_base + 0.1, 1))
            elif self.rect_velocidad.collidepoint(evento.pos):
                self._confirmar_edicion_activa()
                self.campo_activo = "velocidad"
                self.texto_edicion = f"{self.estado.velocidad_base:.1f}"
                clic_en_campo_editable = True

            # Distribución inicial (cicla opciones al hacer clic)
            elif self.rect_distribucion.collidepoint(evento.pos):
                self._confirmar_edicion_activa()
                idx = self.DISTRIBUCIONES.index(self.estado.distribucion_inicial)
                self.estado.distribucion_inicial = self.DISTRIBUCIONES[
                    (idx + 1) % len(self.DISTRIBUCIONES)
                ]
                self._regenerar_puntos_preview()

            # Slider de variación
            elif self.slider_track.inflate(0, 18).collidepoint(evento.pos):
                self._confirmar_edicion_activa()
                self.arrastrando_slider = True
                self._actualizar_variacion_desde_x(evento.pos[0])

            if not clic_en_campo_editable and self.campo_activo is not None:
                self._confirmar_edicion_activa()

        elif evento.type == pygame.MOUSEMOTION and self.arrastrando_slider:
            self._actualizar_variacion_desde_x(evento.pos[0])

        elif evento.type == pygame.MOUSEBUTTONUP and evento.button == 1:
            self.arrastrando_slider = False

        return None

    def actualizar(self, dt):
        pass

    

    def _dibujar_campo_valor(self, superficie, rect, texto_valor, botones_pm=False, activo=False):
        pygame.draw.rect(superficie, BLANCO if activo else FONDO_APP, rect, border_radius=8)
        color_borde = AZUL_BOTON if activo else BORDE_SUAVE
        grosor_borde = 2 if activo else 1
        pygame.draw.rect(superficie, color_borde, rect, width=grosor_borde, border_radius=8)

        txt = self.fuente_valor.render(texto_valor, True, TEXTO_OSCURO)
        superficie.blit(txt, (rect.x + 14, rect.centery - txt.get_height() // 2))

        if botones_pm:
            btn_menos = pygame.Rect(rect.right - 64, rect.y + 8, 28, 28)
            btn_mas = pygame.Rect(rect.right - 34, rect.y + 8, 28, 28)
            for b, signo in ((btn_menos, "-"), (btn_mas, "+")):
                pygame.draw.rect(superficie, FONDO_APP if activo else BLANCO, b, border_radius=6)
                pygame.draw.rect(superficie, BORDE_SUAVE, b, width=1, border_radius=6)
                s_txt = self.fuente_btn.render(signo, True, TEXTO_OSCURO)
                superficie.blit(s_txt, s_txt.get_rect(center=b.center))

    def _dibujar_vista_previa(self, superficie):
        pygame.draw.rect(superficie, BLANCO, self.card_der, border_radius=14)
        pygame.draw.rect(superficie, BORDE_SUAVE, self.card_der, width=1, border_radius=14)

        superficie.blit(
            self.fuente_sec.render("Vista previa del plano", True, TEXTO_OSCURO),
            (self.card_der.x + 28, self.card_der.y + 24),
        )
        estado_txt = "Escenario editado" if self.estado.es_editado else "Distribución esquemática (plantilla base)"
        superficie.blit(
            self.fuente_sub.render(estado_txt, True, TEXTO_MUTED),
            (self.card_der.x + 28, self.card_der.y + 50),
        )

        # Recuadro exterior del plano
        pygame.draw.rect(superficie, FONDO_APP, self.plano_rect, border_radius=12)
        pygame.draw.rect(superficie, BORDE_SUAVE, self.plano_rect, width=1, border_radius=12)

        px, py, pw, ph = self.plano_rect
        
        # Salas y pasillos / muros esquemáticos
        for zona in self.estado.salas_pasillos:
            zx, zy, zw, zh = zona["x"], zona["y"], zona["w"], zona["h"]
            r_zona = pygame.Rect(
                int(px + zx * pw),
                int(py + zy * ph),
                int(zw * pw),
                int(zh * ph),
            )
            relleno = (241, 245, 249) if zona.get("tipo") == "pasillo" else BLANCO
            pygame.draw.rect(superficie, relleno, r_zona, border_radius=4)
            pygame.draw.rect(superficie, BORDE_PLANO, r_zona, width=2, border_radius=4)

        # Obstáculos 
        for obs in self.estado.obstaculos:
            r_obs = pygame.Rect(
                int(px + obs["x"] * pw),
                int(py + obs["y"] * ph),
                max(6, int(obs["w"] * pw)),
                max(6, int(obs["h"] * ph)),
            )
            pygame.draw.rect(superficie, (254, 202, 202), r_obs, border_radius=3)
            pygame.draw.rect(superficie, ROJO_OBSTACULO, r_obs, width=1, border_radius=3)

        # Puertas interiores esquemáticas
        COLOR_PUERTA_RELLENO = (253, 230, 138)  # Ámbar claro (visible sobre muro y fondo)
        COLOR_PUERTA_BORDE = (217, 119, 6)      # Ámbar oscuro para buen contraste
        pad=4
        pad = 4
        for puerta in self.estado.puertas:
            r_puerta = pygame.Rect(
                round(px + puerta["x"] * pw) - pad,
                round(py + puerta["y"] * ph) - pad,
                max(10, round(puerta["w"] * pw)) + pad * 2,
                max(8, round(puerta["h"] * ph)) + pad * 2,
            )
            abierta = puerta.get("abierta", True)
            relleno = (253, 230, 138) if abierta else (254, 215, 170)
            borde = (217, 119, 6)
            pygame.draw.rect(superficie, relleno, r_puerta, border_radius=2)
            pygame.draw.rect(superficie, borde, r_puerta, width=2, border_radius=2)

        # Salidas de emergencia verdes
        for salida in self.estado.salidas:
            r_salida = pygame.Rect(
                int(px + salida["x"] * pw),
                int(py + salida["y"] * ph),
                max(6, int(salida["w"] * pw)),
                max(6, int(salida["h"] * ph)),
            )
            pygame.draw.rect(superficie, VERDE_SALIDA, r_salida, border_radius=2)

        # Ocupantes (puntos azules)
        for ox, oy in self._puntos_preview:
            pygame.draw.circle(
                superficie,
                AZUL_BOTON,
                (int(px + ox * pw), int(py + oy * ph)),
                3,
            )

        # Leyenda inferior del plano
        ley_y = self.plano_rect.bottom + 14
        cx_ley = self.card_der.centerx - 82

        pygame.draw.circle(superficie, AZUL_BOTON, (cx_ley, ley_y + 6), 4)
        superficie.blit(self.fuente_mini.render("Ocupante", True, TEXTO_MUTED), (cx_ley + 10, ley_y))

        pygame.draw.rect(superficie, VERDE_SALIDA, (cx_ley + 72, ley_y + 2, 8, 8), border_radius=2)
        superficie.blit(self.fuente_mini.render("Salida", True, TEXTO_MUTED), (cx_ley + 86, ley_y))

        rect_ley_puerta = pygame.Rect(cx_ley + 128, ley_y + 2, 10, 8)
        pygame.draw.rect(superficie, (253, 230, 138), rect_ley_puerta, border_radius=2)
        pygame.draw.rect(superficie, (217, 119, 6), rect_ley_puerta, width=1, border_radius=2)
        superficie.blit(self.fuente_mini.render("Puerta", True, TEXTO_MUTED), (cx_ley + 144, ley_y))
        
        self.btn_iniciar.dibujar(superficie)
        nota = self.fuente_mini.render(
            "Los parámetros se aplican al iniciar la simulación o editar el plano.",
            True,
            TEXTO_MUTED,
        )
        superficie.blit(nota, (self.card_der.x + 28, self.card_der.bottom - 30))

    def dibujar(self, superficie):
        superficie.fill(FONDO_APP)
        self.sidebar.dibujar(superficie, pantalla_activa="configuracion") 

        x_main = self.sidebar_w + 36

        # Header superior
        superficie.blit(
            self.fuente_h1.render("Configuración del escenario", True, TEXTO_OSCURO),
            (x_main, 24),
        )
        superficie.blit(
            self.fuente_sub.render(
                "Define las condiciones iniciales antes de ejecutar la evacuación.",
                True,
                TEXTO_MUTED,
            ),
            (x_main, 60),
        )

        # Badge usuario derecha
        badge_cx = ANCHO - 165
        pygame.draw.circle(superficie, CIRCULO_SUAVE, (badge_cx, 42), 18)
        u_txt = self.fuente_nav.render("U", True, AZUL_TEXTO)
        superficie.blit(u_txt, u_txt.get_rect(center=(badge_cx, 42)))
        superficie.blit(self.fuente_nav.render("Equipo de proyecto", True, TEXTO_OSCURO), (badge_cx + 28, 33))

        # Tarjeta izquierda: Parámetros de evacuación
        pygame.draw.rect(superficie, BLANCO, self.card_izq, border_radius=14)
        pygame.draw.rect(superficie, BORDE_SUAVE, self.card_izq, width=1, border_radius=14)

        col1_x = self.card_izq.x + 28
        col2_x = self.card_izq.x + (self.card_izq.width // 2) + 10

        superficie.blit(
            self.fuente_sec.render("Parámetros de evacuación", True, TEXTO_OSCURO),
            (col1_x, self.card_izq.y + 24),
        )
        superficie.blit(
            self.fuente_sub.render(
                "Ajusta las características del edificio y sus ocupantes.",
                True,
                TEXTO_MUTED,
            ),
            (col1_x, self.card_izq.y + 50),
        )
        pygame.draw.line(
            superficie,
            BORDE_SUAVE,
            (col1_x, self.card_izq.y + 84),
            (self.card_izq.right - 28, self.card_izq.y + 84),
            1,
        )

        # Fila 1: Cantidad de personas | Salidas de emergencia
        superficie.blit(self.fuente_label.render("Cantidad de personas", True, TEXTO_OSCURO), (col1_x, 200))
        activo_personas = self.campo_activo == "personas"
        txt_personas = f"{self.texto_edicion}_" if activo_personas else f"{self.estado.cantidad_personas} personas"
        self._dibujar_campo_valor(
            superficie,
            self.rect_personas,
            txt_personas,
            botones_pm=True,
            activo=activo_personas,
        )
        superficie.blit(
            self.fuente_ayuda.render("Número de ocupantes que estarán dentro del edificio. max=500", True, TEXTO_MUTED),
            (col1_x, 276),
        )

        superficie.blit(self.fuente_label.render("Salidas de emergencia", True, TEXTO_OSCURO), (col2_x, 200))
        self._dibujar_campo_valor(
            superficie,
            self.rect_salidas,
            f"{self.estado.salidas_cantidad} salidas colocadas en el plano",
        )
        superficie.blit(
            self.fuente_ayuda.render("La ubicación se define en el editor.", True, TEXTO_MUTED),
            (col2_x, 276),
        )

        # Fila 2: Velocidad de desplazamiento | Variación aleatoria de velocidad
        superficie.blit(self.fuente_label.render("Velocidad de desplazamiento", True, TEXTO_OSCURO), (col1_x, 316))
        # Velocidad de desplazamiento
        activo_vel = self.campo_activo == "velocidad"
        txt_vel = f"{self.texto_edicion}_" if activo_vel else f"{self.estado.velocidad_base:.1f} m/s"
        self._dibujar_campo_valor(
            superficie,
            self.rect_velocidad,
            txt_vel,
            botones_pm=True,
            activo=activo_vel,
        )
        superficie.blit(
            self.fuente_ayuda.render("Velocidad base para el movimiento de los ocupantes.", True, TEXTO_MUTED),
            (col1_x, 392),
        )

        superficie.blit(self.fuente_label.render("Variación aleatoria de velocidad", True, TEXTO_OSCURO), (col2_x, 316))
        self._dibujar_campo_valor(
            superficie,
            self.rect_variacion,
            f"± {self.estado.variacion_velocidad:.1f} m/s",
        )
        superficie.blit(
            self.fuente_ayuda.render("Cada persona tendrá una velocidad propia.", True, TEXTO_MUTED),
            (col2_x, 392),
        )

        # Barra deslizante de variación
        pygame.draw.rect(superficie, BORDE_SUAVE, self.slider_track, border_radius=3)
        proporcion = max(0.0, min(1.0, self.estado.variacion_velocidad / 1.0))
        ancho_activo = int(proporcion * self.slider_track.width)
        if ancho_activo > 0:
            pygame.draw.rect(
                superficie,
                AZUL_BOTON,
                (self.slider_track.x, self.slider_track.y, ancho_activo, self.slider_track.height),
                border_radius=3,
            )
        knob_x = self.slider_track.x + ancho_activo
        pygame.draw.circle(superficie, BLANCO, (knob_x, self.slider_track.centery), 8)
        pygame.draw.circle(superficie, AZUL_BOTON, (knob_x, self.slider_track.centery), 8, width=2)

        min_v = max(0.2, round(self.estado.velocidad_base - self.estado.variacion_velocidad, 1))
        max_v = round(self.estado.velocidad_base + self.estado.variacion_velocidad, 1)
        superficie.blit(
            self.fuente_ayuda.render(
                f"Ejemplo: velocidad individual entre {min_v:.1f} y {max_v:.1f} m/s",
                True,
                TEXTO_MUTED,
            ),
            (col2_x, 428),
        )

        # Fila 3: Distribución inicial
        superficie.blit(self.fuente_label.render("Distribución inicial", True, TEXTO_OSCURO), (col1_x, 432))
        self._dibujar_campo_valor(superficie, self.rect_distribucion, self.estado.distribucion_inicial)
        superficie.blit(
            self.fuente_ayuda.render(
                "Ubicación inicial de las personas en áreas transitables. (Clic para cambiar)",
                True,
                TEXTO_MUTED,
            ),
            (col1_x, 508),
        )

        # Separador inferior y bloque "Distribución del edificio"
        sep_y = self.card_izq.bottom - 165
        pygame.draw.line(
            superficie,
            BORDE_SUAVE,
            (col1_x, sep_y),
            (self.card_izq.right - 28, sep_y),
            1,
        )
        superficie.blit(
            self.fuente_label.render("Distribución del edificio", True, TEXTO_OSCURO),
            (col1_x, sep_y + 18),
        )
        superficie.blit(
            self.fuente_ayuda.render(
                "Plantilla inicial: edificio de una planta con pasillos y habitaciones.",
                True,
                TEXTO_MUTED,
            ),
            (col1_x, sep_y + 42),
        )

        self.btn_editor.dibujar(superficie)

        # Tarjeta derecha: Vista previa del plano
        self._dibujar_vista_previa(superficie)

    #para ingresar un numero directo en el imput de personas y velocidad
    def _confirmar_edicion_activa(self):
        if self.campo_activo == "personas":
            limpio = "".join(ch for ch in self.texto_edicion if ch.isdigit())
            if limpio:
                val = max(5, min(500, int(limpio)))
                if val != self.estado.cantidad_personas:
                    self.estado.cantidad_personas = val
                    self._regenerar_puntos_preview()
        elif self.campo_activo == "velocidad":
            limpio = self.texto_edicion.replace(",", ".")
            limpio = "".join(ch for ch in limpio if ch.isdigit() or ch == ".")
            if limpio and limpio != ".":
                try:
                    val = round(max(0.4, min(3.0, float(limpio))), 1)
                    self.estado.velocidad_base = val
                except ValueError:
                    pass

        self.campo_activo = None
        self.texto_edicion = ""

    def _cancelar_edicion_activa(self):
        self.campo_activo = None
        self.texto_edicion = ""