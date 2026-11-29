# ui.py
import pygame
from pathlib import Path
from config import (
    AZUL_BOTON,
    AZUL_BOTON_HOVER,
    AZUL_TEXTO,
    BLANCO,
    BORDE_SUAVE,
    CIRCULO_SUAVE,
    TEXTO_MUTED,
    TEXTO_OSCURO,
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