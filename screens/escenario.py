# screens/escenario.py
import copy
import pygame
from config import (
    ALTO,
    ANCHO,
    AZUL_BOTON,
    AZUL_BOTON_HOVER,
    AZUL_SIDEBAR,
    AZUL_TEXTO,
    BANNER_AZUL,
    BLANCO,
    BORDE_PLANO,
    BORDE_SUAVE,
    FONDO_APP,
    ROJO_OBSTACULO,
    TEXTO_MUTED,
    TEXTO_OSCURO,
    VERDE_SALIDA,
    AZUL_OSCURO_BT
)
from estado_simulacion import ConfiguracionEscenario
from ui import Boton, cargar_fuente

COLOR_PUERTA_RELLENO = (253, 230, 138)
COLOR_PUERTA_BORDE = (217, 119, 6)
COLOR_PUERTA_CERRADA = (254, 215, 170)
COLOR_PASILLO_RELLENO = (241, 245, 249)
COLOR_SELECCION = (37, 99, 235)


class PantallaEscenario:
    HERRAMIENTAS = [
        ("seleccionar", "Seleccionar / mover"),
        ("sala", "+ Sala"),
        ("pasillo", "+ Pasillo"),
        ("puerta", "+ Puerta interior"),
        ("salida", "+ Salida emergencia"),
        ("obstaculo", "+ Obstáculo"),
        ("borrar", "Borrar"),
    ]

    def __init__(self, estado: ConfiguracionEscenario | None = None):
        self.estado = estado if estado is not None else ConfiguracionEscenario()
        self.cambios_pendientes = False
        self.herramienta_activa = "seleccionar"

        self.mostrar_cuadricula = True
        self.ajustar_cuadricula = True
        self.paso_grid_norm = 0.025

        # Elemento seleccionado: ("puerta" | "obstaculo" | "salida" | "zona", indice)
        self.seleccion = ("puerta", 2)
        self.arrastrando_elem = False
        self.offset_drag = (0.0, 0.0)

        self.historial = []
        self.rehacer_stack = []

        self.fuente_brand = cargar_fuente(17, bold=True)
        self.fuente_brand_sub = cargar_fuente(9, bold=True)
        self.fuente_h1 = cargar_fuente(16, bold=True)
        self.fuente_sec = cargar_fuente(17, bold=True)
        self.fuente_label = cargar_fuente(13, bold=True)
        self.fuente_texto = cargar_fuente(13)
        self.fuente_nota = cargar_fuente(11)
        self.fuente_btn = cargar_fuente(13, bold=True)

        self.top_h = 64
        self.btn_deshacer = Boton(
            rect=(ANCHO - 430, 14, 96, 36),
            texto="Deshacer",
            fuente=self.fuente_btn,
            color=AZUL_OSCURO_BT,
            color_hover=BORDE_SUAVE,
        )
        self.btn_rehacer = Boton(
            rect=(ANCHO - 326, 14, 92, 36),
            texto="Rehacer",
            fuente=self.fuente_btn,
            color=AZUL_OSCURO_BT,
            color_hover=BORDE_SUAVE,
        )
        self.btn_guardar = Boton(
            rect=(ANCHO - 226, 14, 82, 36),
            texto="Guardar",
            fuente=self.fuente_btn,
            color=AZUL_OSCURO_BT,
            color_hover=BORDE_SUAVE,
        )
        self.btn_validar = Boton(
            rect=(ANCHO - 136, 14, 120, 36),
            texto="Validar plano",
            fuente=self.fuente_btn,
            color=AZUL_BOTON,
            color_hover=AZUL_BOTON_HOVER,
        )

        self.panel_izq_w = 215
        self.panel_der_w = 275
        self.card_lienzo = pygame.Rect(
            self.panel_izq_w + 20,
            self.top_h + 18,
            ANCHO - self.panel_izq_w - self.panel_der_w - 56,
            ALTO - self.top_h - 36,
        )
        self.panel_der = pygame.Rect(
            ANCHO - self.panel_der_w - 16,
            self.top_h + 18,
            self.panel_der_w,
            ALTO - self.top_h - 36,
        )

        margen_x = 34
        margen_y = 74
        disp_w = self.card_lienzo.width - margen_x * 2
        disp_h = self.card_lienzo.height - margen_y - 44
        lado = min(disp_w, int(disp_h * 1.05))
        self.plano_rect = pygame.Rect(
            self.card_lienzo.x + (self.card_lienzo.width - lado) // 2,
            self.card_lienzo.y + margen_y,
            lado,
            lado,
        )

        self.rects_herramientas = []
        y_h = self.top_h + 46
        for clave, etiqueta in self.HERRAMIENTAS:
            self.rects_herramientas.append(
                (pygame.Rect(14, y_h, self.panel_izq_w - 28, 34), clave, etiqueta)
            )
            y_h += 40

        self.rect_chk_grid = pygame.Rect(14, y_h + 18, self.panel_izq_w - 28, 28)
        self.rect_chk_snap = pygame.Rect(14, y_h + 50, self.panel_izq_w - 28, 28)

        # Panel derecho: Ancho, Alto, Rotar / Estado
        px_d = self.panel_der.x + 18
        pw_d = self.panel_der.width - 36

        self.rect_ancho_box = pygame.Rect(px_d, self.panel_der.y + 172, pw_d, 36)
        self.btn_ancho_menos = pygame.Rect(px_d + pw_d - 64, self.rect_ancho_box.y + 4, 28, 28)
        self.btn_ancho_mas = pygame.Rect(px_d + pw_d - 30, self.rect_ancho_box.y + 4, 28, 28)

        self.rect_alto_box = pygame.Rect(px_d, self.panel_der.y + 240, pw_d, 36)
        self.btn_alto_menos = pygame.Rect(px_d + pw_d - 64, self.rect_alto_box.y + 4, 28, 28)
        self.btn_alto_mas = pygame.Rect(px_d + pw_d - 30, self.rect_alto_box.y + 4, 28, 28)

        self.btn_rotar = Boton(
            rect=(px_d, self.panel_der.y + 292, pw_d, 34),
            texto="Rotar 90° (Tecla R)",
            fuente=self.fuente_btn,
            color=AZUL_OSCURO_BT,
            color_hover=BORDE_SUAVE,
        )

        self.rect_estado_abierta = pygame.Rect(px_d, self.panel_der.y + 362, (pw_d - 8) // 2, 32)
        self.rect_estado_cerrada = pygame.Rect(
            px_d + (pw_d - 8) // 2 + 8, self.panel_der.y + 362, (pw_d - 8) // 2, 32
        )

        self.btn_duplicar = Boton(
            rect=(px_d, self.panel_der.bottom - 142, pw_d, 36),
            texto="Duplicar elemento",
            fuente=self.fuente_btn,
            color=(53, 100, 171),
            color_hover=FONDO_APP,
        )
        self.btn_eliminar = Boton(
            rect=(px_d, self.panel_der.bottom - 98, pw_d, 36),
            texto="Eliminar elemento",
            fuente=self.fuente_btn,
            color=ROJO_OBSTACULO,
            color_hover=(254, 242, 242),
        )

    def _snapshot(self):
        return {
            "salas_pasillos": copy.deepcopy(self.estado.salas_pasillos),
            "puertas": copy.deepcopy(self.estado.puertas),
            "obstaculos": copy.deepcopy(self.estado.obstaculos),
            "salidas": copy.deepcopy(self.estado.salidas),
        }

    def _registrar_cambio(self):
        self.historial.append(self._snapshot())
        if len(self.historial) > 30:
            self.historial.pop(0)
        self.rehacer_stack.clear()
        self.cambios_pendientes = True

    def _aplicar_snapshot(self, snap):
        self.estado.salas_pasillos = copy.deepcopy(snap["salas_pasillos"])
        self.estado.puertas = copy.deepcopy(snap["puertas"])
        self.estado.obstaculos = copy.deepcopy(snap["obstaculos"])
        self.estado.salidas = copy.deepcopy(snap["salidas"])
        self.estado.salidas_cantidad = len(self.estado.salidas)
        self.seleccion = None

    def _snap_val(self, val):
        if not self.ajustar_cuadricula:
            return round(val, 4)
        return round(round(val / self.paso_grid_norm) * self.paso_grid_norm, 4)

    def _norm_a_rect(self, item):
        return pygame.Rect(
            int(self.plano_rect.x + item["x"] * self.plano_rect.width),
            int(self.plano_rect.y + item["y"] * self.plano_rect.height),
            max(10, int(item["w"] * self.plano_rect.width)),
            max(8, int(item["h"] * self.plano_rect.height)),
        )

    def _buscar_elemento_en_pos(self, pos):
        # Prioriza elementos superiores (puertas, obstáculos, salidas) antes que salas/pasillos
        for idx, p in enumerate(self.estado.puertas):
            if self._norm_a_rect(p).inflate(6, 6).collidepoint(pos):
                return ("puerta", idx)
        for idx, o in enumerate(self.estado.obstaculos):
            if self._norm_a_rect(o).inflate(4, 4).collidepoint(pos):
                return ("obstaculo", idx)
        for idx, s in enumerate(self.estado.salidas):
            if self._norm_a_rect(s).inflate(6, 6).collidepoint(pos):
                return ("salida", idx)
        for idx in range(len(self.estado.salas_pasillos) - 1, -1, -1):
            z = self.estado.salas_pasillos[idx]
            if self._norm_a_rect(z).collidepoint(pos):
                return ("zona", idx)
        return None

    def _obtener_item_seleccionado(self):
        if not self.seleccion:
            return None
        tipo, idx = self.seleccion
        lista = {
            "puerta": self.estado.puertas,
            "obstaculo": self.estado.obstaculos,
            "salida": self.estado.salidas,
            "zona": self.estado.salas_pasillos,
        }.get(tipo, [])
        if 0 <= idx < len(lista):
            return lista[idx]
        return None

    def _rotar_seleccionado(self):
        if not self.seleccion:
            return

        tipo, _ = self.seleccion

        if tipo not in ("puerta", "obstaculo", "salida"):
            return

        item = self._obtener_item_seleccionado()

        if not item:
            return

        self._registrar_cambio()

        # Conservar el centro original del elemento.
        cx = item["x"] + item["w"] / 2
        cy = item["y"] + item["h"] / 2

        # Intercambiar ancho y alto: rotación de 90 grados.
        nuevo_w = item["h"]
        nuevo_h = item["w"]

        # Mantener las dimensiones resultantes.
        item["w"] = round(nuevo_w, 4)
        item["h"] = round(nuevo_h, 4)

        # Recalcular la posición conservando el centro.
        item["x"] = round(cx - nuevo_w / 2, 4)
        item["y"] = round(cy - nuevo_h / 2, 4)

        # Limitar la posición para mantener el elemento dentro del plano.
        item["x"] = max(0.02, min(0.98 - item["w"], item["x"]))
        item["y"] = max(0.04, min(0.96 - item["h"], item["y"]))
        

    def _eliminar_seleccionado(self):
        item = self._obtener_item_seleccionado()
        if not item or not self.seleccion:
            return
        self._registrar_cambio()
        tipo, idx = self.seleccion
        if tipo == "puerta":
            self.estado.puertas.pop(idx)
        elif tipo == "obstaculo":
            self.estado.obstaculos.pop(idx)
        elif tipo == "salida":
            self.estado.salidas.pop(idx)
        elif tipo == "zona":
            self.estado.salas_pasillos.pop(idx)
        self.seleccion = None

    def _sincronizar_a_estado(self):
        self.estado.salidas_cantidad = len(self.estado.salidas)
        self.estado.es_editado = True
        self.cambios_pendientes = False

    def manejar_evento(self, evento):
        if self.btn_deshacer.manejar_evento(evento) and self.historial:
            self.rehacer_stack.append(self._snapshot())
            self._aplicar_snapshot(self.historial.pop())
            self.cambios_pendientes = True
            return None

        if self.btn_rehacer.manejar_evento(evento) and self.rehacer_stack:
            self.historial.append(self._snapshot())
            self._aplicar_snapshot(self.rehacer_stack.pop())
            self.cambios_pendientes = True
            return None

        if self.btn_guardar.manejar_evento(evento):
            self._sincronizar_a_estado()
            return None

        if self.btn_validar.manejar_evento(evento):
            self._sincronizar_a_estado()
            return "configuracion"

        if self.btn_duplicar.manejar_evento(evento):
            item = self._obtener_item_seleccionado()
            if item and self.seleccion:
                self._registrar_cambio()
                tipo, _ = self.seleccion
                copia = copy.deepcopy(item)
                copia["x"] = min(0.85, round(copia["x"] + 0.03, 4))
                copia["y"] = min(0.85, round(copia["y"] + 0.03, 4))
                if tipo == "puerta":
                    copia["id"] = f"P-{len(self.estado.puertas) + 1:02d}"
                    self.estado.puertas.append(copia)
                    self.seleccion = ("puerta", len(self.estado.puertas) - 1)
                elif tipo == "obstaculo":
                    copia["id"] = f"O-{len(self.estado.obstaculos) + 1:02d}"
                    self.estado.obstaculos.append(copia)
                    self.seleccion = ("obstaculo", len(self.estado.obstaculos) - 1)
                elif tipo == "salida":
                    copia["id"] = f"S-{len(self.estado.salidas) + 1:02d}"
                    copia["label"] = f"SALIDA {len(self.estado.salidas) + 1}"
                    self.estado.salidas.append(copia)
                    self.seleccion = ("salida", len(self.estado.salidas) - 1)
                elif tipo == "zona":
                    es_pasillo = copia.get("tipo") == "pasillo"
                    prefijo = "PAS" if es_pasillo else "SALA"
                    n_tipo = sum(1 for z in self.estado.salas_pasillos if z.get("tipo") == copia.get("tipo")) + 1
                    copia["id"] = f"{prefijo}-{n_tipo}"
                    self.estado.salas_pasillos.append(copia)
                    self.seleccion = ("zona", len(self.estado.salas_pasillos) - 1)
            return None

        if self.btn_eliminar.manejar_evento(evento):
            self._eliminar_seleccionado()
            return None

        if self.seleccion and self.seleccion[0] in ("puerta", "obstaculo", "salida"):
            if self.btn_rotar.manejar_evento(evento):
                self._rotar_seleccionado()
                return None

        if evento.type == pygame.KEYDOWN:
            if evento.key in (pygame.K_DELETE, pygame.K_BACKSPACE):
                self._eliminar_seleccionado()
            elif evento.key == pygame.K_r:
                self._rotar_seleccionado()

        if evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
            pos = evento.pos

            for rect, clave, _ in self.rects_herramientas:
                if rect.collidepoint(pos):
                    self.herramienta_activa = clave
                    return None

            if self.rect_chk_grid.collidepoint(pos):
                self.mostrar_cuadricula = not self.mostrar_cuadricula
                return None

            if self.rect_chk_snap.collidepoint(pos):
                self.ajustar_cuadricula = not self.ajustar_cuadricula
                return None

            item_sel = self._obtener_item_seleccionado()
            if item_sel and self.seleccion:
                tipo_sel, _ = self.seleccion
                paso_dim = 0.025 if tipo_sel == "zona" else 0.015
                if self.btn_ancho_menos.collidepoint(pos):
                    self._registrar_cambio()
                    item_sel["w"] = max(0.02, round(item_sel["w"] - paso_dim, 4))
                    return None
                if self.btn_ancho_mas.collidepoint(pos):
                    self._registrar_cambio()
                    max_w = 0.85 if tipo_sel == "zona" else 0.30
                    item_sel["w"] = min(max_w, round(item_sel["w"] + paso_dim, 4))
                    return None

                if self.btn_alto_menos.collidepoint(pos):
                    self._registrar_cambio()
                    item_sel["h"] = max(0.015, round(item_sel["h"] - paso_dim, 4))
                    return None
                if self.btn_alto_mas.collidepoint(pos):
                    self._registrar_cambio()
                    max_h = 0.70 if tipo_sel == "zona" else 0.30
                    item_sel["h"] = min(max_h, round(item_sel["h"] + paso_dim, 4))
                    return None

                if tipo_sel == "puerta":
                    if self.rect_estado_abierta.collidepoint(pos) and not item_sel.get("abierta", True):
                        self._registrar_cambio()
                        item_sel["abierta"] = True
                        return None
                    if self.rect_estado_cerrada.collidepoint(pos) and item_sel.get("abierta", True):
                        self._registrar_cambio()
                        item_sel["abierta"] = False
                        return None

            if self.plano_rect.collidepoint(pos):
                nx = (pos[0] - self.plano_rect.x) / self.plano_rect.width
                ny = (pos[1] - self.plano_rect.y) / self.plano_rect.height

                if self.herramienta_activa == "seleccionar":
                    encontrado = self._buscar_elemento_en_pos(pos)
                    self.seleccion = encontrado
                    if encontrado:
                        self._registrar_cambio()
                        tipo, idx = encontrado
                        elem = (
                            self.estado.puertas[idx]
                            if tipo == "puerta"
                            else self.estado.obstaculos[idx]
                            if tipo == "obstaculo"
                            else self.estado.salidas[idx]
                            if tipo == "salida"
                            else self.estado.salas_pasillos[idx]
                        )
                        self.arrastrando_elem = True
                        self.offset_drag = (nx - elem["x"], ny - elem["y"])

                elif self.herramienta_activa in ("sala", "pasillo"):
                    self._registrar_cambio()
                    es_pasillo = self.herramienta_activa == "pasillo"
                    w_z = 0.45 if es_pasillo else 0.24
                    h_z = 0.14 if es_pasillo else 0.20
                    n_tipo = sum(1 for z in self.estado.salas_pasillos if z.get("tipo") == self.herramienta_activa) + 1
                    nueva_z = {
                        "id": f"{'PAS' if es_pasillo else 'SALA'}-{n_tipo}",
                        "tipo": self.herramienta_activa,
                        "x": self._snap_val(max(0.04, min(0.94 - w_z, nx - w_z / 2))),
                        "y": self._snap_val(max(0.08, min(0.92 - h_z, ny - h_z / 2))),
                        "w": w_z,
                        "h": h_z,
                    }
                    self.estado.salas_pasillos.append(nueva_z)
                    self.seleccion = ("zona", len(self.estado.salas_pasillos) - 1)
                    self.herramienta_activa = "seleccionar"

                elif self.herramienta_activa == "puerta":
                    self._registrar_cambio()
                    w_p, h_p = 0.055, 0.025
                    nueva_p = {
                        "id": f"P-{len(self.estado.puertas) + 1:02d}",
                        "x": self._snap_val(max(0.04, min(0.90 - w_p, nx - w_p / 2))),
                        "y": self._snap_val(max(0.10, min(0.90 - h_p, ny - h_p / 2))),
                        "w": w_p,
                        "h": h_p,
                        "abierta": True,
                    }
                    self.estado.puertas.append(nueva_p)
                    self.seleccion = ("puerta", len(self.estado.puertas) - 1)
                    self.herramienta_activa = "seleccionar"

                elif self.herramienta_activa == "obstaculo":
                    self._registrar_cambio()
                    w_o, h_o = 0.11, 0.05
                    nuevo_o = {
                        "id": f"O-{len(self.estado.obstaculos) + 1:02d}",
                        "x": self._snap_val(max(0.06, min(0.86 - w_o, nx - w_o / 2))),
                        "y": self._snap_val(max(0.14, min(0.88 - h_o, ny - h_o / 2))),
                        "w": w_o,
                        "h": h_o,
                    }
                    self.estado.obstaculos.append(nuevo_o)
                    self.seleccion = ("obstaculo", len(self.estado.obstaculos) - 1)
                    self.herramienta_activa = "seleccionar"

                elif self.herramienta_activa == "salida":
                    self._registrar_cambio()
                    w_s, h_s = 0.08, 0.016
                    nueva_s = {
                        "id": f"S-{len(self.estado.salidas) + 1:02d}",
                        "x": self._snap_val(max(0.06, min(0.86 - w_s, nx - w_s / 2))),
                        "y": self._snap_val(max(0.14, min(0.88 - h_s, ny - h_s / 2))),
                        "w": w_s,
                        "h": h_s,
                        "label": f"SALIDA {len(self.estado.salidas) + 1}",
                    }
                    self.estado.salidas.append(nueva_s)
                    self.seleccion = ("salida", len(self.estado.salidas) - 1)
                    self.herramienta_activa = "seleccionar"

                elif self.herramienta_activa == "borrar":
                    encontrado = self._buscar_elemento_en_pos(pos)
                    if encontrado:
                        self.seleccion = encontrado
                        self._eliminar_seleccionado()

        elif evento.type == pygame.MOUSEMOTION and self.arrastrando_elem and self.seleccion:
            elem = self._obtener_item_seleccionado()
            if elem and self.plano_rect.collidepoint(evento.pos):
                nx = (evento.pos[0] - self.plano_rect.x) / self.plano_rect.width
                ny = (evento.pos[1] - self.plano_rect.y) / self.plano_rect.height
                nuevo_x = max(0.02, min(0.98 - elem["w"], nx - self.offset_drag[0]))
                nuevo_y = max(0.04, min(0.96 - elem["h"], ny - self.offset_drag[1]))
                elem["x"] = self._snap_val(nuevo_x)
                elem["y"] = self._snap_val(nuevo_y)

        elif evento.type == pygame.MOUSEBUTTONUP and evento.button == 1:
            self.arrastrando_elem = False

        return None

    def actualizar(self, dt):
        pass

    def _dibujar_barra_superior(self, superficie):
        pygame.draw.rect(superficie, AZUL_SIDEBAR, (0, 0, ANCHO, self.top_h))

        pygame.draw.rect(superficie, AZUL_BOTON, (20, 13, 38, 38), border_radius=8)
        e_txt = self.fuente_brand.render("E", True, BLANCO)
        superficie.blit(e_txt, e_txt.get_rect(center=(39, 32)))

        superficie.blit(self.fuente_brand.render("EVACSIM", True, BLANCO), (68, 12))
        superficie.blit(
            self.fuente_brand_sub.render("EDITOR DE ESCENARIO", True, (148, 163, 184)),
            (68, 34),
        )

        pygame.draw.line(superficie, (30, 58, 95), (215, 16), (215, self.top_h - 16), 1)
        superficie.blit(self.fuente_h1.render("Edificio de una planta", True, BLANCO), (235, 13))
        estado_txt = "Cambios sin validar" if self.cambios_pendientes else "Sincronizado con configuración"
        superficie.blit(self.fuente_nota.render(estado_txt, True, (148, 163, 184)), (235, 35))

        self.btn_deshacer.dibujar(superficie)
        self.btn_rehacer.dibujar(superficie)
        self.btn_guardar.dibujar(superficie)
        self.btn_validar.dibujar(superficie)

    #para dibujar pequeños iconos en el panel de herramientas
    def _dibujar_icono_herramienta(self, superficie, tipo, cx, cy, color):
        # 1. Seleccionar / mover: Flecha/puntero de cursor inclinado (estilo image_4.png)
        if tipo == "seleccionar":
            pts = [
                (cx - 5, cy - 8),
                (cx + 6, cy + 3),
                (cx + 1, cy + 4),
                (cx + 4, cy + 9),
                (cx + 2, cy + 10),
                (cx - 1, cy + 5),
                (cx - 5, cy + 8),
            ]
            pygame.draw.polygon(superficie, color, pts, width=2)

        # 2. Sala: Habitacion o cuadrícula pequeña con un pequeño '+' (image_4.png, image_6.png)
        elif tipo == "sala":
            # Dibujar cuadrícula base (habitación compartimentada)
            r_sala = pygame.Rect(cx - 7, cy - 6, 11, 11)
            pygame.draw.rect(superficie, color, r_sala, width=2, border_radius=1)
            pygame.draw.line(superficie, color, (cx - 7, cy - 1), (cx + 4, cy - 1), 1)
            pygame.draw.line(superficie, color, (cx - 2, cy - 6), (cx - 2, cy + 5), 1)

            # Pequeño '+' en la esquina inferior derecha
            px_m, py_m = cx + 6, cy + 3
            pygame.draw.line(superficie, color, (px_m - 3, py_m), (px_m + 3, py_m), 1)
            pygame.draw.line(superficie, color, (px_m, py_m - 3), (px_m, py_m + 3), 1)

        # 3. Pasillo: Dos líneas horizontales con un pequeño '+'
        elif tipo == "pasillo":
            # Línea superior e inferior de pasillo alargado
            pygame.draw.line(superficie, color, (cx - 7, cy - 4), (cx + 3, cy - 4), 2)
            pygame.draw.line(superficie, color, (cx - 7, cy + 3), (cx + 3, cy + 3), 2)

            # Pequeño '+' en la esquina inferior derecha
            px_m, py_m = cx + 7, cy + 2
            pygame.draw.line(superficie, color, (px_m - 3, py_m), (px_m + 3, py_m), 1)
            pygame.draw.line(superficie, color, (px_m, py_m - 3), (px_m, py_m + 3), 1)

        # 4. Puerta interior: Rectángulo ámbar/naranja igual al del plano + '+'
        elif tipo == "puerta":
            r_puerta = pygame.Rect(cx - 8, cy - 3, 13, 6)
            pygame.draw.rect(superficie, (253, 230, 138), r_puerta, border_radius=1)
            pygame.draw.rect(superficie, (217, 119, 6), r_puerta, width=2, border_radius=1)

            # Pequeño '+' a la derecha
            px_m, py_m = cx + 8, cy + 2
            pygame.draw.line(superficie, color, (px_m - 2, py_m), (px_m + 2, py_m), 1)
            pygame.draw.line(superficie, color, (px_m, py_m - 2), (px_m, py_m + 2), 1)

        # 5. Salida emergencia: Cuadrado verde con flecha y pequeño '+' (image_4.png)
        elif tipo == "salida":
            r_box = pygame.Rect(cx - 7, cy - 5, 11, 10)
            pygame.draw.rect(superficie, VERDE_SALIDA, r_box, width=1, border_radius=1)

            # Flecha blanca hacia la derecha
            pygame.draw.line(superficie, VERDE_SALIDA, (cx - 5, cy), (cx + 1, cy), 2)
            pygame.draw.polygon(
                superficie,
                VERDE_SALIDA,
                [(cx - 1, cy - 3), (cx + 2, cy), (cx - 1, cy + 3)],
            )

            # Pequeño '+' en la esquina inferior derecha
            px_m, py_m = cx + 7, cy + 3
            pygame.draw.line(superficie, color, (px_m - 2, py_m), (px_m + 2, py_m), 1)
            pygame.draw.line(superficie, color, (px_m, py_m - 2), (px_m, py_m + 2), 1)

        # 6. Obstáculo: Caja rectangular roja con pequeño '+'
        elif tipo == "obstaculo":
            r_obs = pygame.Rect(cx - 7, cy - 4, 11, 7)
            pygame.draw.rect(superficie, (254, 202, 202), r_obs, border_radius=1)
            pygame.draw.rect(superficie, ROJO_OBSTACULO, r_obs, width=1, border_radius=1)

            # Pequeño '+' en la esquina inferior derecha
            px_m, py_m = cx + 7, cy + 2
            pygame.draw.line(superficie, color, (px_m - 3, py_m), (px_m + 3, py_m), 1)
            pygame.draw.line(superficie, color, (px_m, py_m - 3), (px_m, py_m + 3), 1)

        # 7. Borrar: 'X' roja (image_4.png)
        elif tipo == "borrar":
            pygame.draw.line(superficie, ROJO_OBSTACULO, (cx - 6, cy - 6), (cx + 4, cy + 4), 2)
            pygame.draw.line(superficie, ROJO_OBSTACULO, (cx + 4, cy - 6), (cx - 6, cy + 4), 2)
    
    #panel de herramientas
    def _dibujar_panel_izquierdo(self, superficie):
        panel_rect = pygame.Rect(0, self.top_h, self.panel_izq_w, ALTO - self.top_h)
        pygame.draw.rect(superficie, BLANCO, panel_rect)
        pygame.draw.line(
            superficie, BORDE_SUAVE, (self.panel_izq_w, self.top_h), (self.panel_izq_w, ALTO), 1
        )

        superficie.blit(
            self.fuente_nota.render("HERRAMIENTAS", True, TEXTO_MUTED),
            (16, self.top_h + 20),
        )

        mouse_pos = pygame.mouse.get_pos()
        for rect, clave, etiqueta in self.rects_herramientas:
            activa = self.herramienta_activa == clave
            hover = (not activa) and rect.collidepoint(mouse_pos)

            if activa:
                pygame.draw.rect(superficie, BANNER_AZUL, rect, border_radius=8)
                pygame.draw.rect(superficie, AZUL_BOTON, rect, width=1, border_radius=8)
            elif hover:
                pygame.draw.rect(superficie, FONDO_APP, rect, border_radius=8)

            color_t = AZUL_TEXTO if activa else TEXTO_OSCURO

            # Dibujar el icono descriptivo de la herramienta
            self._dibujar_icono_herramienta(
                superficie, clave, rect.x + 16, rect.centery, color_t
            )

            # Desplazar la etiqueta de texto 42px a la derecha para dejar espacio al icono
            txt = self.fuente_label.render(etiqueta, True, color_t)
            superficie.blit(txt, (rect.x + 42, rect.centery - txt.get_height() // 2))

        # Resto del panel izquierdo (VISTA, checkboxes, tamaño de celda, etc.)
        y_vista = self.rects_herramientas[-1][0].bottom + 5
        superficie.blit(self.fuente_nota.render("VISTA", True, TEXTO_MUTED), (16, y_vista))

        for rect, marcada, texto_chk in [
            (self.rect_chk_grid, self.mostrar_cuadricula, "Mostrar cuadrícula"),
            (self.rect_chk_snap, self.ajustar_cuadricula, "Ajustar a cuadrícula"),
        ]:
            pygame.draw.rect(superficie, FONDO_APP, rect, border_radius=6)
            box = pygame.Rect(rect.x + 8, rect.centery - 7, 14, 14)
            pygame.draw.rect(
                superficie, AZUL_BOTON if marcada else BLANCO, box, border_radius=3
            )
            pygame.draw.rect(superficie, BORDE_SUAVE, box, width=1, border_radius=3)
            superficie.blit(
                self.fuente_nota.render(texto_chk, True, TEXTO_OSCURO), (rect.x + 28, rect.y + 7)
            )

        superficie.blit(
            self.fuente_nota.render("Atajo: R rotar · Supr borrar", True, TEXTO_MUTED),
            (16, self.rect_chk_snap.bottom + 14),
        )

    def _dibujar_plano(self, superficie):
        pygame.draw.rect(superficie, BLANCO, self.card_lienzo, border_radius=12)
        pygame.draw.rect(superficie, BORDE_SUAVE, self.card_lienzo, width=1, border_radius=12)

        superficie.blit(
            self.fuente_sec.render("Área de trabajo", True, TEXTO_OSCURO),
            (self.card_lienzo.x + 22, self.card_lienzo.y + 18),
        )
        superficie.blit(
            self.fuente_nota.render(
                "Edita salas, pasillos, puertas, salidas y obstáculos. Pulsa 'Validar plano' para aplicar.",
                True,
                TEXTO_MUTED,
            ),
            (self.card_lienzo.x + 22, self.card_lienzo.y + 42),
        )

        pygame.draw.rect(superficie, FONDO_APP, self.plano_rect, border_radius=10)
        pygame.draw.rect(superficie, BORDE_SUAVE, self.plano_rect, width=1, border_radius=10)

        if self.mostrar_cuadricula:
            paso_px = max(12, int(self.paso_grid_norm * self.plano_rect.width))
            color_grid = (226, 232, 240)
            for gx in range(self.plano_rect.x + paso_px, self.plano_rect.right, paso_px):
                pygame.draw.line(superficie, color_grid, (gx, self.plano_rect.y + 1), (gx, self.plano_rect.bottom - 1), 1)
            for gy in range(self.plano_rect.y + paso_px, self.plano_rect.bottom, paso_px):
                pygame.draw.line(superficie, color_grid, (self.plano_rect.x + 1, gy), (self.plano_rect.right - 1, gy), 1)

        # Salas y pasillos
        for idx, z in enumerate(self.estado.salas_pasillos):
            r_z = self._norm_a_rect(z)
            relleno = COLOR_PASILLO_RELLENO if z.get("tipo") == "pasillo" else BLANCO
            pygame.draw.rect(superficie, relleno, r_z, border_radius=3)
            pygame.draw.rect(superficie, BORDE_PLANO, r_z, width=2, border_radius=3)
            etq = self.fuente_nota.render(z.get("id", ""), True, TEXTO_MUTED)
            superficie.blit(etq, (r_z.x + 6, r_z.y + 4))
            if self.seleccion == ("zona", idx):
                pygame.draw.rect(superficie, COLOR_SELECCION, r_z.inflate(4, 4), width=2, border_radius=5)

        # Puertas internas
        # Puertas internas
        pad_p = 4
        for idx, p in enumerate(self.estado.puertas):
            base_p = self._norm_a_rect(p)
            r_p = pygame.Rect(
                base_p.x - pad_p,
                base_p.y - pad_p,
                base_p.width + pad_p * 2,
                base_p.height + pad_p * 2,
            )
            relleno = COLOR_PUERTA_RELLENO if p.get("abierta", True) else COLOR_PUERTA_CERRADA
            pygame.draw.rect(superficie, relleno, r_p, border_radius=2)
            pygame.draw.rect(superficie, COLOR_PUERTA_BORDE, r_p, width=2, border_radius=2)
            if self.seleccion == ("puerta", idx):
                pygame.draw.rect(superficie, COLOR_SELECCION, r_p.inflate(6, 6), width=2, border_radius=4)

        # Obstáculos bloqueantes
        for idx, o in enumerate(self.estado.obstaculos):
            r_o = self._norm_a_rect(o)
            pygame.draw.rect(superficie, (254, 202, 202), r_o, border_radius=3)
            pygame.draw.rect(superficie, ROJO_OBSTACULO, r_o, width=2, border_radius=3)
            if self.seleccion == ("obstaculo", idx):
                pygame.draw.rect(superficie, COLOR_SELECCION, r_o.inflate(6, 6), width=2, border_radius=5)

        # Salidas de emergencia
        for idx, s in enumerate(self.estado.salidas):
            r_s = self._norm_a_rect(s)
            pygame.draw.rect(superficie, VERDE_SALIDA, r_s, border_radius=2)
            if self.seleccion == ("salida", idx):
                pygame.draw.rect(superficie, COLOR_SELECCION, r_s.inflate(6, 6), width=2, border_radius=4)
            lbl = self.fuente_nota.render(s.get("label", "SALIDA"), True, VERDE_SALIDA)
            superficie.blit(lbl, (r_s.x, r_s.bottom + 4))

        n_salas = sum(1 for z in self.estado.salas_pasillos if z.get("tipo") == "sala")
        n_pas = sum(1 for z in self.estado.salas_pasillos if z.get("tipo") == "pasillo")
        pie_y = self.plano_rect.bottom + 12
        superficie.blit(
            self.fuente_nota.render(
                f"Salas: {n_salas} · Pasillos: {n_pas} · Puertas: {len(self.estado.puertas)} · Obstáculos: {len(self.estado.obstaculos)} · Salidas: {len(self.estado.salidas)}",
                True,
                TEXTO_MUTED,
            ),
            (self.card_lienzo.x + 22, pie_y),
        )

    def _dibujar_panel_derecho(self, superficie):
        pygame.draw.rect(superficie, BLANCO, self.panel_der, border_radius=12)
        pygame.draw.rect(superficie, BORDE_SUAVE, self.panel_der, width=1, border_radius=12)

        px = self.panel_der.x + 18
        pw = self.panel_der.width - 36

        superficie.blit(self.fuente_sec.render("Propiedades", True, TEXTO_OSCURO), (px, self.panel_der.y + 18))
        superficie.blit(
            self.fuente_nota.render("Ajusta el elemento seleccionado en el plano.", True, TEXTO_MUTED),
            (px, self.panel_der.y + 42),
        )

        item = self._obtener_item_seleccionado()
        box_sel = pygame.Rect(px, self.panel_der.y + 72, pw, 56)
        pygame.draw.rect(superficie, FONDO_APP, box_sel, border_radius=8)

        if item and self.seleccion:
            tipo, _ = self.seleccion
            if tipo == "zona":
                etiqueta_tipo = "Pasillo" if item.get("tipo") == "pasillo" else "Sala"
            else:
                etiqueta_tipo = {
                    "puerta": "Puerta interior",
                    "obstaculo": "Obstáculo bloqueante",
                    "salida": "Salida de emergencia",
                }[tipo]

            superficie.blit(
                self.fuente_label.render("Elemento seleccionado", True, TEXTO_OSCURO),
                (px + 12, box_sel.y + 9),
            )
            superficie.blit(
                self.fuente_nota.render(f"{etiqueta_tipo} · ID {item.get('id', '-')}", True, TEXTO_MUTED),
                (px + 12, box_sel.y + 29),
            )

            # Ancho
            superficie.blit(self.fuente_label.render("Ancho", True, TEXTO_OSCURO), (px, self.panel_der.y + 148))
            pygame.draw.rect(superficie, FONDO_APP, self.rect_ancho_box, border_radius=8)
            pygame.draw.rect(superficie, BORDE_SUAVE, self.rect_ancho_box, width=1, border_radius=8)
            ancho_m = round(item["w"] * 20.0, 2)
            superficie.blit(
                self.fuente_texto.render(f"{ancho_m:.2f} m", True, TEXTO_OSCURO),
                (self.rect_ancho_box.x + 12, self.rect_ancho_box.y + 9),
            )
            for btn, signo in [(self.btn_ancho_menos, "-"), (self.btn_ancho_mas, "+")]:
                pygame.draw.rect(superficie, BLANCO, btn, border_radius=6)
                pygame.draw.rect(superficie, BORDE_SUAVE, btn, width=1, border_radius=6)
                s_t = self.fuente_btn.render(signo, True, TEXTO_OSCURO)
                superficie.blit(s_t, s_t.get_rect(center=btn.center))

            # Alto
            superficie.blit(self.fuente_label.render("Alto", True, TEXTO_OSCURO), (px, self.panel_der.y + 216))
            pygame.draw.rect(superficie, FONDO_APP, self.rect_alto_box, border_radius=8)
            pygame.draw.rect(superficie, BORDE_SUAVE, self.rect_alto_box, width=1, border_radius=8)
            alto_m = round(item["h"] * 20.0, 2)
            superficie.blit(
                self.fuente_texto.render(f"{alto_m:.2f} m", True, TEXTO_OSCURO),
                (self.rect_alto_box.x + 12, self.rect_alto_box.y + 9),
            )
            for btn, signo in [(self.btn_alto_menos, "-"), (self.btn_alto_mas, "+")]:
                pygame.draw.rect(superficie, BLANCO, btn, border_radius=6)
                pygame.draw.rect(superficie, BORDE_SUAVE, btn, width=1, border_radius=6)
                s_t = self.fuente_btn.render(signo, True, TEXTO_OSCURO)
                superficie.blit(s_t, s_t.get_rect(center=btn.center))

            if tipo in ("puerta", "obstaculo", "salida"):
                self.btn_rotar.dibujar(superficie)

            if tipo == "puerta":
                superficie.blit(self.fuente_label.render("Estado", True, TEXTO_OSCURO), (px, self.panel_der.y + 338))
                abierta = item.get("abierta", True)
                pygame.draw.rect(
                    superficie,
                    (220, 252, 231) if abierta else FONDO_APP,
                    self.rect_estado_abierta,
                    border_radius=6,
                )
                pygame.draw.rect(
                    superficie,
                    VERDE_SALIDA if abierta else BORDE_SUAVE,
                    self.rect_estado_abierta,
                    width=1,
                    border_radius=6,
                )
                t_ab = self.fuente_nota.render("● Abierta", True, (22, 101, 52) if abierta else TEXTO_MUTED)
                superficie.blit(t_ab, t_ab.get_rect(center=self.rect_estado_abierta.center))

                pygame.draw.rect(
                    superficie,
                    (254, 243, 199) if not abierta else FONDO_APP,
                    self.rect_estado_cerrada,
                    border_radius=6,
                )
                pygame.draw.rect(
                    superficie,
                    COLOR_PUERTA_BORDE if not abierta else BORDE_SUAVE,
                    self.rect_estado_cerrada,
                    width=1,
                    border_radius=6,
                )
                t_ce = self.fuente_nota.render(
                    "Cerrada", True, COLOR_PUERTA_BORDE if not abierta else TEXTO_MUTED
                )
                superficie.blit(t_ce, t_ce.get_rect(center=self.rect_estado_cerrada.center))

            self.btn_duplicar.dibujar(superficie)
            self.btn_eliminar.dibujar(superficie)
        else:
            superficie.blit(
                self.fuente_label.render("Sin selección", True, TEXTO_OSCURO),
                (px + 12, box_sel.y + 9),
            )
            superficie.blit(
                self.fuente_nota.render("Haz clic en un elemento del plano.", True, TEXTO_MUTED),
                (px + 12, box_sel.y + 29),
            )

    def dibujar(self, superficie):
        superficie.fill(FONDO_APP)
        self._dibujar_barra_superior(superficie)
        self._dibujar_panel_izquierdo(superficie)
        self._dibujar_plano(superficie)
        self._dibujar_panel_derecho(superficie)