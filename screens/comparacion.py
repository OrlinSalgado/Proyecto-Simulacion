# screens/comparacion.py
import pygame
from config import (
    ALTO,
    ANCHO,
    AZUL_BOTON,
    AZUL_TEXTO,
    BLANCO,
    BORDE_SUAVE,
    CIRCULO_SUAVE,
    FONDO_APP,
    ROJO_OBSTACULO,
    TEXTO_MUTED,
    TEXTO_OSCURO,
    TEXTO_SECUNDARIO,
)
from estado_simulacion import ConfiguracionEscenario
from ui import BarraLateral, cargar_fuente


class PantallaComparacion:
    def __init__(self, estado: ConfiguracionEscenario | None = None, pantalla_simulacion=None):
        self.estado = estado if estado is not None else ConfiguracionEscenario()
        self.sim = pantalla_simulacion

        self.fuente_h1 = cargar_fuente(28, bold=True)
        self.fuente_sub = cargar_fuente(14)
        self.fuente_sec = cargar_fuente(18, bold=True)
        self.fuente_label = cargar_fuente(13)
        self.fuente_bold = cargar_fuente(14, bold=True)
        self.fuente_badge = cargar_fuente(16, bold=True)
        self.fuente_nota = cargar_fuente(12)

        self.sidebar = BarraLateral(ancho=240, incluir_informacion=False)
        self.sidebar_w = self.sidebar.ancho

        x_main = self.sidebar_w + 28
        w_main = ANCHO - x_main - 28

        self.card_selector = pygame.Rect(x_main, 100, w_main, 82)
        self.btn_sel_a = pygame.Rect(self.card_selector.right - 292, self.card_selector.centery - 20, 130, 40)
        self.btn_sel_b = pygame.Rect(self.card_selector.right - 150, self.card_selector.centery - 20, 130, 40)

        gap_cards = 20
        w_card_esc = (w_main - gap_cards) // 2
        y_cards = self.card_selector.bottom + 16
        self.card_esc_a = pygame.Rect(x_main, y_cards, w_card_esc, 104)
        self.card_esc_b = pygame.Rect(x_main + w_card_esc + gap_cards, y_cards, w_card_esc, 104)

        y_tabla = y_cards + 104 + 16
        h_tabla = ALTO - y_tabla - 20
        self.card_tabla = pygame.Rect(x_main, y_tabla, w_main, h_tabla)

        self.idx_a = 0
        self.idx_b = 1
        self.escenarios = []
        self.refrescar_desde_estado()

    def _fmt_tiempo(self, segundos):
        total = max(0, int(segundos))
        horas = total // 3600
        mins = (total % 3600) // 60
        segs = total % 60
        return f"{horas:02d}:{mins:02d}:{segs:02d}"

    def _fmt_diff_tiempo(self, seg_b, seg_a):
        diff = int(seg_b) - int(seg_a)
        signo = "-" if diff < 0 else ("+" if diff > 0 else "")
        adiff = abs(diff)
        horas = adiff // 3600
        mins = (adiff % 3600) // 60
        segs = adiff % 60
        if horas > 0:
            return f"{signo}{horas:02d}:{mins:02d}:{segs:02d}"
        return f"{signo}{mins:02d}:{segs:02d}"

    def _escenarios_ejemplo(self):
        return [
            {
                "nombre": "Escenario A",
                "subtitulo": "1 salida · 50 personas · Ejemplo base",
                "estado_txt": "Simulación completada",
                "completada": True,
                "tiempo_total": 370.0,
                "tiempo_promedio": 185.0,
                "evacuados": 50,
                "total": 50,
                "congestion_lbl": "Alta",
                "congestion_nivel": 2,
            },
            {
                "nombre": "Escenario B",
                "subtitulo": "2 salidas · 50 personas · Ejemplo alternativo",
                "estado_txt": "Simulación completada",
                "completada": True,
                "tiempo_total": 272.0,
                "tiempo_promedio": 126.0,
                "evacuados": 50,
                "total": 50,
                "congestion_lbl": "Moderada",
                "congestion_nivel": 1,
            },
        ]

    def refrescar_desde_estado(self):
        if self.sim is not None and hasattr(self.sim, "registrar_corrida_si_aplica"):
            self.sim.registrar_corrida_si_aplica()

        hist = list(getattr(self.sim, "historial_corridas", [])) if self.sim is not None else []
        if len(hist) >= 2:
            self.escenarios = hist
        elif len(hist) == 1:
            ejemplos = self._escenarios_ejemplo()
            self.escenarios = [hist[0], ejemplos[1]]
        else:
            self.escenarios = self._escenarios_ejemplo()

        self.idx_a = max(0, min(self.idx_a, len(self.escenarios) - 1))
        self.idx_b = max(0, min(self.idx_b, len(self.escenarios) - 1))
        if len(self.escenarios) >= 2 and self.idx_a == self.idx_b:
            self.idx_b = (self.idx_a + 1) % len(self.escenarios)

    def manejar_evento(self, evento):
        destino = self.sidebar.manejar_evento(evento)
        if destino:
            return destino

        if evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
            if self.btn_sel_a.collidepoint(evento.pos) and self.escenarios:
                self.idx_a = (self.idx_a + 1) % len(self.escenarios)
                return None
            if self.btn_sel_b.collidepoint(evento.pos) and self.escenarios:
                self.idx_b = (self.idx_b + 1) % len(self.escenarios)
                return None
            if self.card_esc_a.collidepoint(evento.pos) and self.escenarios:
                self.idx_a = (self.idx_a + 1) % len(self.escenarios)
                return None
            if self.card_esc_b.collidepoint(evento.pos) and self.escenarios:
                self.idx_b = (self.idx_b + 1) % len(self.escenarios)
                return None

        return None

    def actualizar(self, dt):
        pass

    def _dibujar_encabezado(self, superficie):
        x_main = self.sidebar_w + 28
        superficie.blit(
            self.fuente_h1.render("Comparación de escenarios", True, TEXTO_OSCURO),
            (x_main, 20),
        )
        superficie.blit(
            self.fuente_sub.render(
                "Evalúa cómo los cambios en el diseño y parámetros afectan la evacuación.",
                True,
                TEXTO_SECUNDARIO,
            ),
            (x_main, 56),
        )

        badge_cx = ANCHO - 165
        pygame.draw.circle(superficie, CIRCULO_SUAVE, (badge_cx, 42), 18)
        u_txt = self.fuente_bold.render("U", True, AZUL_TEXTO)
        superficie.blit(u_txt, u_txt.get_rect(center=(badge_cx, 42)))
        superficie.blit(
            self.fuente_bold.render("Equipo de proyecto", True, TEXTO_OSCURO),
            (badge_cx + 28, 33),
        )

    def _dibujar_selector(self, superficie, esc_a, esc_b):
        r = self.card_selector
        pygame.draw.rect(superficie, BLANCO, r, border_radius=12)
        pygame.draw.rect(superficie, BORDE_SUAVE, r, width=1, border_radius=12)

        superficie.blit(
            self.fuente_sec.render("Comparar simulaciones", True, TEXTO_OSCURO),
            (r.x + 22, r.y + 16),
        )
        superficie.blit(
            self.fuente_nota.render(
                "Haz clic en los botones o tarjetas para alternar entre escenarios ejecutados.",
                True,
                TEXTO_MUTED,
            ),
            (r.x + 22, r.y + 44),
        )

        for btn_rect, titulo_btn, col_borde in (
            (self.btn_sel_a, esc_a["nombre"], AZUL_BOTON),
            (self.btn_sel_b, esc_b["nombre"], (22, 163, 74)),
        ):
            pygame.draw.rect(superficie, BLANCO, btn_rect, border_radius=8)
            pygame.draw.rect(superficie, col_borde, btn_rect, width=2, border_radius=8)
            lbl = self.fuente_bold.render(titulo_btn, True, TEXTO_OSCURO)
            superficie.blit(lbl, lbl.get_rect(center=btn_rect.center))

    def _dibujar_tarjeta_escenario(self, superficie, rect, esc, letra, color_badge):
        pygame.draw.rect(superficie, BLANCO, rect, border_radius=12)
        pygame.draw.rect(superficie, BORDE_SUAVE, rect, width=1, border_radius=12)

        badge_rect = pygame.Rect(rect.x + 18, rect.y + 18, 36, 36)
        pygame.draw.rect(superficie, color_badge, badge_rect, border_radius=8)
        b_txt = self.fuente_badge.render(letra, True, BLANCO)
        superficie.blit(b_txt, b_txt.get_rect(center=badge_rect.center))

        tx = badge_rect.right + 14
        superficie.blit(
            self.fuente_sec.render(esc["nombre"], True, TEXTO_OSCURO),
            (tx, rect.y + 16),
        )
        superficie.blit(
            self.fuente_nota.render(esc["subtitulo"], True, TEXTO_MUTED),
            (tx, rect.y + 44),
        )

        col_estado = (22, 101, 52) if esc["completada"] else (217, 119, 6)
        superficie.blit(
            self.fuente_bold.render(esc["estado_txt"], True, col_estado),
            (tx, rect.y + 68),
        )

    def _construir_filas_y_conclusion(self, a, b):
        filas = []

        # 1. Tiempo total (menor es mejor)
        diff_t_txt = self._fmt_diff_tiempo(b["tiempo_total"], a["tiempo_total"])
        if int(b["tiempo_total"]) < int(a["tiempo_total"]):
            col_t = (22, 163, 74)
        elif int(b["tiempo_total"]) > int(a["tiempo_total"]):
            col_t = ROJO_OBSTACULO
        else:
            diff_t_txt, col_t = "Igual", TEXTO_OSCURO
        filas.append(("Tiempo total", self._fmt_tiempo(a["tiempo_total"]), self._fmt_tiempo(b["tiempo_total"]), diff_t_txt, col_t))

        # 2. Tiempo promedio (menor es mejor)
        diff_p_txt = self._fmt_diff_tiempo(b["tiempo_promedio"], a["tiempo_promedio"])
        if int(b["tiempo_promedio"]) < int(a["tiempo_promedio"]):
            col_p = (22, 163, 74)
        elif int(b["tiempo_promedio"]) > int(a["tiempo_promedio"]):
            col_p = ROJO_OBSTACULO
        else:
            diff_p_txt, col_p = "Igual", TEXTO_OSCURO
        filas.append(("Tiempo promedio", self._fmt_tiempo(a["tiempo_promedio"]), self._fmt_tiempo(b["tiempo_promedio"]), diff_p_txt, col_p))

        # 3. Personas evacuadas
        ev_a = f"{a['evacuados']} / {a['total']}"
        ev_b = f"{b['evacuados']} / {b['total']}"
        if b["evacuados"] > a["evacuados"]:
            diff_e_txt, col_e = f"+{b['evacuados'] - a['evacuados']}", (22, 163, 74)
        elif b["evacuados"] < a["evacuados"]:
            diff_e_txt, col_e = f"{b['evacuados'] - a['evacuados']}", ROJO_OBSTACULO
        else:
            diff_e_txt, col_e = "Igual", TEXTO_OSCURO
        filas.append(("Personas evacuadas", ev_a, ev_b, diff_e_txt, col_e))

        # 4. Congestión máxima
        na = a.get("congestion_nivel", 0)
        nb = b.get("congestion_nivel", 0)
        if nb < na:
            diff_c_txt, col_c = "Mejora", (22, 163, 74)
        elif nb > na:
            diff_c_txt, col_c = "Mayor", ROJO_OBSTACULO
        else:
            diff_c_txt, col_c = "Igual", TEXTO_OSCURO
        filas.append(("Congestión máxima", a["congestion_lbl"], b["congestion_lbl"], diff_c_txt, col_c))

        # Conclusión resumida
        if int(b["tiempo_total"]) < int(a["tiempo_total"]):
            conclusion = (
                f"Conclusión: {b['nombre']} reduce el tiempo total en {abs(int(b['tiempo_total']) - int(a['tiempo_total']))} s frente a {a['nombre']}."
            )
        elif int(b["tiempo_total"]) > int(a["tiempo_total"]):
            conclusion = (
                f"Conclusión: {a['nombre']} evacúa más rápido ({abs(int(b['tiempo_total']) - int(a['tiempo_total']))} s menos) que {b['nombre']}."
            )
        else:
            conclusion = f"Conclusión: {a['nombre']} y {b['nombre']} registran el mismo tiempo total de evacuación."

        return filas, conclusion

    def _dibujar_tabla(self, superficie, esc_a, esc_b):
        r = self.card_tabla
        pygame.draw.rect(superficie, BLANCO, r, border_radius=12)
        pygame.draw.rect(superficie, BORDE_SUAVE, r, width=1, border_radius=12)

        x = r.x + 22
        w = r.width - 44
        y = r.y + 16

        superficie.blit(
            self.fuente_sec.render("Comparación de indicadores", True, TEXTO_OSCURO),
            (x, y),
        )
        superficie.blit(
            self.fuente_nota.render(
                "Diferencia calculada de Escenario B respecto a Escenario A.",
                True,
                TEXTO_MUTED,
            ),
            (x, y + 26),
        )

        filas, conclusion = self._construir_filas_y_conclusion(esc_a, esc_b)

        tabla_top = y + 54
        header_h = 34
        col_w = w // 4
        pygame.draw.rect(superficie, (248, 250, 252), (x, tabla_top, w, header_h), border_radius=6)

        headers = ["Indicador", esc_a["nombre"], esc_b["nombre"], "Diferencia"]
        for i, h_txt in enumerate(headers):
            ht = self.fuente_bold.render(h_txt, True, TEXTO_OSCURO)
            superficie.blit(ht, (x + i * col_w + 14, tabla_top + (header_h - ht.get_height()) // 2))

        fila_y = tabla_top + header_h + 6
        fila_h = 36
        for ind, va, vb, vdiff, col_diff in filas:
            if fila_y + fila_h > r.bottom - 44:
                break
            pygame.draw.rect(superficie, BLANCO, (x, fila_y, w, fila_h), border_radius=6)
            pygame.draw.rect(superficie, (241, 245, 249), (x, fila_y, w, fila_h), width=1, border_radius=6)

            valores = [
                (ind, TEXTO_OSCURO, True),
                (va, TEXTO_OSCURO, False),
                (vb, TEXTO_OSCURO, False),
                (vdiff, col_diff, True),
            ]
            for i, (txt_v, col_v, es_bold) in enumerate(valores):
                fuente = self.fuente_bold if es_bold else self.fuente_label
                surf_v = fuente.render(txt_v, True, col_v)
                superficie.blit(surf_v, (x + i * col_w + 14, fila_y + (fila_h - surf_v.get_height()) // 2))

            fila_y += fila_h + 5

        banner_conc = pygame.Rect(x, r.bottom - 38, w, 28)
        pygame.draw.rect(superficie, (239, 246, 255), banner_conc, border_radius=6)
        c_surf = self.fuente_bold.render(conclusion, True, AZUL_TEXTO)
        superficie.blit(c_surf, (banner_conc.x + 12, banner_conc.centery - c_surf.get_height() // 2))

    def dibujar(self, superficie):
        superficie.fill(FONDO_APP)
        self.sidebar.dibujar(superficie, "comparacion")
        self._dibujar_encabezado(superficie)

        esc_a = self.escenarios[self.idx_a]
        esc_b = self.escenarios[self.idx_b]

        self._dibujar_selector(superficie, esc_a, esc_b)
        self._dibujar_tarjeta_escenario(superficie, self.card_esc_a, esc_a, "A", AZUL_BOTON)
        self._dibujar_tarjeta_escenario(superficie, self.card_esc_b, esc_b, "B", (22, 163, 74))
        self._dibujar_tabla(superficie, esc_a, esc_b)