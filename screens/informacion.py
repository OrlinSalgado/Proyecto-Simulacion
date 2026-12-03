# screens/informacion.py
from pathlib import Path
from ui import BarraLateral
import pygame
from config import (
    ALTO,
    ANCHO,
    AZUL_BOTON,
    AZUL_ITEM_ACTIVO,
    AZUL_SIDEBAR,
    AZUL_TEXTO,
    BANNER_AZUL,
    BLANCO,
    BORDE_SUAVE,
    CIRCULO_SUAVE,
    FONDO_APP,
    TEXTO_MUTED,
    TEXTO_OSCURO,
    TEXTO_SECUNDARIO,
)
from ui import cargar_fuente


class PantallaInformacion:
    def __init__(self):
        self.fuente_brand = cargar_fuente(18, bold=True)
        self.fuente_brand_sub = cargar_fuente(10, bold=True)
        self.fuente_nav = cargar_fuente(14, bold=True)
        self.fuente_h1 = cargar_fuente(28, bold=True)
        self.fuente_sec = cargar_fuente(18, bold=True)
        self.fuente_card_t = cargar_fuente(16, bold=True)
        self.fuente_texto = cargar_fuente(14)
        self.fuente_texto_bold = cargar_fuente(14, bold=True)
        self.fuente_nota = cargar_fuente(12)
        self.fuente_footer = cargar_fuente(11)

        self.sidebar = BarraLateral(ancho=240, incluir_informacion=True)  
        self.sidebar_w = self.sidebar.ancho

        self.sidebar_w = 240
        self.items_nav = [
            ("Inicio", "inicio", "home"),
            ("Configuración", "configuracion", "gear"),
            ("Simulación", "simulacion", "play"),
            ("Resultados", "resultados", "list"),
            ("Comparar escenarios", "comparacion", "compare"),
            ("Información", "informacion", "info"),
        ]
        self.rects_nav = []
        y_nav = 148
        for label, clave, icono in self.items_nav:
            self.rects_nav.append(
                (pygame.Rect(16, y_nav, self.sidebar_w - 32, 40), label, clave, icono)
            )
            y_nav += 48

        self.scroll_y = 0
        self.max_scroll = 600

        # Carga formula1.png ... formula4.png desde assets/
        carpeta_assets = Path(__file__).resolve().parent.parent / "assets"
        self.imagenes_formulas = {}
        for idx in range(1, 5):
            nombre_archivo = f"formula{idx}.png"
            ruta = carpeta_assets / nombre_archivo
            if ruta.exists():
                self.imagenes_formulas[nombre_archivo] = pygame.image.load(str(ruta)).convert_alpha()
            else:
                self.imagenes_formulas[nombre_archivo] = None

        self.bloques = [
            {
                "titulo": "1. Información general del sistema",
                "resumen": (
                    "EVACSIM es un simulador bidimensional de evacuación en edificios de una sola planta, "
                    "orientado a analizar tiempos de salida, rutas y zonas de congestión en un entorno controlado."
                ),
                "puntos": [
                    "Permite definir parámetros de ocupantes y del edificio, editar paredes, puertas y obstáculos, ejecutar la simulación y comparar escenarios.",
                    "Enfoque práctico y académico para evaluar cómo cambios en la distribución o en la población afectan el flujo de evacuación.",
                ],
            },
            {
                "titulo": "2. Fundamentación teórica y enfoque del modelo",
                "resumen": (
                    "Se apoya en la clasificación de modelos computacionales de evacuación de Kuligowski, Peacock y Hoskins (2010), "
                    "publicada por el National Institute of Standards and Technology (NIST)."
                ),
                "puntos": [
                    "Adopta un enfoque microscópico basado en agentes (ABM): cada ocupante tiene estado, retardo de reacción y trayectoria propia.",
                    "A diferencia de un modelo puramente macroscópico o hidráulico, facilita observar cuellos de botella en puertas y comparar métricas entre configuraciones.",
                ],
            },
            {
                "titulo": "3. Cómo funciona el movimiento y la búsqueda de salida",
                "resumen": (
                    "El movimiento separa la orientación global hacia las puertas de la interacción local entre personas y obstáculos."
                ),
                "puntos": [
                    "Búsqueda de dirección: una cuadrícula lógica calcula distancias o potencial hacia las salidas para orientar a los agentes sin recalcular rutas pesadas por persona en cada cuadro.",
                    "Dinámica local y pre-evacuación: cada agente inicia tras un tiempo de pre-evacuación y ajusta su velocidad en coordenadas continuas evitando paredes, obstáculos y vecinos cercanos.",
                ],
            },
            {
                "titulo": "4. Fórmulas principales del modelo",
                "resumen": (
                    "Resumen matemático-analítico de las relaciones centrales que guían la simulación en tiempo discreto:"
                ),
                "puntos": [],
                "formulas_detalle": [
                    {
                        "nombre": "A) Tiempo de evacuación individual y TET",
                        "imagenes": ["formula1.png", "formula2.png"],
                        "explicacion": (
                            "Suma el tiempo de pre-evacuación (reacción/percepción) y el tiempo de desplazamiento hasta cruzar una salida; "
                            "el TET es el máximo entre los ocupantes evacuados."
                        ),
                    },
                    {
                        "nombre": "B) Dirección por campo de potencial / gradiente",
                        "imagenes": ["formula3.png"],
                        "explicacion": (
                            "A partir de un mapa de distancia o costo D hacia las puertas en la cuadrícula, el agente obtiene "
                            "la dirección unitaria que reduce más rápido su distancia a la salida."
                        ),
                    },
                    {
                        "nombre": "C) Actualización continua con evasión local",
                        "imagenes": ["formula4.png"],
                        "explicacion": (
                            "Actualiza la posición continua en cada paso dt usando una velocidad v_i(t) orientada hacia la salida "
                            "y modulada por evasión frente a muros, obstáculos y otros agentes."
                        ),
                    },
                ],
            },
        ]

    def manejar_evento(self, evento):

        destino_nav = self.sidebar.manejar_evento(evento)
        if destino_nav:
            return destino_nav
        
        if evento.type == pygame.MOUSEWHEEL:
            self.scroll_y -= evento.y * 45
            self.scroll_y = max(0, min(self.max_scroll, self.scroll_y))
            return None

        if evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
            for rect, _, clave, _ in self.rects_nav:
                if rect.collidepoint(evento.pos):
                    return clave
        return None

    def actualizar(self, dt):
        pass

    
    def _calcular_lineas_envueltas(self, texto, fuente, max_ancho):
        palabras = texto.split(" ")
        lineas = []
        linea_actual = ""

        for palabra in palabras:
            prueba = f"{linea_actual} {palabra}".strip()
            if fuente.size(prueba)[0] <= max_ancho:
                linea_actual = prueba
            else:
                if linea_actual:
                    lineas.append(linea_actual)
                linea_actual = palabra

        if linea_actual:
            lineas.append(linea_actual)

        return lineas

    def _dibujar_texto_envuelto(self, superficie, texto, fuente, color, x, y, max_ancho, interlineado=20):
        lineas = self._calcular_lineas_envueltas(texto, fuente, max_ancho)
        curr_y = y
        for linea in lineas:
            superficie.blit(fuente.render(linea, True, color), (x, curr_y))
            curr_y += interlineado
        return curr_y

    def _preparar_imagenes_item(self, nombres_archivos, ancho_disponible, alto_max_img=64):
        """Devuelve una lista de Surfaces ajustadas al ancho disponible sin deformar."""
        preparadas = []
        for nombre in nombres_archivos:
            img = self.imagenes_formulas.get(nombre)
            if img is None:
                preparadas.append((nombre, None))
                continue

            w, h = img.get_size()
            if w <= 0 or h <= 0:
                preparadas.append((nombre, None))
                continue

            escala = min(1.0, ancho_disponible / w, alto_max_img / h)
            if escala < 1.0:
                nuevo_w = max(1, int(round(w * escala)))
                nuevo_h = max(1, int(round(h * escala)))
                img = pygame.transform.smoothscale(img, (nuevo_w, nuevo_h))
            preparadas.append((nombre, img))
        return preparadas

    def _medir_bloque(self, bloque, w_main):
        inner_w = w_main - 48
        alto = 18 + 30  # Padding superior + título
        lineas_resumen = self._calcular_lineas_envueltas(bloque["resumen"], self.fuente_texto, inner_w)
        alto += len(lineas_resumen) * 20

        for punto in bloque.get("puntos", []):
            alto += 4
            lineas_p = self._calcular_lineas_envueltas(f"• {punto}", self.fuente_texto, inner_w - 6)
            alto += len(lineas_p) * 19

        for f_item in bloque.get("formulas_detalle", []):
            alto += 8
            imgs = self._preparar_imagenes_item(f_item.get("imagenes", []), inner_w - 28)
            alto_imgs = max((im.get_height() for _, im in imgs if im is not None), default=36)
            lineas_exp = self._calcular_lineas_envueltas(f_item["explicacion"], self.fuente_nota, inner_w - 28)
            alto_caja = 10 + 22 + 6 + alto_imgs + 8 + (len(lineas_exp) * 16) + 10
            alto += alto_caja + 6

        return alto + 14

    def dibujar(self, superficie):
        superficie.fill(FONDO_APP)
        self.sidebar.dibujar(superficie, pantalla_activa="informacion")  

        x_main = self.sidebar_w + 36
        w_main = ANCHO - x_main - 36

        # Encabezado fijo superior
        superficie.blit(
            self.fuente_h1.render("Información y Fundamentación del Modelo", True, TEXTO_OSCURO),
            (x_main, 24),
        )
        superficie.blit(
            self.fuente_texto.render(
                "Alcance del simulador, referencia teórica y base matemática de la evacuación. (Rueda del ratón para desplazarse)",
                True,
                TEXTO_MUTED,
            ),
            (x_main, 60),
        )

        # Badge superior derecho
        badge_cx = ANCHO - 165
        pygame.draw.circle(superficie, CIRCULO_SUAVE, (badge_cx, 42), 18)
        u_txt = self.fuente_nav.render("U", True, AZUL_TEXTO)
        superficie.blit(u_txt, u_txt.get_rect(center=(badge_cx, 42)))
        superficie.blit(self.fuente_nav.render("Equipo de proyecto", True, TEXTO_OSCURO), (badge_cx + 28, 33))

        # Área desplazable
        area_clip = pygame.Rect(x_main - 4, 96, w_main + 8, ALTO - 112)
        superficie.set_clip(area_clip)

        curr_y = 104 - self.scroll_y
        inner_x = x_main + 24
        inner_w = w_main - 48

        for bloque in self.bloques:
            alto_bloque = self._medir_bloque(bloque, w_main)
            card_rect = pygame.Rect(x_main, curr_y, w_main, alto_bloque)
            pygame.draw.rect(superficie, BLANCO, card_rect, border_radius=12)
            pygame.draw.rect(superficie, BORDE_SUAVE, card_rect, width=1, border_radius=12)

            y_cursor = curr_y + 18
            superficie.blit(self.fuente_sec.render(bloque["titulo"], True, TEXTO_OSCURO), (inner_x, y_cursor))
            y_cursor += 30

            y_cursor = self._dibujar_texto_envuelto(
                superficie,
                bloque["resumen"],
                self.fuente_texto,
                TEXTO_SECUNDARIO,
                inner_x,
                y_cursor,
                inner_w,
                interlineado=20,
            )

            for punto in bloque.get("puntos", []):
                y_cursor += 4
                y_cursor = self._dibujar_texto_envuelto(
                    superficie,
                    f"• {punto}",
                    self.fuente_texto,
                    TEXTO_OSCURO,
                    inner_x + 6,
                    y_cursor,
                    inner_w - 6,
                    interlineado=19,
                )

            for f_item in bloque.get("formulas_detalle", []):
                y_cursor += 8
                ancho_util = inner_w - 28
                imgs_prep = self._preparar_imagenes_item(f_item.get("imagenes", []), ancho_util)
                alto_imgs = max((im.get_height() for _, im in imgs_prep if im is not None), default=36)
                lineas_exp = self._calcular_lineas_envueltas(f_item["explicacion"], self.fuente_nota, ancho_util)
                alto_caja = 10 + 22 + 6 + alto_imgs + 8 + (len(lineas_exp) * 16) + 10

                box_f = pygame.Rect(inner_x, y_cursor, inner_w, alto_caja)
                pygame.draw.rect(superficie, BANNER_AZUL, box_f, border_radius=8)

                y_box = y_cursor + 10
                # Título de la fórmula
                superficie.blit(
                    self.fuente_texto_bold.render(f_item["nombre"], True, AZUL_TEXTO),
                    (inner_x + 14, y_box),
                )
                y_box += 22 + 6

                # Imagen(es) de la fórmula
                x_img = inner_x + 14
                for nombre_arch, img_surf in imgs_prep:
                    if img_surf is not None:
                        y_img = y_box + (alto_imgs - img_surf.get_height()) // 2
                        superficie.blit(img_surf, (x_img, y_img))
                        x_img += img_surf.get_width() + 24
                    else:
                        placeholder = self.fuente_nota.render(f"[Falta {nombre_arch} en assets/]", True, TEXTO_MUTED)
                        superficie.blit(placeholder, (x_img, y_box + 8))
                        x_img += placeholder.get_width() + 20

                y_box += alto_imgs + 8

                # Descripción de la fórmula
                self._dibujar_texto_envuelto(
                    superficie,
                    f_item["explicacion"],
                    self.fuente_nota,
                    TEXTO_SECUNDARIO,
                    inner_x + 14,
                    y_box,
                    ancho_util,
                    interlineado=16,
                )

                y_cursor += alto_caja + 6

            curr_y += alto_bloque + 18

        self.max_scroll = max(0, (curr_y + self.scroll_y) - (ALTO - 24))
        self.scroll_y = min(self.scroll_y, self.max_scroll)

        superficie.set_clip(None)