# ui.py
import pygame
from pathlib import Path
from config import (
    ALTO,
    AZUL_BOTON,
    AZUL_BOTON_HOVER,
    AZUL_ITEM_ACTIVO,
    AZUL_SIDEBAR,
    AZUL_TEXTO,
    BLANCO,
    BORDE_SUAVE,
    CIRCULO_SUAVE,
    TEXTO_MUTED,
    TEXTO_OSCURO,
)

class BarraLateral:
    ITEMS_POR_DEFECTO = [
        ("Inicio", "inicio", "home"),
        ("Configuración", "configuracion", "gear"),
        ("Simulación", "simulacion", "play"),
        ("Resultados", "resultados", "list"),
        ("Comparar escenarios", "comparacion", "compare"),
    ]

    def __init__(self, ancho=240, items=None, incluir_informacion=False):
        self.ancho = ancho
        self.color_hover = (27, 53, 90)

        fuente_brand = cargar_fuente(18, bold=True)
        fuente_brand_sub = cargar_fuente(10, bold=True)
        fuente_nav = cargar_fuente(14, bold=True)
        fuente_footer = cargar_fuente(11)

        self.fuente_brand = fuente_brand
        self.fuente_brand_sub = fuente_brand_sub
        self.fuente_nav = fuente_nav
        self.fuente_footer = fuente_footer

        lista_items = list(items) if items is not None else list(self.ITEMS_POR_DEFECTO)
        if incluir_informacion and not any(clave == "informacion" for _, clave, _ in lista_items):
            lista_items.append(("Información", "informacion", "info"))

        self.rects_nav = []
        y_nav = 148
        paso_y = 48 if len(lista_items) > 5 else 52
        alto_item = 40 if len(lista_items) > 5 else 42

        for label, clave, icono in lista_items:
            rect = pygame.Rect(16, y_nav, self.ancho - 32, alto_item)
            self.rects_nav.append((rect, label, clave, icono))
            y_nav += paso_y

    def manejar_evento(self, evento):
        if evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
            for rect, _, clave, _ in self.rects_nav:
                if rect.collidepoint(evento.pos):
                    return clave
        return None

    def _dibujar_icono(self, superficie, tipo, cx, cy, color):
        if tipo == "home":
            pts = [
                (cx, cy - 6),
                (cx - 7, cy),
                (cx - 5, cy),
                (cx - 5, cy + 6),
                (cx + 5, cy + 6),
                (cx + 5, cy),
                (cx + 7, cy),
            ]
            pygame.draw.polygon(superficie, color, pts, width=2)
        elif tipo == "gear":
            pygame.draw.circle(superficie, color, (cx, cy), 5, width=2)
        elif tipo == "play":
            pygame.draw.polygon(superficie, color, [(cx - 4, cy - 6), (cx - 4, cy + 6), (cx + 6, cy)])
        elif tipo == "list":
            for dy in (-4, 0, 4):
                pygame.draw.line(superficie, color, (cx - 6, cy + dy), (cx + 6, cy + dy), 2)
        elif tipo == "compare":
            pygame.draw.line(superficie, color, (cx - 6, cy - 3), (cx + 6, cy - 3), 2)
            pygame.draw.line(superficie, color, (cx - 6, cy + 3), (cx + 6, cy + 3), 2)
        elif tipo == "info":
            pygame.draw.circle(superficie, color, (cx, cy), 6, width=2)
            pygame.draw.circle(superficie, color, (cx, cy - 2), 1)
            pygame.draw.line(superficie, color, (cx, cy + 1), (cx, cy + 4), 2)

    def dibujar(self, superficie, pantalla_activa):
        pygame.draw.rect(superficie, AZUL_SIDEBAR, (0, 0, self.ancho, ALTO))

        # Logotipo y marca
        pygame.draw.rect(superficie, AZUL_BOTON, (24, 28, 42, 42), border_radius=10)
        e_txt = self.fuente_brand.render("E", True, BLANCO)
        superficie.blit(e_txt, e_txt.get_rect(center=(45, 49)))

        superficie.blit(self.fuente_brand.render("EVACSIM", True, BLANCO), (76, 26))
        superficie.blit(
            self.fuente_brand_sub.render("SIMULADOR DE EVACUACIÓN", True, (148, 163, 184)),
            (76, 50),
        )

        # Opciones con estado activo y hover
        mouse_pos = pygame.mouse.get_pos()
        for rect, label, clave, icono in self.rects_nav:
            activo = clave == pantalla_activa
            hover = (not activo) and rect.collidepoint(mouse_pos)

            if activo:
                pygame.draw.rect(superficie, AZUL_ITEM_ACTIVO, rect, border_radius=8)
            elif hover:
                pygame.draw.rect(superficie, self.color_hover, rect, border_radius=8)

            color_txt = BLANCO if (activo or hover) else (186, 200, 220)
            self._dibujar_icono(superficie, icono, rect.x + 20, rect.centery, color_txt)
            superficie.blit(
                self.fuente_nav.render(label, True, color_txt),
                (rect.x + 40, rect.y + (rect.height - self.fuente_nav.get_height()) // 2),
            )

        # Pie lateral
        pygame.draw.line(superficie, (30, 58, 95), (24, ALTO - 85), (self.ancho - 24, ALTO - 85), 1)
        superficie.blit(
            self.fuente_footer.render("Proyecto académico · UNAH", True, (148, 163, 184)),
            (24, ALTO - 68),
        )
        superficie.blit(
            self.fuente_footer.render("Versión de diseño 1.0", True, (100, 116, 139)),
            (24, ALTO - 48),
        )
        
#para cargar una fuente desde windows
def cargar_fuente(tamaño, bold=False):
    candidatos = [
        Path(r"C:\Windows\Fonts\segoeui.ttf") if not bold else Path(r"C:\Windows\Fonts\segoeuib.ttf"),
        Path(r"C:\Windows\Fonts\arial.ttf") if not bold else Path(r"C:\Windows\Fonts\arialbd.ttf"),
    ]
    for ruta in candidatos:
        if ruta.exists():
            return pygame.font.Font(str(ruta), int(round(tamaño)))
    return pygame.font.SysFont("segoeui", int(round(tamaño)), bold=bold)

class Boton:
    def __init__(self, rect, texto, fuente, color=AZUL_BOTON, color_hover=AZUL_BOTON_HOVER):
        self.rect = pygame.Rect(rect)
        self.texto = texto
        self.fuente = fuente
        self.color = color
        self.color_hover = color_hover
        self.hover = False

    def manejar_evento(self, evento):
        if evento.type == pygame.MOUSEMOTION:
            self.hover = self.rect.collidepoint(evento.pos)
        elif evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
            if self.rect.collidepoint(evento.pos):
                return True
        return False

    def dibujar(self, superficie):
        color_actual = self.color_hover if self.hover else self.color
        pygame.draw.rect(superficie, color_actual, self.rect, border_radius=8)
        etiqueta = self.fuente.render(self.texto, True, BLANCO)
        rect_texto = etiqueta.get_rect(center=self.rect.center)
        superficie.blit(etiqueta, rect_texto)


class TarjetaAcceso:
    def __init__(self, rect, titulo, descripcion, destino, tipo_icono, fuentes):
        self.rect = pygame.Rect(rect)
        self.titulo = titulo
        self.descripcion = descripcion
        self.destino = destino
        self.tipo_icono = tipo_icono
        self.fuente_titulo, self.fuente_desc, self.fuente_link = fuentes
        self.hover = False
        self.link_rect = pygame.Rect(self.rect.x + 24, self.rect.bottom - 36, 110, 22)

    def manejar_evento(self, evento):
        if evento.type == pygame.MOUSEMOTION:
            self.hover = self.rect.collidepoint(evento.pos)
        elif evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
            if self.rect.collidepoint(evento.pos):
                return self.destino
        return None

    def _dibujar_icono(self, superficie, centro):
        cx, cy = centro
        pygame.draw.circle(superficie, CIRCULO_SUAVE, (cx, cy), 18)
        if self.tipo_icono == "config":
            pygame.draw.circle(superficie, AZUL_TEXTO, (cx, cy), 6, width=2)
        elif self.tipo_icono == "play":
            pts = [(cx - 4, cy - 6), (cx - 4, cy + 6), (cx + 6, cy)]
            pygame.draw.polygon(superficie, AZUL_TEXTO, pts)
        elif self.tipo_icono == "results":
            for offset_y in (-4, 0, 4):
                pygame.draw.line(superficie, AZUL_TEXTO, (cx - 5, cy + offset_y), (cx + 5, cy + offset_y), 2)

    def dibujar(self, superficie):
        borde = AZUL_BOTON if self.hover else BORDE_SUAVE
        pygame.draw.rect(superficie, BLANCO, self.rect, border_radius=12)
        pygame.draw.rect(superficie, borde, self.rect, width=1, border_radius=12)

        self._dibujar_icono(superficie, (self.rect.x + 42, self.rect.y + 42))

        txt_titulo = self.fuente_titulo.render(self.titulo, True, TEXTO_OSCURO)
        superficie.blit(txt_titulo, (self.rect.x + 24, self.rect.y + 74))

        txt_desc = self.fuente_desc.render(self.descripcion, True, TEXTO_MUTED)
        superficie.blit(txt_desc, (self.rect.x + 24, self.rect.y + 104))

        txt_link = self.fuente_link.render("Abrir sección", True, AZUL_TEXTO)
        superficie.blit(txt_link, (self.rect.x + 24, self.rect.bottom - 34))