# screens/informacion.py
from pathlib import Path
import pygame
from config import (
    ALTO,
    ANCHO,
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
from ui import BarraLateral, cargar_fuente


class PantallaInformacion:
    def __init__(self):
        self.fuente_brand = cargar_fuente(18, bold=True)
        self.fuente_brand_sub = cargar_fuente(10, bold=True)
        self.fuente_nav = cargar_fuente(14, bold=True)
        self.fuente_h1 = cargar_fuente(28, bold=True)
        self.fuente_sec = cargar_fuente(24, bold=True)
        self.fuente_card_t = cargar_fuente(16, bold=True)
        self.fuente_texto = cargar_fuente(18)
        self.fuente_texto_bold = cargar_fuente(18, bold=True)
        self.fuente_nota = cargar_fuente(16)
        self.fuente_footer = cargar_fuente(11)

        self.sidebar = BarraLateral(ancho=240, incluir_informacion=True)
        self.sidebar_w = self.sidebar.ancho

        self.scroll_y = 0
        self.max_scroll = 900

        # Carga formula1.png ... formula7.png desde assets/
        carpeta_assets = Path(__file__).resolve().parent.parent / "assets"
        self.imagenes_formulas = {}
        for idx in range(1, 8):
            nombre_archivo = f"formula{idx}.png"
            ruta = carpeta_assets / nombre_archivo
            if ruta.exists():
                self.imagenes_formulas[nombre_archivo] = pygame.image.load(str(ruta)).convert_alpha()
            else:
                self.imagenes_formulas[nombre_archivo] = None

        self.bloques = [
            {
                "titulo": "1. Información general del simulador",
                "resumen": (
                    "EVACSIM es un simulador computacional que permite representar y analizar la evacuación "
                    "de personas dentro de un edificio ante una situación de emergencia. Permite configurar "
                    "parámetros, ubicar espacios y obstáculos, observar el movimiento hacia las salidas y "
                    "consultar estadísticas de los resultados."
                ),
                "puntos": [
                    "Objetivo: facilitar la experimentación y el análisis del proceso de evacuación mediante simulaciones visuales, observando cómo influyen el edificio y las condiciones de desplazamiento.",
                    "Características principales: edición de escenarios en cuadrícula, cantidad de personas, velocidad base y variación, salas, pasillos, puertas, salidas y obstáculos, rutas con A*, seguimiento de evacuados y pendientes, tiempos total y promedio, análisis de resultados y comparación entre escenarios.",
                ],
            },
            {
                "titulo": "2. ¿Qué modelo sustenta a EVACSIM?",
                "resumen": (
                    "EVACSIM tiene un enfoque microscópico basado en agentes (ABM), orientado al movimiento "
                    "individual de los ocupantes mediante A* y características individuales como velocidad y "
                    "tiempo de reacción (cuando está implementado)."
                ),
                "puntos": [
                    "Se apoya en la clasificación de modelos computacionales de evacuación de Kuligowski, Peacock y Hoskins (2010), publicada por el NIST.",
                    "En dicha clasificación, EVACSIM se aproxima principalmente a un modelo de movimiento.",
                ],
            },
            {
                "titulo": "3. Modelo de simulación: enfoque basado en agentes",
                "resumen": (
                    "Cada agente representa a una persona dentro del edificio que debe llegar a una salida, "
                    "calculando su desplazamiento por separado (dos personas pueden tener velocidades y rutas "
                    "distintas con un mismo objetivo)."
                ),
                "puntos": [
                    "Atributos del agente: Posición X, Y (ubicación en el escenario), Velocidad (rapidez), Ruta (secuencia de posiciones), Estado (situación actual), Tiempo de inicio (pre-evacuación) y Tiempo de evacuación (hasta llegar a una salida).",
                    "Ciclo del modelo: (1) Inicialización de agentes, (2) Identificación de salidas y zonas transitables, (3) Cálculo de rutas con A*, (4) Desplazamiento según velocidad y dt, (5) Comprobación de llegada y registro, y (6) Actualización de indicadores hasta completar o cumplir la condición de fin.",
                ],
            },
            {
                "titulo": "4. Algoritmo A*: cálculo de rutas",
                "resumen": (
                    "A* busca una ruta desde la posición inicial hasta una salida considerando el costo del "
                    "recorrido y una estimación de la distancia restante sobre la cuadrícula disponible."
                ),
                "puntos": [
                    "Por qué se utiliza A*: evita obstáculos y zonas no transitables, evalúa alternativas, permite diagonales cuando están habilitadas y facilita recalcular rutas si cambian las condiciones.",
                ],
                "formulas_detalle": [
                    {
                        "nombre": "Función de evaluación de A* (formula1)",
                        "imagenes": ["formula1.png"],
                        "explicacion": "Evalúa cada celda de la cuadrícula combinando costo acumulado y estimación hacia el objetivo.",
                    },
                    {
                        "nombre": "Heurística de distancia euclidiana (formula2)",
                        "imagenes": ["formula2.png"],
                        "explicacion": "Estima la distancia restante hacia la meta mediante distancia euclidiana.",
                    },
                ],
            },
            {
                    "titulo": "5. Fórmulas matemáticas principales",
                    "resumen": (
                        "Relaciones matemáticas utilizadas para describir distancias, velocidad individual, "
                        "desplazamiento, tiempo total y tiempo promedio de evacuación:"
                    ),
                    "puntos": [],
                    "formulas_detalle": [
                        {
                            "nombre": "5.1. Distancia entre dos posiciones (formula3)",
                            "imagenes": ["formula3.png"],
                            "explicacion": "Calcula la distancia entre la ubicación actual de una persona y otro punto del escenario (como su destino).",
                        },
                        {
                            "nombre": "5.2. Velocidad individual (formula4)",
                            "imagenes": ["formula4.png"],
                            "explicacion": "Representa la velocidad individual al aplicar una variación aleatoria respecto a la velocidad base.",
                        },
                        {
                            "nombre": "5.3. Desplazamiento de los agentes (formula5)",
                            "imagenes": ["formula5.png"],
                            "explicacion": "Actualiza la posición de cada persona conforme a su velocidad y dirección de movimiento.",
                        },
                        {
                            "nombre": "5.4. Tiempo total de evacuación (formula6)",
                            "imagenes": ["formula6.png"],
                            "explicacion": "Corresponde al tiempo transcurrido hasta que el último ocupante termina de evacuar.",
                        },
                        {
                            "nombre": "5.5. Tiempo promedio de evacuación (formula7)",
                            "imagenes": ["formula7.png"],
                            "explicacion": "Indica cuánto tardan, en promedio, las personas que lograron evacuar.",
                        },
                    ],
                },
                {
                    "titulo": "6. Limitaciones del modelo",
                    "resumen": (
                        "El modelo representa de forma simplificada la búsqueda de salidas y el movimiento de "
                        "los ocupantes en un entorno controlado."
                    ),
                    "puntos": [
                        "No representa el desarrollo físico de la emergencia (incendios, terremotos, etc.), limitándose a una representación básica de búsqueda de salidas.",
                        "No incorpora emociones, interacciones, pánico ni decisiones psicológicas complejas.",
                        "No debe utilizarse para certificar la seguridad de un edificio ni sustituir un estudio profesional de evacuación.",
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

    def _dibujar_texto_envuelto(self, superficie, texto, fuente, color, x, y, max_ancho, interlineado=40):
        lineas = self._calcular_lineas_envueltas(texto, fuente, max_ancho)
        curr_y = y
        for linea in lineas:
            superficie.blit(fuente.render(linea, True, color), (x, curr_y))
            curr_y += interlineado
        return curr_y

    def _preparar_imagenes_item(self, nombres_archivos, ancho_disponible, alto_max_img=490):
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
        alto = 18 + 30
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

        badge_cx = ANCHO - 165
        pygame.draw.circle(superficie, CIRCULO_SUAVE, (badge_cx, 42), 18)
        u_txt = self.fuente_nav.render("U", True, AZUL_TEXTO)
        superficie.blit(u_txt, u_txt.get_rect(center=(badge_cx, 42)))
        superficie.blit(self.fuente_nav.render("Equipo de proyecto", True, TEXTO_OSCURO), (badge_cx + 28, 33))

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
                superficie.blit(
                    self.fuente_texto_bold.render(f_item["nombre"], True, AZUL_TEXTO),
                    (inner_x + 14, y_box),
                )
                y_box += 22 + 6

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