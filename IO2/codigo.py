import sys
import math
import heapq
import pygame
from pygame.locals import *

# -------------------------------
# Constantes y configuración
# -------------------------------
ANCHO_CELDA = 30
FILAS = 25
COLUMNAS = 25
ANCHO_GRILLA = COLUMNAS * ANCHO_CELDA
ALTO_GRILLA = FILAS * ANCHO_CELDA
ANCHO_PANEL = 460  # más ancho para evitar solapamiento
ANCHO_VENTANA = ANCHO_GRILLA + ANCHO_PANEL
ALTO_VENTANA = ALTO_GRILLA

# Colores
COLOR_FONDO = (30, 30, 40)
COLOR_GRILLA = (80, 80, 90)
COLOR_NODO_ACTIVO = (100, 150, 250)
COLOR_NODO_INACTIVO = (80, 80, 90)
COLOR_NODO_INICIO = (50, 200, 50)
COLOR_NODO_FIN = (200, 50, 50)
COLOR_ARISTA_NORMAL = (160, 160, 180)
COLOR_ARISTA_ESPECIAL = (230, 140, 40)
COLOR_RUTA_ROJO = (220, 40, 40)
COLOR_RUTA_VERDE = (40, 220, 40)
COLOR_TEXTO = (240, 240, 240)
COLOR_PANEL = (45, 45, 55)
COLOR_BOTON = (70, 70, 90)
COLOR_BOTON_HOVER = (100, 100, 120)
COLOR_INPUT = (60, 60, 80)
COLOR_INPUT_ACTIVO = (90, 90, 110)
COLOR_POPUP = (50, 50, 70)
COLOR_FILA_PAR = (55, 55, 65)
COLOR_FILA_IMPAR = (45, 45, 55)
COLOR_SECCION = (38, 38, 48)

FUENTE = None


# -------------------------------
# Estructuras de datos
# -------------------------------
class Conexion:
    letra_actual = ord('a')

    def __init__(self, nodo1, nodo2, tipo, peso_ida=1.0, peso_vuelta=1.0):
        self.nodo1 = nodo1
        self.nodo2 = nodo2
        self.tipo = tipo
        self.peso_ida = peso_ida
        self.peso_vuelta = peso_vuelta
        self.letra = chr(Conexion.letra_actual)
        Conexion.letra_actual += 1

    @classmethod
    def reset_letras(cls):
        cls.letra_actual = ord('a')


class TextInput:
    def __init__(self, rect, texto_inicial="", solo_numeros=True):
        self.rect = pygame.Rect(rect)
        self.texto = str(texto_inicial)
        self.activo = False
        self.solo_numeros = solo_numeros
        self.fuente = FUENTE

    def manejar_evento(self, evento):
        if evento.type == MOUSEBUTTONDOWN:
            self.activo = self.rect.collidepoint(evento.pos)
            return True if self.activo else False
        if self.activo and evento.type == KEYDOWN:
            if evento.key == K_RETURN:
                self.activo = False
            elif evento.key == K_BACKSPACE:
                self.texto = self.texto[:-1]
            else:
                if self.solo_numeros:
                    if evento.unicode.isdigit() or (evento.unicode == '.' and '.' not in self.texto):
                        self.texto += evento.unicode
                else:
                    self.texto += evento.unicode
            return True
        return False

    def get_valor(self):
        try:
            return float(self.texto) if self.texto else 0.0
        except:
            return 0.0

    def set_valor(self, valor):
        self.texto = f"{valor:.2f}"

    def dibujar(self, superficie):
        color = COLOR_INPUT_ACTIVO if self.activo else COLOR_INPUT
        pygame.draw.rect(superficie, color, self.rect, border_radius=4)
        pygame.draw.rect(superficie, (120, 120, 140), self.rect, 2, border_radius=4)
        txt_superf = self.fuente.render(self.texto, True, COLOR_TEXTO)
        superficie.blit(txt_superf, (self.rect.x + 5, self.rect.y + 5))


class PopupInput:
    def __init__(self, titulo, label1="Peso ida:", label2="Peso vuelta:"):
        self.titulo = titulo
        self.label1 = label1
        self.label2 = label2
        self.valor1 = "1.0"
        self.valor2 = "1.0"
        self.activo = True
        self.ancho = 400
        self.alto = 160
        self.x = (ANCHO_VENTANA - self.ancho) // 2
        self.y = (ALTO_VENTANA - self.alto) // 2
        self.rect = pygame.Rect(self.x, self.y, self.ancho, self.alto)
        rect1 = pygame.Rect(self.x + 150, self.y + 45, 210, 28)
        rect2 = pygame.Rect(self.x + 150, self.y + 85, 210, 28)
        self.input1 = TextInput(rect1, self.valor1, True)
        self.input2 = TextInput(rect2, self.valor2, True)
        self.input1.activo = True
        self.btn_ok = pygame.Rect(self.x + 90, self.y + 120, 100, 28)
        self.btn_cancel = pygame.Rect(self.x + 210, self.y + 120, 100, 28)
        self.resultado = None

    def manejar_evento(self, evento):
        if not self.activo:
            return False
        self.input1.manejar_evento(evento)
        self.input2.manejar_evento(evento)
        if evento.type == MOUSEBUTTONDOWN and evento.button == 1:
            if self.btn_ok.collidepoint(evento.pos):
                try:
                    ida = float(self.input1.texto) if self.input1.texto else 0.0
                    vuelta = float(self.input2.texto) if self.input2.texto else 0.0
                    if ida > 0 and vuelta > 0:
                        self.resultado = (ida, vuelta)
                        self.activo = False
                except:
                    pass
            elif self.btn_cancel.collidepoint(evento.pos):
                self.resultado = None
                self.activo = False
        return True

    def dibujar(self, superficie):
        if not self.activo:
            return
        s = pygame.Surface((ANCHO_VENTANA, ALTO_VENTANA), pygame.SRCALPHA)
        s.fill((0, 0, 0, 180))
        superficie.blit(s, (0, 0))
        pygame.draw.rect(superficie, COLOR_POPUP, self.rect, border_radius=10)
        pygame.draw.rect(superficie, (200, 200, 220), self.rect, 2, border_radius=10)
        tit = FUENTE.render(self.titulo, True, COLOR_TEXTO)
        superficie.blit(tit, (self.x + 10, self.y + 10))
        lbl1 = FUENTE.render(self.label1, True, COLOR_TEXTO)
        lbl2 = FUENTE.render(self.label2, True, COLOR_TEXTO)
        superficie.blit(lbl1, (self.x + 10, self.y + 48))
        superficie.blit(lbl2, (self.x + 10, self.y + 88))
        self.input1.dibujar(superficie)
        self.input2.dibujar(superficie)
        pygame.draw.rect(superficie, (70, 130, 70), self.btn_ok, border_radius=5)
        pygame.draw.rect(superficie, (130, 70, 70), self.btn_cancel, border_radius=5)
        txt_ok = FUENTE.render("OK", True, (255, 255, 255))
        txt_cancel = FUENTE.render("Cancel", True, (255, 255, 255))
        superficie.blit(txt_ok, (self.btn_ok.x + 35, self.btn_ok.y + 5))
        superficie.blit(txt_cancel, (self.btn_cancel.x + 25, self.btn_cancel.y + 5))


# -------------------------------
# Clase principal
# -------------------------------
class GestorMovilidad:
    def __init__(self):
        pygame.init()
        self.pantalla = pygame.display.set_mode((ANCHO_VENTANA, ALTO_VENTANA))
        pygame.display.set_caption("Movilidad Urbana - Ruta Crítica Dinámica")
        global FUENTE
        FUENTE = pygame.font.SysFont("Arial", 16)
        self.fuente_peq = pygame.font.SysFont("Arial", 13)
        self.fuente_titulo = pygame.font.SysFont("Arial", 18, bold=True)
        self.reloj = pygame.time.Clock()
        self.corriendo = True

        # Nodos
        self.nodos = {}
        self.proximo_id_nodo = 1
        self.nodo_inicio = None
        self.nodo_fin = None

        self.conexiones = []
        self.modo_conexion = None
        self.menu_contextual = None
        self.mensaje_temporal = None
        self.arrastrando_nodo = None

        # Scrolls
        self.scroll_nodes = 0
        self.scroll_conex = 0
        self.arrastrando_scroll_nodes = False
        self.arrastrando_scroll_conex = False

        self.inputs_ida = []
        self.inputs_vuelta = []
        self.actualizar_inputs()

        self.popup = None
        self.nodo_origen_pendiente = None

        self.ruta_optima = []
        self.costo_ruta = 0.0

        # Geometría del panel
        self.alto_fila_nodos = 26
        self.alto_fila_conex = 55
        self.area_nodos_y = 180
        self.area_nodos_altura = 120
        self.area_conex_y = 330
        self.area_conex_altura = ALTO_VENTANA - self.area_conex_y - 10

    def actualizar_inputs(self):
        self.inputs_ida = []
        self.inputs_vuelta = []
        for idx, conn in enumerate(self.conexiones):
            rect_ida = pygame.Rect(ANCHO_GRILLA + 10, 0, 65, 24)
            rect_vuelta = pygame.Rect(ANCHO_GRILLA + 90, 0, 65, 24)
            inp_ida = TextInput(rect_ida, str(conn.peso_ida), True)
            inp_vuelta = TextInput(rect_vuelta, str(conn.peso_vuelta), True)
            self.inputs_ida.append(inp_ida)
            self.inputs_vuelta.append(inp_vuelta)

    def obtener_nombre_nodo(self, nodo):
        if nodo in self.nodos:
            return self.nodos[nodo]['nombre']
        return "?"

    def agregar_nodo(self, fila, col, activo=True, es_inicio=False, es_fin=False):
        if (fila, col) not in self.nodos:
            nombre = f"N{self.proximo_id_nodo}"
            self.nodos[(fila, col)] = {
                'activo': activo,
                'nombre': nombre,
                'id': self.proximo_id_nodo
            }
            self.proximo_id_nodo += 1
            if es_inicio:
                self.nodo_inicio = (fila, col)
            if es_fin:
                self.nodo_fin = (fila, col)
            return True
        return False

    def mover_nodo(self, nodo_origen, nueva_fila, nueva_col):
        if (nueva_fila, nueva_col) in self.nodos:
            return False
        datos = self.nodos.pop(nodo_origen)
        nuevo_nodo = (nueva_fila, nueva_col)
        self.nodos[nuevo_nodo] = datos
        for conn in self.conexiones:
            if conn.nodo1 == nodo_origen:
                conn.nodo1 = nuevo_nodo
            if conn.nodo2 == nodo_origen:
                conn.nodo2 = nuevo_nodo
        if self.nodo_inicio == nodo_origen:
            self.nodo_inicio = nuevo_nodo
        if self.nodo_fin == nodo_origen:
            self.nodo_fin = nuevo_nodo
        self.recalcular_ruta()
        return True

    def toggle_activo_nodo(self, nodo):
        if nodo in self.nodos:
            self.nodos[nodo]['activo'] = not self.nodos[nodo]['activo']
            self.recalcular_ruta()

    def establecer_inicio(self, nodo):
        if nodo in self.nodos and self.nodos[nodo]['activo']:
            self.nodo_inicio = nodo
            self.recalcular_ruta()
            return True
        return False

    def establecer_fin(self, nodo):
        if nodo in self.nodos and self.nodos[nodo]['activo']:
            self.nodo_fin = nodo
            self.recalcular_ruta()
            return True
        return False

    def limpiar_inicio_fin(self):
        self.nodo_inicio = None
        self.nodo_fin = None
        self.recalcular_ruta()

    def agregar_conexion(self, nodo1, nodo2, tipo, peso_ida, peso_vuelta):
        if nodo1 == nodo2:
            return False
        if nodo1 not in self.nodos or nodo2 not in self.nodos:
            return False
        if not (self.nodos[nodo1]['activo'] and self.nodos[nodo2]['activo']):
            return False
        for c in self.conexiones:
            if (c.nodo1 == nodo1 and c.nodo2 == nodo2) or (c.nodo1 == nodo2 and c.nodo2 == nodo1):
                return False
        nueva = Conexion(nodo1, nodo2, tipo, peso_ida, peso_vuelta)
        self.conexiones.append(nueva)
        self.actualizar_inputs()
        self.recalcular_ruta()
        return True

    def eliminar_conexion_por_indice(self, idx):
        if 0 <= idx < len(self.conexiones):
            del self.conexiones[idx]
            self.actualizar_inputs()
            self.recalcular_ruta()

    def recalcular_ruta(self):
        self.ruta_optima = []
        self.costo_ruta = 0.0
        if self.nodo_inicio is None or self.nodo_fin is None:
            return
        if self.nodo_inicio not in self.nodos or self.nodo_fin not in self.nodos:
            return
        if not (self.nodos[self.nodo_inicio]['activo'] and self.nodos[self.nodo_fin]['activo']):
            return

        grafo = {}
        for (fila, col), datos in self.nodos.items():
            if datos['activo']:
                grafo[(fila, col)] = []
        for conn in self.conexiones:
            if conn.nodo1 in grafo and conn.nodo2 in grafo:
                grafo[conn.nodo1].append((conn.nodo2, conn.peso_ida))
                grafo[conn.nodo2].append((conn.nodo1, conn.peso_vuelta))

        if self.nodo_inicio not in grafo or self.nodo_fin not in grafo:
            return

        dist = {nodo: float('inf') for nodo in grafo}
        prev = {nodo: None for nodo in grafo}
        dist[self.nodo_inicio] = 0
        heap = [(0, self.nodo_inicio)]
        while heap:
            d_actual, u = heapq.heappop(heap)
            if d_actual > dist[u]:
                continue
            if u == self.nodo_fin:
                break
            for v, peso in grafo[u]:
                nuevo = d_actual + peso
                if nuevo < dist[v]:
                    dist[v] = nuevo
                    prev[v] = u
                    heapq.heappush(heap, (nuevo, v))

        if dist[self.nodo_fin] == float('inf'):
            return

        camino = []
        nodo = self.nodo_fin
        while nodo is not None:
            camino.append(nodo)
            nodo = prev[nodo]
        camino.reverse()
        self.ruta_optima = camino
        self.costo_ruta = dist[self.nodo_fin]

    # -------------------------------
    # Dibujado de la cuadrícula
    # -------------------------------
    def dibujar_cuadricula(self):
        for fila in range(FILAS):
            for col in range(COLUMNAS):
                rect = pygame.Rect(col * ANCHO_CELDA, fila * ANCHO_CELDA, ANCHO_CELDA, ANCHO_CELDA)
                pygame.draw.rect(self.pantalla, COLOR_GRILLA, rect, 1)

    def dibujar_conexiones(self):
        dibujadas = set()
        for conn in self.conexiones:
            key = tuple(sorted([conn.nodo1, conn.nodo2]))
            if key in dibujadas:
                continue
            dibujadas.add(key)
            if (conn.nodo1 in self.nodos and conn.nodo2 in self.nodos and
                    self.nodos[conn.nodo1]['activo'] and self.nodos[conn.nodo2]['activo']):
                p1 = self.obtener_pos_centro(conn.nodo1)
                p2 = self.obtener_pos_centro(conn.nodo2)
                color = COLOR_ARISTA_ESPECIAL if conn.tipo == "especial" else COLOR_ARISTA_NORMAL
                pygame.draw.line(self.pantalla, color, p1, p2, 3)
                mx = (p1[0] + p2[0]) // 2
                my = (p1[1] + p2[1]) // 2
                letra_surf = self.fuente_peq.render(conn.letra, True, (255, 255, 200))
                self.pantalla.blit(letra_surf, (mx - 5, my - 8))

    def dibujar_ruta_optima(self):
        if len(self.ruta_optima) < 2:
            return
        for i in range(len(self.ruta_optima) - 1):
            n1 = self.ruta_optima[i]
            n2 = self.ruta_optima[i + 1]
            p1 = self.obtener_pos_centro(n1)
            p2 = self.obtener_pos_centro(n2)
            self.dibujar_linea_alternada(p1, p2, segmento_largo=10)

    def dibujar_linea_alternada(self, p1, p2, segmento_largo=10):
        dx = p2[0] - p1[0]
        dy = p2[1] - p1[1]
        distancia = math.hypot(dx, dy)
        if distancia == 0:
            return
        dx_unit = dx / distancia
        dy_unit = dy / distancia
        segmentos = int(distancia // segmento_largo)
        if segmentos == 0:
            pygame.draw.line(self.pantalla, COLOR_RUTA_ROJO, p1, p2, 4)
            return
        paso = segmento_largo
        for j in range(segmentos):
            ix = p1[0] + dx_unit * (j * paso)
            iy = p1[1] + dy_unit * (j * paso)
            fx = p1[0] + dx_unit * ((j + 1) * paso)
            fy = p1[1] + dy_unit * ((j + 1) * paso)
            color = COLOR_RUTA_ROJO if (j % 2 == 0) else COLOR_RUTA_VERDE
            pygame.draw.line(self.pantalla, color, (ix, iy), (fx, fy), 4)
        resto = segmentos * paso
        if resto < distancia:
            ix = p1[0] + dx_unit * resto
            iy = p1[1] + dy_unit * resto
            color = COLOR_RUTA_ROJO if (segmentos % 2 == 0) else COLOR_RUTA_VERDE
            pygame.draw.line(self.pantalla, color, (ix, iy), p2, 4)

    def dibujar_nodos(self):
        for (fila, col), datos in self.nodos.items():
            centro = self.obtener_pos_centro((fila, col))
            activo = datos['activo']
            nombre = datos['nombre']
            if (fila, col) == self.nodo_inicio:
                color = COLOR_NODO_INICIO
            elif (fila, col) == self.nodo_fin:
                color = COLOR_NODO_FIN
            else:
                color = COLOR_NODO_ACTIVO if activo else COLOR_NODO_INACTIVO
            pygame.draw.circle(self.pantalla, color, centro, 12)
            if not activo:
                pygame.draw.circle(self.pantalla, (50, 50, 60), centro, 12, 2)
            else:
                pygame.draw.circle(self.pantalla, (255, 255, 255), centro, 12, 2)
            nombre_surf = self.fuente_peq.render(nombre, True, (255, 255, 255))
            self.pantalla.blit(nombre_surf, (centro[0] - 10, centro[1] - 20))

    def obtener_pos_centro(self, nodo):
        fila, col = nodo
        return (col * ANCHO_CELDA + ANCHO_CELDA // 2, fila * ANCHO_CELDA + ANCHO_CELDA // 2)

    # -------------------------------
    # Panel lateral mejorado (sin solapamiento)
    # -------------------------------
    def dibujar_panel(self):
        panel_rect = pygame.Rect(ANCHO_GRILLA, 0, ANCHO_PANEL, ALTO_VENTANA)
        pygame.draw.rect(self.pantalla, COLOR_PANEL, panel_rect)
        pygame.draw.line(self.pantalla, (100, 100, 120), (ANCHO_GRILLA, 0), (ANCHO_GRILLA, ALTO_VENTANA), 3)

        # Título
        titulo = self.fuente_titulo.render("CONTROL DE MOVILIDAD", True, COLOR_TEXTO)
        self.pantalla.blit(titulo, (ANCHO_GRILLA + 10, 10))

        # Info inicio/fin
        info_inicio = FUENTE.render(
            f"Inicio: {self.obtener_nombre_nodo(self.nodo_inicio) if self.nodo_inicio else 'Ninguno'}", True,
            COLOR_TEXTO)
        info_fin = FUENTE.render(f"Destino: {self.obtener_nombre_nodo(self.nodo_fin) if self.nodo_fin else 'Ninguno'}",
                                 True, COLOR_TEXTO)
        self.pantalla.blit(info_inicio, (ANCHO_GRILLA + 10, 45))
        self.pantalla.blit(info_fin, (ANCHO_GRILLA + 10, 70))

        costo_txt = FUENTE.render(f"Costo ruta: {self.costo_ruta:.2f}", True, (200, 200, 100))
        self.pantalla.blit(costo_txt, (ANCHO_GRILLA + 10, 100))

        # Botones
        btn_limpiar = pygame.Rect(ANCHO_GRILLA + 10, 135, 200, 30)
        btn_reset = pygame.Rect(ANCHO_GRILLA + 230, 135, 200, 30)
        mouse_pos = pygame.mouse.get_pos()
        self.dibujar_boton(btn_limpiar, "Limpiar Inicio/Fin", mouse_pos)
        self.dibujar_boton(btn_reset, "Reset Todo", mouse_pos)

        # SECCIÓN NODOS
        nodos_titulo = self.fuente_titulo.render("LISTA DE NODOS", True, COLOR_TEXTO)
        self.pantalla.blit(nodos_titulo, (ANCHO_GRILLA + 10, self.area_nodos_y - 25))
        nodos_rect = pygame.Rect(ANCHO_GRILLA, self.area_nodos_y, ANCHO_PANEL, self.area_nodos_altura)
        pygame.draw.rect(self.pantalla, COLOR_SECCION, nodos_rect)
        pygame.draw.rect(self.pantalla, (120, 120, 140), nodos_rect, 2)

        total_nodos = len(self.nodos)
        max_visibles_nodos = self.area_nodos_altura // self.alto_fila_nodos
        max_scroll_nodos = max(0, total_nodos - max_visibles_nodos)
        if self.scroll_nodes > max_scroll_nodos:
            self.scroll_nodes = max_scroll_nodos
        if self.scroll_nodes < 0:
            self.scroll_nodes = 0

        inicio_nodos = self.scroll_nodes
        fin_nodos = min(total_nodos, inicio_nodos + max_visibles_nodos)
        nodos_lista = list(self.nodos.items())
        for idx in range(inicio_nodos, fin_nodos):
            (fila, col), datos = nodos_lista[idx]
            y_rel = (idx - inicio_nodos) * self.alto_fila_nodos
            y_abs = self.area_nodos_y + y_rel
            color_fila = COLOR_FILA_PAR if (idx % 2 == 0) else COLOR_FILA_IMPAR
            fila_rect = pygame.Rect(ANCHO_GRILLA, y_abs, ANCHO_PANEL, self.alto_fila_nodos)
            pygame.draw.rect(self.pantalla, color_fila, fila_rect)

            texto = f"{datos['nombre']} ({fila},{col})"
            if (fila, col) == self.nodo_inicio:
                texto += " [INICIO]"
            if (fila, col) == self.nodo_fin:
                texto += " [FIN]"
            if not datos['activo']:
                texto += " (inactivo)"
            # Limitar longitud para que no se salga
            if len(texto) > 50:
                texto = texto[:47] + "..."
            surf = self.fuente_peq.render(texto, True, COLOR_TEXTO)
            self.pantalla.blit(surf, (ANCHO_GRILLA + 10, y_abs + 3))

        # Barra scroll nodos
        if total_nodos > max_visibles_nodos:
            barra_ancho = 10
            barra_x = ANCHO_GRILLA + ANCHO_PANEL - barra_ancho - 5
            barra_y = self.area_nodos_y
            barra_alto = self.area_nodos_altura
            proporcion = max_visibles_nodos / total_nodos
            pulgar_alto = max(20, int(barra_alto * proporcion))
            desplazamiento = (self.scroll_nodes / (total_nodos - max_visibles_nodos)) * (barra_alto - pulgar_alto)
            pygame.draw.rect(self.pantalla, (150, 150, 170), (barra_x, barra_y, barra_ancho, barra_alto))
            pygame.draw.rect(self.pantalla, (220, 220, 240),
                             (barra_x, barra_y + desplazamiento, barra_ancho, pulgar_alto))

        # SECCIÓN CONEXIONES
        conex_titulo = self.fuente_titulo.render("CONEXIONES (I=ida, V=vuelta)", True, COLOR_TEXTO)
        self.pantalla.blit(conex_titulo, (ANCHO_GRILLA + 10, self.area_conex_y - 25))
        area_conex_rect = pygame.Rect(ANCHO_GRILLA, self.area_conex_y, ANCHO_PANEL, self.area_conex_altura)
        pygame.draw.rect(self.pantalla, COLOR_SECCION, area_conex_rect)
        pygame.draw.rect(self.pantalla, (120, 120, 140), area_conex_rect, 2)

        total_conex = len(self.conexiones)
        max_visibles_conex = self.area_conex_altura // self.alto_fila_conex
        max_scroll_conex = max(0, total_conex - max_visibles_conex)
        if self.scroll_conex > max_scroll_conex:
            self.scroll_conex = max_scroll_conex
        if self.scroll_conex < 0:
            self.scroll_conex = 0

        inicio_conex = self.scroll_conex
        fin_conex = min(total_conex, inicio_conex + max_visibles_conex)

        for idx in range(inicio_conex, fin_conex):
            conn = self.conexiones[idx]
            y_rel = (idx - inicio_conex) * self.alto_fila_conex
            y_abs = self.area_conex_y + y_rel
            color_fila = COLOR_FILA_PAR if (idx % 2 == 0) else COLOR_FILA_IMPAR
            fila_rect = pygame.Rect(ANCHO_GRILLA, y_abs, ANCHO_PANEL, self.alto_fila_conex)
            pygame.draw.rect(self.pantalla, color_fila, fila_rect)

            # Texto de identificación
            txt = f"{conn.letra}: {self.obtener_nombre_nodo(conn.nodo1)} ↔ {self.obtener_nombre_nodo(conn.nodo2)} ({conn.tipo})"
            if len(txt) > 55:
                txt = txt[:52] + "..."
            surf_txt = self.fuente_peq.render(txt, True, COLOR_TEXTO)
            self.pantalla.blit(surf_txt, (ANCHO_GRILLA + 10, y_abs + 3))

            # Campos de peso (ida y vuelta)
            if idx < len(self.inputs_ida):
                inp_ida = self.inputs_ida[idx]
                inp_ida.rect.y = y_abs + 24
                inp_ida.rect.x = ANCHO_GRILLA + 10
                inp_ida.dibujar(self.pantalla)

                inp_vuelta = self.inputs_vuelta[idx]
                inp_vuelta.rect.y = y_abs + 24
                inp_vuelta.rect.x = ANCHO_GRILLA + 90
                inp_vuelta.dibujar(self.pantalla)

                # Etiquetas pequeñas I y V
                lbl_ida = self.fuente_peq.render("I", True, (180, 180, 200))
                lbl_vuelta = self.fuente_peq.render("V", True, (180, 180, 200))
                self.pantalla.blit(lbl_ida, (ANCHO_GRILLA + 10 + 70, y_abs + 28))
                self.pantalla.blit(lbl_vuelta, (ANCHO_GRILLA + 90 + 70, y_abs + 28))

            # Botón eliminar
            btn_del = pygame.Rect(ANCHO_GRILLA + ANCHO_PANEL - 45, y_abs + 25, 35, 22)
            pygame.draw.rect(self.pantalla, (180, 60, 60), btn_del, border_radius=4)
            txt_del = self.fuente_peq.render("X", True, (255, 255, 255))
            self.pantalla.blit(txt_del, (btn_del.x + 13, btn_del.y + 4))
            setattr(self, f"btn_del_{idx}", btn_del)

        # Barra scroll conexiones
        if total_conex > max_visibles_conex:
            barra_ancho = 10
            barra_x = ANCHO_GRILLA + ANCHO_PANEL - barra_ancho - 5
            barra_y = self.area_conex_y
            barra_alto = self.area_conex_altura
            proporcion = max_visibles_conex / total_conex
            pulgar_alto = max(20, int(barra_alto * proporcion))
            desplazamiento = (self.scroll_conex / (total_conex - max_visibles_conex)) * (barra_alto - pulgar_alto)
            pygame.draw.rect(self.pantalla, (150, 150, 170), (barra_x, barra_y, barra_ancho, barra_alto))
            pygame.draw.rect(self.pantalla, (220, 220, 240),
                             (barra_x, barra_y + desplazamiento, barra_ancho, pulgar_alto))

        # Mensaje temporal
        if self.mensaje_temporal:
            texto, timer = self.mensaje_temporal
            if pygame.time.get_ticks() - timer < 2000:
                msg_rect = pygame.Rect(ANCHO_GRILLA + 10, ALTO_VENTANA - 45, ANCHO_PANEL - 20, 35)
                pygame.draw.rect(self.pantalla, (0, 0, 0, 180), msg_rect)
                pygame.draw.rect(self.pantalla, (200, 200, 100), msg_rect, 2)
                msg_surf = self.fuente_peq.render(texto, True, (255, 255, 200))
                self.pantalla.blit(msg_surf, (msg_rect.x + 10, msg_rect.y + 10))
            else:
                self.mensaje_temporal = None

    def dibujar_boton(self, rect, texto, mouse_pos):
        color = COLOR_BOTON_HOVER if rect.collidepoint(mouse_pos) else COLOR_BOTON
        pygame.draw.rect(self.pantalla, color, rect, border_radius=8)
        pygame.draw.rect(self.pantalla, (150, 150, 170), rect, 2, border_radius=8)
        surf = self.fuente_peq.render(texto, True, COLOR_TEXTO)
        self.pantalla.blit(surf, (rect.x + (rect.width - surf.get_width()) // 2, rect.y + 7))

    # -------------------------------
    # Menús contextuales
    # -------------------------------
    def mostrar_menu_nodo(self, nodo, pos):
        opciones = [
            ("Conexión normal", "conn_normal"),
            ("Conexión especial", "conn_especial"),
            ("Activar/Desactivar", "toggle"),
            ("Establecer como inicio", "set_inicio"),
            ("Establecer como final", "set_fin")
        ]
        if self.nodo_inicio == nodo or self.nodo_fin == nodo:
            opciones.append(("Limpiar inicio/fin", "clear_start_end"))
        self.menu_contextual = (nodo, opciones, pos)

    def mostrar_menu_vacio(self, pos):
        opciones = [
            ("Crear nodo normal", "crear_normal"),
            ("Crear nodo inicio", "crear_inicio"),
            ("Crear nodo final", "crear_fin")
        ]
        self.menu_contextual = (pos, opciones, pos)

    def manejar_menu_contextual(self, evento):
        if not self.menu_contextual:
            return
        datos, opciones, pos_menu = self.menu_contextual
        y = pos_menu[1]
        op_rects = []
        for texto, accion in opciones:
            rect = pygame.Rect(pos_menu[0], y, 220, 30)
            op_rects.append((rect, texto, accion))
            y += 30

        if evento.type == MOUSEBUTTONDOWN and evento.button == 1:
            for rect, texto, accion in op_rects:
                if rect.collidepoint(evento.pos):
                    self.ejecutar_accion_menu(datos, accion)
                    break
            self.menu_contextual = None

    def ejecutar_accion_menu(self, datos, accion):
        if accion == "conn_normal":
            self.nodo_origen_pendiente = datos
            self.popup = PopupInput("Conexión Normal", "Peso ida (origen→destino):", "Peso vuelta (destino→origen):")
        elif accion == "conn_especial":
            self.modo_conexion = (datos, "especial", 1.0, 1.0)
            self.mostrar_mensaje("Conexión especial: haz clic DERECHO en el nodo destino")
        elif accion == "toggle":
            self.toggle_activo_nodo(datos)
            estado = "activado" if self.nodos[datos]['activo'] else "desactivado"
            self.mostrar_mensaje(f"Nodo {self.obtener_nombre_nodo(datos)} {estado}")
        elif accion == "set_inicio":
            if self.establecer_inicio(datos):
                self.mostrar_mensaje(f"Inicio = {self.obtener_nombre_nodo(datos)}")
            else:
                self.mostrar_mensaje("Nodo inactivo o no existe")
        elif accion == "set_fin":
            if self.establecer_fin(datos):
                self.mostrar_mensaje(f"Destino = {self.obtener_nombre_nodo(datos)}")
            else:
                self.mostrar_mensaje("Nodo inactivo o no existe")
        elif accion == "clear_start_end":
            self.limpiar_inicio_fin()
            self.mostrar_mensaje("Inicio y final limpiados")
        elif accion == "crear_normal":
            fila, col = self.obtener_celda_desde_pos(datos)
            if self.agregar_nodo(fila, col, True):
                self.mostrar_mensaje(f"Nodo normal en ({fila},{col})")
            else:
                self.mostrar_mensaje("Celda ocupada")
        elif accion == "crear_inicio":
            fila, col = self.obtener_celda_desde_pos(datos)
            if self.agregar_nodo(fila, col, True, es_inicio=True):
                self.mostrar_mensaje(f"Nodo inicio en ({fila},{col})")
            else:
                self.mostrar_mensaje("Celda ocupada")
        elif accion == "crear_fin":
            fila, col = self.obtener_celda_desde_pos(datos)
            if self.agregar_nodo(fila, col, True, es_fin=True):
                self.mostrar_mensaje(f"Nodo final en ({fila},{col})")
            else:
                self.mostrar_mensaje("Celda ocupada")

    def obtener_celda_desde_pos(self, pos):
        if isinstance(pos, tuple) and len(pos) == 2 and isinstance(pos[0], int) and pos[0] < ANCHO_GRILLA:
            col = pos[0] // ANCHO_CELDA
            fila = pos[1] // ANCHO_CELDA
            return fila, col
        return pos[0], pos[1]

    def dibujar_menu_contextual(self):
        if self.menu_contextual:
            datos, opciones, pos = self.menu_contextual
            y = pos[1]
            for texto, accion in opciones:
                rect = pygame.Rect(pos[0], y, 220, 30)
                pygame.draw.rect(self.pantalla, (50, 50, 70), rect)
                pygame.draw.rect(self.pantalla, (180, 180, 200), rect, 2)
                surf = self.fuente_peq.render(texto, True, (255, 255, 200))
                self.pantalla.blit(surf, (pos[0] + 5, y + 5))
                y += 30

    # -------------------------------
    # Eventos principales
    # -------------------------------
    def manejar_eventos(self):
        mouse_pos = pygame.mouse.get_pos()
        for evento in pygame.event.get():
            if evento.type == QUIT:
                self.corriendo = False

            if self.popup and self.popup.activo:
                self.popup.manejar_evento(evento)
                if not self.popup.activo:
                    if self.popup.resultado:
                        ida, vuelta = self.popup.resultado
                        if self.nodo_origen_pendiente:
                            self.modo_conexion = (self.nodo_origen_pendiente, "normal", ida, vuelta)
                            self.mostrar_mensaje("Ahora haz clic DERECHO en el nodo destino")
                            self.nodo_origen_pendiente = None
                    self.popup = None
                continue

            # Edición de pesos
            for idx, (inp_ida, inp_vuelta) in enumerate(zip(self.inputs_ida, self.inputs_vuelta)):
                if inp_ida.manejar_evento(evento):
                    nuevo = inp_ida.get_valor()
                    if nuevo > 0:
                        self.conexiones[idx].peso_ida = nuevo
                        self.recalcular_ruta()
                    break
                if inp_vuelta.manejar_evento(evento):
                    nuevo = inp_vuelta.get_valor()
                    if nuevo > 0:
                        self.conexiones[idx].peso_vuelta = nuevo
                        self.recalcular_ruta()
                    break

            # Botones del panel
            if evento.type == MOUSEBUTTONDOWN and evento.button == 1:
                btn_limpiar = pygame.Rect(ANCHO_GRILLA + 10, 135, 200, 30)
                btn_reset = pygame.Rect(ANCHO_GRILLA + 230, 135, 200, 30)
                if btn_limpiar.collidepoint(evento.pos):
                    self.limpiar_inicio_fin()
                elif btn_reset.collidepoint(evento.pos):
                    self.nodos.clear()
                    self.conexiones.clear()
                    self.nodo_inicio = None
                    self.nodo_fin = None
                    self.ruta_optima = []
                    self.proximo_id_nodo = 1
                    Conexion.reset_letras()
                    self.actualizar_inputs()
                    self.recalcular_ruta()
                    self.mostrar_mensaje("Todo reiniciado")
                else:
                    # Eliminar conexión
                    total_conex = len(self.conexiones)
                    max_visibles_conex = self.area_conex_altura // self.alto_fila_conex
                    inicio_conex = self.scroll_conex
                    for idx in range(inicio_conex, min(total_conex, inicio_conex + max_visibles_conex)):
                        y_rel = (idx - inicio_conex) * self.alto_fila_conex
                        y_abs = self.area_conex_y + y_rel
                        btn_rect = pygame.Rect(ANCHO_GRILLA + ANCHO_PANEL - 45, y_abs + 25, 35, 22)
                        if btn_rect.collidepoint(evento.pos):
                            self.eliminar_conexion_por_indice(idx)
                            break
                    else:
                        # Iniciar arrastre de scroll en alguna barra
                        if mouse_pos[0] > ANCHO_GRILLA + ANCHO_PANEL - 20:
                            if self.area_nodos_y <= mouse_pos[1] <= self.area_nodos_y + self.area_nodos_altura:
                                self.arrastrando_scroll_nodes = True
                            elif self.area_conex_y <= mouse_pos[1] <= self.area_conex_y + self.area_conex_altura:
                                self.arrastrando_scroll_conex = True
                        # Arrastre de nodo
                        elif mouse_pos[0] < ANCHO_GRILLA:
                            col = mouse_pos[0] // ANCHO_CELDA
                            fila = mouse_pos[1] // ANCHO_CELDA
                            nodo = (fila, col)
                            if nodo in self.nodos:
                                self.arrastrando_nodo = nodo

            # Finalizar arrastre de scroll
            if evento.type == MOUSEBUTTONUP and evento.button == 1:
                self.arrastrando_scroll_nodes = False
                self.arrastrando_scroll_conex = False

            # Arrastre de nodo
            if evento.type == MOUSEMOTION and self.arrastrando_nodo:
                col = evento.pos[0] // ANCHO_CELDA
                fila = evento.pos[1] // ANCHO_CELDA
                nueva = (fila, col)
                if (0 <= fila < FILAS and 0 <= col < COLUMNAS and
                        nueva != self.arrastrando_nodo and nueva not in self.nodos):
                    self.mover_nodo(self.arrastrando_nodo, fila, col)
                    self.arrastrando_nodo = nueva

            if evento.type == MOUSEBUTTONUP and evento.button == 1:
                self.arrastrando_nodo = None

            # Clic derecho
            if evento.type == MOUSEBUTTONDOWN and evento.button == 3:
                if evento.pos[0] < ANCHO_GRILLA:
                    col = evento.pos[0] // ANCHO_CELDA
                    fila = evento.pos[1] // ANCHO_CELDA
                    nodo = (fila, col)
                    if self.modo_conexion:
                        origen, tipo, p_ida, p_vuelta = self.modo_conexion
                        if nodo in self.nodos and self.nodos[nodo]['activo'] and nodo != origen:
                            if self.agregar_conexion(origen, nodo, tipo, p_ida, p_vuelta):
                                self.mostrar_mensaje(f"Conexión {tipo} creada (ida={p_ida}, vuelta={p_vuelta})")
                            else:
                                self.mostrar_mensaje("Error: conexión ya existe o nodo inactivo")
                        else:
                            self.mostrar_mensaje("Nodo destino inválido")
                        self.modo_conexion = None
                    else:
                        if nodo in self.nodos:
                            self.mostrar_menu_nodo(nodo, evento.pos)
                        else:
                            self.mostrar_menu_vacio(evento.pos)
                else:
                    self.menu_contextual = None

            self.manejar_menu_contextual(evento)

        # Rueda del mouse para scroll (se procesa aparte)
        for evento in pygame.event.get([MOUSEWHEEL]):
            if evento.y != 0:
                mouse_pos = pygame.mouse.get_pos()
                if self.area_nodos_y <= mouse_pos[1] <= self.area_nodos_y + self.area_nodos_altura:
                    self.scroll_nodes -= evento.y
                    total = len(self.nodos)
                    max_visibles = self.area_nodos_altura // self.alto_fila_nodos
                    max_scroll = max(0, total - max_visibles)
                    self.scroll_nodes = max(0, min(max_scroll, self.scroll_nodes))
                elif self.area_conex_y <= mouse_pos[1] <= self.area_conex_y + self.area_conex_altura:
                    self.scroll_conex -= evento.y
                    total = len(self.conexiones)
                    max_visibles = self.area_conex_altura // self.alto_fila_conex
                    max_scroll = max(0, total - max_visibles)
                    self.scroll_conex = max(0, min(max_scroll, self.scroll_conex))

        # Arrastre de scroll con el mouse (actualización continua)
        if self.arrastrando_scroll_nodes:
            total = len(self.nodos)
            max_visibles = self.area_nodos_altura // self.alto_fila_nodos
            max_scroll = max(0, total - max_visibles)
            if max_scroll > 0:
                barra_rect = pygame.Rect(ANCHO_GRILLA + ANCHO_PANEL - 15, self.area_nodos_y, 10, self.area_nodos_altura)
                mouse_y = pygame.mouse.get_pos()[1]
                t = (mouse_y - barra_rect.y) / barra_rect.height
                t = max(0, min(1, t))
                self.scroll_nodes = int(t * max_scroll)
                self.scroll_nodes = max(0, min(max_scroll, self.scroll_nodes))

        if self.arrastrando_scroll_conex:
            total = len(self.conexiones)
            max_visibles = self.area_conex_altura // self.alto_fila_conex
            max_scroll = max(0, total - max_visibles)
            if max_scroll > 0:
                barra_rect = pygame.Rect(ANCHO_GRILLA + ANCHO_PANEL - 15, self.area_conex_y, 10, self.area_conex_altura)
                mouse_y = pygame.mouse.get_pos()[1]
                t = (mouse_y - barra_rect.y) / barra_rect.height
                t = max(0, min(1, t))
                self.scroll_conex = int(t * max_scroll)
                self.scroll_conex = max(0, min(max_scroll, self.scroll_conex))

    def mostrar_mensaje(self, texto):
        self.mensaje_temporal = (texto, pygame.time.get_ticks())

    def ejecutar(self):
        while self.corriendo:
            self.manejar_eventos()
            self.pantalla.fill(COLOR_FONDO)
            self.dibujar_cuadricula()
            self.dibujar_conexiones()
            self.dibujar_ruta_optima()
            self.dibujar_nodos()
            self.dibujar_panel()
            self.dibujar_menu_contextual()
            if self.popup:
                self.popup.dibujar(self.pantalla)
            pygame.display.flip()
            self.reloj.tick(60)
        pygame.quit()
        sys.exit()


if __name__ == "__main__":
    app = GestorMovilidad()
    app.ejecutar()