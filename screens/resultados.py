# screens/resultados.py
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
    VERDE_SALIDA,
)
from estado_simulacion import ConfiguracionEscenario
from ui import BarraLateral, cargar_fuente, Boton


class PantallaResultados:
    def __init__(self, estado: ConfiguracionEscenario | None = None, pantalla_simulacion=None):
        self.estado = estado if estado is not None else ConfiguracionEscenario()
        self.sim = pantalla_simulacion

        self.fuente_h1 = cargar_fuente(28, bold=True)
        self.fuente_sub = cargar_fuente(14)
        self.fuente_sec = cargar_fuente(18, bold=True)
        self.fuente_label = cargar_fuente(13)
        self.fuente_bold = cargar_fuente(14, bold=True)
        self.fuente_kpi = cargar_fuente(26, bold=True)
        self.fuente_pct = cargar_fuente(28, bold=True)
        self.fuente_nota = cargar_fuente(12)
        self.fuente_mini = cargar_fuente(11)

        self.sidebar = BarraLateral(ancho=240, incluir_informacion=False)
        self.sidebar_w = self.sidebar.ancho

        x_main = self.sidebar_w + 28
        w_main = ANCHO - x_main - 28

        self.card_banner = pygame.Rect(x_main, 102, w_main, 86)

        gap_kpi = 18
        w_kpi = (w_main - gap_kpi * 3) // 4
        y_kpi = self.card_banner.bottom + 18
        self.kpi_rects = [
            pygame.Rect(x_main + i * (w_kpi + gap_kpi), y_kpi, w_kpi, 114)
            for i in range(4)
        ]

        gap_inf = 20
        y_inf = y_kpi + 114 + 18
        h_inf = ALTO - y_inf - 24
        w_graf = int((w_main - gap_inf) * 0.65)
        w_res = w_main - gap_inf - w_graf

        self.card_grafica = pygame.Rect(x_main, y_inf, w_graf, h_inf)
        self.card_resumen = pygame.Rect(x_main + w_graf + gap_inf, y_inf, w_res, h_inf)
        
        #boton comparar resultados
        btn_x = self.card_resumen.x + 22
        btn_w = self.card_resumen.width - 44
        btn_y = self.card_resumen.bottom - 74
        self.btn_comparar = Boton(
            rect=(btn_x, btn_y, btn_w, 38),
            texto="Comparar con resultados anteriores",
            fuente=self.fuente_bold,
            color=AZUL_BOTON,
            color_hover=(29, 78, 216),
        )

        self.resumen_datos = {}
        self.refrescar_desde_estado()

    def _fmt_mm_ss(self, segundos):
        total = max(0, int(segundos))
        horas = total // 3600
        mins = (total % 3600) // 60
        segs = total % 60
        return f"{horas:02d}:{mins:02d}:{segs:02d}"

    def _fmt_m_ss_corto(self, segundos):
        return self._fmt_mm_ss(segundos)

    def refrescar_desde_estado(self):
        if self.sim is not None and getattr(self.sim, "agentes", None) is not None:
            total = len(self.sim.agentes)
            evacuados = sum(1 for a in self.sim.agentes if a.get("evacuado"))
            pendientes = max(0, total - evacuados)
            tiempo_total = float(getattr(self.sim, "tiempo_transcurrido", 0.0))
            tiempos = sorted(float(t) for t in getattr(self.sim, "tiempos_evacuacion", []))
            prom = (sum(tiempos) / len(tiempos)) if tiempos else 0.0
            por_salida = dict(getattr(self.sim, "evacuaciones_por_salida", {}))
            cong_lbl = getattr(self.sim, "congestion_max_lbl", "Baja")
            cong_nivel = getattr(self.sim, "congestion_max_nivel", 0)
        else:
            total = max(1, int(getattr(self.estado, "cantidad_personas", 50)))
            evacuados = total
            pendientes = 0
            tiempo_total = 272.0
            tiempos = [tiempo_total * (i / total) for i in range(1, total + 1)]
            prom = sum(tiempos) / len(tiempos)
            por_salida = {"Salida 1": total // 2 + total % 2, "Salida 2": total // 2}
            cong_lbl = "Baja"
            cong_nivel = 0

        pct = int(round((evacuados / total) * 100)) if total > 0 else 0
        completada = total > 0 and pendientes == 0

        if cong_nivel >= 2 or cong_lbl == "Alta":
            cong_lbl, cong_sub, cong_col = "Alta", "Pico de alta carga", ROJO_OBSTACULO
        elif cong_nivel == 1 or cong_lbl == "Moderada":
            cong_lbl, cong_sub, cong_col = "Moderada", "Pico en flujo / accesos", (217, 119, 6)
        else:
            cong_lbl, cong_sub, cong_col = "Baja", "Flujo fluido con A*", (22, 101, 52)

        serie = [(0.0, 0)]
        for idx, t_ev in enumerate(tiempos, start=1):
            serie.append((min(t_ev, tiempo_total if tiempo_total > 0 else t_ev), idx))
        if tiempo_total > 0 and (not serie or serie[-1][0] < tiempo_total):
            serie.append((tiempo_total, evacuados))

        if not por_salida and self.estado.salidas:
            for idx, s in enumerate(self.estado.salidas):
                lbl = s.get("label", f"Salida {idx + 1}").title()
                por_salida[lbl] = evacuados if idx == 0 and len(self.estado.salidas) == 1 else 0

        observacion = (
            "La evacuación finalizó sin personas pendientes."
            if completada
            else f"Quedaron {pendientes} personas pendientes al momento del reporte."
        )

        self.resumen_datos = {
            "titulo_escenario": (
                "Escenario editado · Edificio de una planta"
                if getattr(self.estado, "es_editado", False)
                else "Escenario A · Edificio de una planta"
            ),
            "sub_escenario": (
                f"{total} personas · {len(self.estado.salidas)} salidas · "
                f"{self.estado.velocidad_base:.1f} m/s de velocidad base · Ruta A*"
            ),
            "estado_badge": "Simulación completada" if completada else "Simulación en curso / pausa",
            "completada": completada,
            "tiempo_total_txt": self._fmt_mm_ss(tiempo_total),
            "evacuados_txt": f"{evacuados} / {total}",
            "pct_txt": f"{int((evacuados / total) * 100) if total > 0 else 0}%",
            "proporcion": (evacuados / total) if total > 0 else 0.0,
            "prom_txt": self._fmt_mm_ss(prom),
            "cong_lbl": cong_lbl,
            "cong_sub": cong_sub,
            "cong_col": cong_col,
            "serie": serie,
            "tiempo_total_seg": max(1.0, tiempo_total),
            "total": max(1, total),
            "por_salida": por_salida,
            "observacion": observacion,
        }

    def manejar_evento(self, evento):
        destino = self.sidebar.manejar_evento(evento)
        if destino:
            return destino

        if self.btn_comparar.manejar_evento(evento):
            if self.sim is not None and hasattr(self.sim, "registrar_corrida_si_aplica"):
                self.sim.registrar_corrida_si_aplica()
            return "comparacion"

        return None

    def actualizar(self, dt):
        pass

    def _dibujar_encabezado(self, superficie):
        x_main = self.sidebar_w + 28
        superficie.blit(
            self.fuente_h1.render("Resultados de la simulación", True, TEXTO_OSCURO),
            (x_main, 20),
        )
        superficie.blit(
            self.fuente_sub.render(
                "Resumen del comportamiento del escenario ejecutado.",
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

    def _dibujar_banner(self, superficie):
        r = self.card_banner
        pygame.draw.rect(superficie, BLANCO, r, border_radius=12)
        pygame.draw.rect(superficie, BORDE_SUAVE, r, width=1, border_radius=12)

        d = self.resumen_datos
        superficie.blit(
            self.fuente_sec.render(d["titulo_escenario"], True, TEXTO_OSCURO),
            (r.x + 24, r.y + 18),
        )
        superficie.blit(
            self.fuente_sub.render(d["sub_escenario"], True, TEXTO_MUTED),
            (r.x + 24, r.y + 48),
        )

        pill_w = 210
        pill_h = 40
        pill = pygame.Rect(r.right - pill_w - 24, r.centery - pill_h // 2, pill_w, pill_h)
        fondo_pill = (240, 253, 244) if d["completada"] else (255, 251, 235)
        col_pill = (22, 101, 52) if d["completada"] else (180, 83, 9)
        pygame.draw.rect(superficie, fondo_pill, pill, border_radius=10)
        lbl = self.fuente_bold.render(d["estado_badge"], True, col_pill)
        superficie.blit(lbl, lbl.get_rect(center=pill.center))

    def _dibujar_kpis(self, superficie):
        d = self.resumen_datos
        tarjetas = [
            ("Tiempo total", d["tiempo_total_txt"], "Duración de la evacuación", AZUL_BOTON),
            ("Personas evacuadas", d["evacuados_txt"], f"{d['pct_txt']} de ocupantes", (22, 163, 74)),
            ("Tiempo promedio", d["prom_txt"], "Por persona evacuada", AZUL_BOTON),
            ("Congestión máxima", d["cong_lbl"], d["cong_sub"], d["cong_col"]),
        ]

        for rect, (titulo, valor, sub, col_val) in zip(self.kpi_rects, tarjetas):
            pygame.draw.rect(superficie, BLANCO, rect, border_radius=12)
            pygame.draw.rect(superficie, BORDE_SUAVE, rect, width=1, border_radius=12)

            superficie.blit(self.fuente_label.render(titulo, True, TEXTO_MUTED), (rect.x + 18, rect.y + 16))
            superficie.blit(self.fuente_kpi.render(valor, True, col_val), (rect.x + 18, rect.y + 44))
            superficie.blit(self.fuente_nota.render(sub, True, TEXTO_MUTED), (rect.x + 18, rect.y + 82))

    def _dibujar_grafica(self, superficie):
        r = self.card_grafica
        pygame.draw.rect(superficie, BLANCO, r, border_radius=12)
        pygame.draw.rect(superficie, BORDE_SUAVE, r, width=1, border_radius=12)

        superficie.blit(
            self.fuente_sec.render("Personas evacuadas a lo largo del tiempo", True, TEXTO_OSCURO),
            (r.x + 24, r.y + 20),
        )
        superficie.blit(
            self.fuente_nota.render("Cantidad acumulada de personas", True, TEXTO_MUTED),
            (r.x + 24, r.y + 46),
        )

        plot_x = r.x + 68
        plot_y = r.y + 84
        plot_w = r.width - 104
        plot_h = r.height - 134

        if plot_w <= 20 or plot_h <= 20:
            return

        d = self.resumen_datos
        max_y = max(5, d["total"])
        max_t = max(1.0, d["tiempo_total_seg"])

        # Líneas horizontales y etiquetas del eje Y
        for frac in (0.0, 0.25, 0.5, 0.75, 1.0):
            val_y = int(round(max_y * frac))
            yy = int(plot_y + plot_h * (1.0 - frac))
            pygame.draw.line(superficie, (241, 245, 249), (plot_x, yy), (plot_x + plot_w, yy), 1)
            etq = self.fuente_mini.render(str(val_y), True, TEXTO_MUTED)
            superficie.blit(etq, (plot_x - etq.get_width() - 10, yy - etq.get_height() // 2))

        # Ejes principales
        pygame.draw.line(superficie, BORDE_SUAVE, (plot_x, plot_y), (plot_x, plot_y + plot_h), 1)
        pygame.draw.line(superficie, BORDE_SUAVE, (plot_x, plot_y + plot_h), (plot_x + plot_w, plot_y + plot_h), 1)

        # Etiquetas del eje X
        ticks_t = [0.0, max_t * 0.25, max_t * 0.5, max_t * 0.75, max_t]
        for idx_t, t_val in enumerate(ticks_t):
            frac_x = t_val / max_t
            xx = int(plot_x + frac_x * plot_w)
            lbl_t = self._fmt_m_ss_corto(t_val)
            surf_t = self.fuente_mini.render(lbl_t, True, TEXTO_MUTED)
            superficie.blit(surf_t, (xx - surf_t.get_width() // 2, plot_y + plot_h + 10))

        eje_x_lbl = self.fuente_nota.render("Tiempo transcurrido", True, TEXTO_MUTED)
        superficie.blit(
            eje_x_lbl,
            (plot_x + plot_w // 2 - eje_x_lbl.get_width() // 2, plot_y + plot_h + 28),
        )

        # Curva acumulada
        pts = []
        for t_pt, c_pt in d["serie"]:
            px = int(plot_x + min(1.0, max(0.0, t_pt / max_t)) * plot_w)
            py = int(plot_y + (1.0 - min(1.0, max(0.0, c_pt / max_y))) * plot_h)
            pts.append((px, py))

        if len(pts) >= 2:
            pygame.draw.lines(superficie, AZUL_BOTON, False, pts, 3)
        for pt in pts:
            pygame.draw.circle(superficie, AZUL_BOTON, pt, 4)

    def _dibujar_resumen(self, superficie):
        r = self.card_resumen
        pygame.draw.rect(superficie, BLANCO, r, border_radius=12)
        pygame.draw.rect(superficie, BORDE_SUAVE, r, width=1, border_radius=12)

        d = self.resumen_datos
        x = r.x + 22
        w = r.width - 44
        y = r.y + 20

        superficie.blit(self.fuente_sec.render("Resumen de evacuación", True, TEXTO_OSCURO), (x, y))
        superficie.blit(self.fuente_nota.render("Estado final", True, TEXTO_MUTED), (x, y + 36))

        barra_y = y + 58
        pygame.draw.rect(superficie, BORDE_SUAVE, (x, barra_y, w, 10), border_radius=5)
        ancho_ok = int(w * max(0.0, min(1.0, d["proporcion"])))
        if ancho_ok > 0:
            pygame.draw.rect(superficie, (22, 163, 74), (x, barra_y, ancho_ok, 10), border_radius=5)

        superficie.blit(self.fuente_pct.render(d["pct_txt"], True, (22, 163, 74)), (x, barra_y + 20))
        superficie.blit(self.fuente_nota.render("Personas evacuadas", True, TEXTO_MUTED), (x, barra_y + 54))

        sep1_y = barra_y + 82
        pygame.draw.line(superficie, BORDE_SUAVE, (x, sep1_y), (x + w, sep1_y), 1)

        y_sal = sep1_y + 16
        for nombre_sal, cant in d["por_salida"].items():
            superficie.blit(self.fuente_bold.render(nombre_sal, True, TEXTO_OSCURO), (x, y_sal))
            c_txt = self.fuente_bold.render(f"{cant} personas", True, TEXTO_OSCURO)
            superficie.blit(c_txt, (x + w - c_txt.get_width(), y_sal))
            y_sal += 30

        sep2_y = max(sep1_y + 82, y_sal + 8)
        pygame.draw.line(superficie, BORDE_SUAVE, (x, sep2_y), (x + w, sep2_y), 1)

        superficie.blit(self.fuente_bold.render("Observación", True, TEXTO_OSCURO), (x, sep2_y + 14))
        superficie.blit(self.fuente_nota.render(d["observacion"], True, TEXTO_MUTED), (x, sep2_y + 38))

        #boton
        self.btn_comparar.dibujar(superficie)

    def dibujar(self, superficie):
        superficie.fill(FONDO_APP)
        self.sidebar.dibujar(superficie, "resultados")
        self._dibujar_encabezado(superficie)
        self._dibujar_banner(superficie)
        self._dibujar_kpis(superficie)
        self._dibujar_grafica(superficie)
        self._dibujar_resumen(superficie)