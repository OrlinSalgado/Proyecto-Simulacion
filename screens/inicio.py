# screens/inicio.py   pantalla inicial
import pygame
from ui import BarraLateral
from config import (
    ALTO,
    ANCHO,
    AZUL_BOTON,
    AZUL_ITEM_ACTIVO,
    AZUL_SIDEBAR,
    AZUL_TEXTO,
    BANNER_AZUL,
    BLANCO,
    BORDE_PLANO,
    CIRCULO_SUAVE,
    FONDO_APP,
    NARANJA_PUERTA,
    ROJO_OBSTACULO,
    TEXTO_MUTED,
    TEXTO_OSCURO,
    TEXTO_SECUNDARIO,
    VERDE_SALIDA,
    BORDE_SUAVE,
)
from ui import Boton, TarjetaAcceso, cargar_fuente


class PantallaInicio:
    def __init__(self):
        self.fuente_brand = cargar_fuente(18, bold=True)
        self.fuente_brand_sub = cargar_fuente(10, bold=True)
        self.fuente_nav = cargar_fuente(14, bold=True)
        self.fuente_h1 = cargar_fuente(28, bold=True)
        self.fuente_hero = cargar_fuente(38, bold=True)
        self.fuente_kicker = cargar_fuente(12, bold=True)
        self.fuente_sub = cargar_fuente(15)
        self.fuente_sec = cargar_fuente(18, bold=True)
        self.fuente_card_t = cargar_fuente(17, bold=True)
        self.fuente_card_d = cargar_fuente(13)
        self.fuente_link = cargar_fuente(13, bold=True)
        self.fuente_mini = cargar_fuente(10, bold=True)
        self.fuente_footer = cargar_fuente(11)

        #barra de navegacion
        self.sidebar = BarraLateral(ancho=240, incluir_informacion=False)  # o True en información
        self.sidebar_w = self.sidebar.ancho

        # boton informacion_
        badge_cx = ANCHO - 165
        btn_info_w = 195
        btn_info_h = 36
        btn_info_x = badge_cx - 45 - btn_info_w
        btn_info_y = 26

        self.rect_btn_info = pygame.Rect(btn_info_x, btn_info_y, btn_info_w, btn_info_h)
        self.hover_btn_info = False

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
            self.rects_nav.append((pygame.Rect(16, y_nav, self.sidebar_w - 32, 42), label, clave, icono))
            y_nav += 52

        x_main = self.sidebar_w + 40
        w_main = ANCHO - x_main - 40

        self.btn_nueva_sim = Boton(
            rect=(x_main + 34, 360, 175, 44),
            texto="Nueva simulación",
            fuente=self.fuente_nav,
        )

        gap = 24
        card_w = (w_main - gap * 2) // 3
        card_h = 165
        card_y = 495

        fuentes_card = (self.fuente_card_t, self.fuente_card_d, self.fuente_link)
        self.tarjetas = [
            TarjetaAcceso(
                (x_main + 0 * (card_w + gap), card_y, card_w, card_h),
                "Configurar escenario",
                "Define ocupantes, salidas y obstáculos.",
                "configuracion",
                "config",
                fuentes_card,
            ),
            TarjetaAcceso(
                (x_main + 1 * (card_w + gap), card_y, card_w, card_h),
                "Ejecutar simulación",
                "Observa el desplazamiento en tiempo real.",
                "simulacion",
                "play",
                fuentes_card,
            ),
            TarjetaAcceso(
                (x_main + 2 * (card_w + gap), card_y, card_w, card_h),
                "Revisar resultados",
                "Analiza tiempos y personas evacuadas.",
                "resultados",
                "results",
                fuentes_card,
            ),
        ]

    
    
    def manejar_evento(self, evento):

        destino_nav = self.sidebar.manejar_evento(evento)
        if destino_nav:
            return destino_nav
        
        if self.btn_nueva_sim.manejar_evento(evento):
            return "configuracion"

        for tarjeta in self.tarjetas:
            destino = tarjeta.manejar_evento(evento)
            if destino:
                return destino
        
        if evento.type == pygame.MOUSEMOTION:
            self.hover_btn_info = self.rect_btn_info.collidepoint(evento.pos)

        if evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
            for rect, _, clave, _ in self.rects_nav:
                if rect.collidepoint(evento.pos):
                    return clave

            if self.rect_btn_info.collidepoint(evento.pos):
                return "informacion"
        
        return None

    def actualizar(self, dt):
        pass

    
    def _dibujar_plano_ilustrativo(self, superficie, box_rect):
        pygame.draw.rect(superficie, BLANCO, box_rect, border_radius=14)

        lbl_top = self.fuente_mini.render("VISTA DEL EDIFICIO", True, TEXTO_MUTED)
        superficie.blit(lbl_top, lbl_top.get_rect(center=(box_rect.centerx, box_rect.y + 22)))

        # Salas esquemáticas
        sala_izq = pygame.Rect(box_rect.x + 34, box_rect.y + 52, 92, 54)
        sala_der = pygame.Rect(box_rect.x + 136, box_rect.y + 52, 114, 54)
        pasillo = pygame.Rect(box_rect.x + 34, box_rect.y + 116, 216, 46)

        pygame.draw.rect(superficie, BORDE_PLANO, sala_izq, width=2, border_radius=8)
        pygame.draw.rect(superficie, BORDE_PLANO, sala_der, width=2, border_radius=8)
        pygame.draw.rect(superficie, BORDE_PLANO, pasillo, width=2, border_radius=8)

        # Agentes y salida/obstáculo ilustrativos
        pygame.draw.circle(superficie, AZUL_BOTON, (sala_izq.x + 36, sala_izq.y + 22), 6)
        pygame.draw.circle(superficie, AZUL_BOTON, (sala_izq.x + 66, sala_izq.y + 36), 5)
        pygame.draw.arc(superficie, NARANJA_PUERTA, (sala_der.x + 28, sala_der.y + 20, 32, 32), 0, 1.57, 2)
        pygame.draw.rect(superficie, ROJO_OBSTACULO, (pasillo.x + 76, pasillo.y + 14, 42, 18), border_radius=3)
        pygame.draw.rect(superficie, VERDE_SALIDA, (pasillo.x - 4, pasillo.y + 12, 6, 22), border_radius=2)

        lbl_bot = self.fuente_mini.render("PLANO ILUSTRATIVO", True, TEXTO_MUTED)
        superficie.blit(lbl_bot, lbl_bot.get_rect(center=(box_rect.centerx, box_rect.bottom - 20)))

    def dibujar(self, superficie):
        superficie.fill(FONDO_APP)
        self.sidebar.dibujar(superficie, pantalla_activa="inicio")  # cambia según la pantalla

        x_main = self.sidebar_w + 40
        w_main = ANCHO - x_main - 40

        # informacion
        fondo_info = BANNER_AZUL if self.hover_btn_info else BLANCO
        pygame.draw.rect(superficie, fondo_info, self.rect_btn_info, border_radius=8)
        pygame.draw.rect(superficie, BORDE_SUAVE, self.rect_btn_info, width=1, border_radius=8)

        # Pequeño ícono circular "i" a la izquierda del texto
        ic_x = self.rect_btn_info.x + 20
        ic_y = self.rect_btn_info.centery
        pygame.draw.circle(superficie, CIRCULO_SUAVE, (ic_x, ic_y), 9)
        pygame.draw.circle(superficie, AZUL_TEXTO, (ic_x, ic_y - 3), 1)
        pygame.draw.line(superficie, AZUL_TEXTO, (ic_x, ic_y - 1), (ic_x, ic_y + 4), 2)

        txt_info = self.fuente_card_d.render("Información del modelo", True, TEXTO_OSCURO)
        superficie.blit(txt_info, (self.rect_btn_info.x + 36, self.rect_btn_info.centery - txt_info.get_height() // 2))
        
        # Header superior
        superficie.blit(self.fuente_h1.render("Bienvenido a EVACSIM", True, TEXTO_OSCURO), (x_main, 26))
        superficie.blit(
            self.fuente_sub.render("Analiza cómo se comporta una evacuación bajo diferentes condiciones.", True, TEXTO_MUTED),
            (x_main, 62),
        )
        

        # Badge usuario derecha
        badge_cx = ANCHO - 165
        pygame.draw.circle(superficie, CIRCULO_SUAVE, (badge_cx, 44), 18)
        u_txt = self.fuente_nav.render("U", True, AZUL_TEXTO)
        superficie.blit(u_txt, u_txt.get_rect(center=(badge_cx, 44)))
        superficie.blit(self.fuente_nav.render("Equipo de proyecto", True, TEXTO_OSCURO), (badge_cx + 28, 35))

        # Banner principal
        banner_rect = pygame.Rect(x_main, 102, w_main, 328)
        pygame.draw.rect(superficie, BANNER_AZUL, banner_rect, border_radius=16)

        superficie.blit(
            self.fuente_kicker.render("PLANIFICA · SIMULA · ANALIZA", True, AZUL_TEXTO),
            (x_main + 34, 134),
        )
        superficie.blit(
            self.fuente_hero.render("Comprende el proceso de", True, TEXTO_OSCURO),
            (x_main + 34, 162),
        )
        superficie.blit(
            self.fuente_hero.render("evacuación antes de una emergencia.", True, TEXTO_OSCURO),
            (x_main + 34, 208),
        )
        superficie.blit(
            self.fuente_sub.render("Explora el movimiento de personas, identifica zonas de congestión y", True, TEXTO_SECUNDARIO),
            (x_main + 34, 274),
        )
        superficie.blit(
            self.fuente_sub.render("compara escenarios de evacuación en un entorno controlado.", True, TEXTO_SECUNDARIO),
            (x_main + 34, 298),
        )

        plano_box = pygame.Rect(x_main + w_main - 318, 134, 284, 214)
        self._dibujar_plano_ilustrativo(superficie, plano_box)

        self.btn_nueva_sim.dibujar(superficie)

        # Accesos rápidos
        superficie.blit(self.fuente_sec.render("Accesos rápidos", True, TEXTO_OSCURO), (x_main, 454))
        for tarjeta in self.tarjetas:
            tarjeta.dibujar(superficie)

        # Cómo funciona (01, 02, 03)
        superficie.blit(self.fuente_sec.render("Cómo funciona", True, TEXTO_OSCURO), (x_main, 678))
        pasos = [
            ("01", "Configura", "Establece las condiciones iniciales."),
            ("02", "Simula", "Activa la emergencia y observa."),
            ("03", "Compara", "Interpreta los resultados obtenidos."),
        ]
        gap = 24
        paso_w = (w_main - gap * 2) // 3
        for i, (num, titulo, desc) in enumerate(pasos):
            px = x_main + i * (paso_w + gap)
            py = 738
            pygame.draw.circle(superficie, AZUL_BOTON, (px + 18, py), 18)
            n_txt = self.fuente_link.render(num, True, BLANCO)
            superficie.blit(n_txt, n_txt.get_rect(center=(px + 18, py)))

            superficie.blit(self.fuente_card_t.render(titulo, True, TEXTO_OSCURO), (px + 48, py - 12))
            superficie.blit(self.fuente_card_d.render(desc, True, TEXTO_MUTED), (px + 48, py + 12))