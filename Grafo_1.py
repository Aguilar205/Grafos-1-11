# Grafo1

import sys, math
from collections import deque
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QGraphicsView, QGraphicsScene,
    QVBoxLayout, QLabel, QInputDialog, QPushButton, QTextEdit, QHBoxLayout, QLineEdit
)
from PyQt5.QtGui import QBrush, QPen, QPainterPath, QPolygonF, QFont, QPainter
from PyQt5.QtCore import Qt, QPointF, QTimer
from PyQt5.QtWidgets import QGraphicsEllipseItem, QGraphicsTextItem, QGraphicsPathItem

# ---------------- NODO ----------------
class NodoItem(QGraphicsEllipseItem):
    def __init__(self, id_text, x, y, radius=30):
        super().__init__(-radius, -radius, 2*radius, 2*radius)
        self.setFlags(QGraphicsEllipseItem.ItemIsMovable |
                      QGraphicsEllipseItem.ItemSendsGeometryChanges |
                      QGraphicsEllipseItem.ItemIsSelectable)
        self.setBrush(QBrush(Qt.white))
        self.setPen(QPen(Qt.black, 2))
        self.radius = radius

        self.text = QGraphicsTextItem(id_text, self)
        font = QFont()
        font.setPointSize(12)
        font.setBold(True)
        self.text.setFont(font)
        rect = self.text.boundingRect()
        self.text.setPos(-rect.width()/2, -rect.height()/2)
        self.setPos(x, y)
        self.edges = []

    def add_edge(self, edge):
        self.edges.append(edge)

    def remove_edge(self, edge):
        if hasattr(self, "edges") and edge in self.edges:
            self.edges.remove(edge)

    def itemChange(self, change, value):
        if change == QGraphicsEllipseItem.ItemPositionChange:
            if hasattr(self, "edges"):
                for e in self.edges:
                    e.update_position()
        return super().itemChange(change, value)

    def mouseDoubleClickEvent(self, event):
        text, ok = QInputDialog.getText(None, "Editar nodo", "Etiqueta:", text=self.text.toPlainText())
        if ok and text.strip() != "":
            self.text.setPlainText(text)
            rect = self.text.boundingRect()
            self.text.setPos(-rect.width()/2, -rect.height()/2)
        super().mouseDoubleClickEvent(event)

# ---------------- ARISTA ----------------
class AristaItem(QGraphicsPathItem):
    def __init__(self, nodo_from, nodo_to, directed=False):
        super().__init__()
        self.nodo_from = nodo_from
        self.nodo_to = nodo_to
        self.directed = directed
        self.default_pen = QPen(Qt.black, 3)
        self.setPen(self.default_pen)
        self.setZValue(-1)
        self.nodo_from.add_edge(self)
        self.nodo_to.add_edge(self)
        self.update_position()

    def update_position(self):
        p1 = self.nodo_from.scenePos()
        p2 = self.nodo_to.scenePos()
        path = QPainterPath()
        if self.nodo_from is self.nodo_to:
            r = self.nodo_from.radius
            cx = p1.x()
            cy = p1.y()
            path.addEllipse(cx - r - 12, cy - r - 30, r + 20, r + 20)
        else:
            path.moveTo(p1)
            path.lineTo(p2)
        self.setPath(path)
        self.update()

    def paint(self, painter, option, widget):
        painter.setPen(self.pen())
        painter.drawPath(self.path())
        if self.directed:
            if self.nodo_from is self.nodo_to:
                self._draw_arrow_selfloop(painter)
            else:
                self._draw_arrow(painter)

    def _draw_arrow(self, painter):
        p1 = self.nodo_from.scenePos()
        p2 = self.nodo_to.scenePos()
        dx, dy = p2.x() - p1.x(), p2.y() - p1.y()
        angle = math.atan2(dy, dx)
        r = self.nodo_to.radius
        end_x = p2.x() - r * math.cos(angle)
        end_y = p2.y() - r * math.sin(angle)
        arrow_size = 10
        left_angle = angle + math.pi/6
        right_angle = angle - math.pi/6
        p_left = QPointF(end_x - arrow_size*math.cos(left_angle), end_y - arrow_size*math.sin(left_angle))
        p_right = QPointF(end_x - arrow_size*math.cos(right_angle), end_y - arrow_size*math.sin(right_angle))
        painter.setBrush(Qt.black)
        painter.drawPolygon(QPolygonF([QPointF(end_x, end_y), p_left, p_right]))

    def _draw_arrow_selfloop(self, painter):
        node_pos = self.nodo_from.scenePos()
        top_x = node_pos.x()
        top_y = node_pos.y() - self.nodo_from.radius - 20
        p1 = QPointF(top_x, top_y)
        p_left = QPointF(top_x - 7, top_y + 14)
        p_right = QPointF(top_x + 7, top_y + 14)
        painter.setBrush(Qt.black)
        painter.drawPolygon(QPolygonF([p1, p_left, p_right]))

    def mouseDoubleClickEvent(self, event):
        self.directed = not self.directed
        self.update()
        super().mouseDoubleClickEvent(event)

    def remove(self):
        self.nodo_from.remove_edge(self)
        self.nodo_to.remove_edge(self)
        scene = self.scene()
        if scene:
            scene.removeItem(self)

# ---------------- WINDOW ----------------
class Grafo1Window(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Grafo 1 - Interactivo (Tati)")
        self.resize(900, 700)

        central = QWidget()
        self.setCentralWidget(central)
        layout = QVBoxLayout()
        central.setLayout(layout)

        lbl = QLabel("Grafo 1 — Mueve nodos con el mouse. Selecciona un nodo o escribe un recorrido manual.")
        layout.addWidget(lbl)

        # botones arriba
        btn_layout = QHBoxLayout()
        self.btn_recorrer = QPushButton("Recorrer")
        self.btn_reset = QPushButton("Resetear")

        # --- NUEVO ---
        self.input_manual = QLineEdit()
        self.input_manual.setPlaceholderText("Ejemplo: 1 3 5 7")
        self.btn_recorrer_manual = QPushButton("Recorrido manual")
        # --------------

        btn_layout.addWidget(self.btn_recorrer)
        btn_layout.addWidget(self.btn_reset)
        btn_layout.addWidget(self.input_manual)
        btn_layout.addWidget(self.btn_recorrer_manual)
        layout.addLayout(btn_layout)

        # vista y escena
        self.view = QGraphicsView()
        self.scene = QGraphicsScene()
        self.view.setScene(self.scene)
        self.view.setRenderHints(self.view.renderHints() | QPainter.Antialiasing)
        layout.addWidget(self.view)

        self.text_output = QTextEdit()
        self.text_output.setReadOnly(True)
        layout.addWidget(self.text_output)

        self.nodos = {}
        self.aristas = []

        self._cargar_grafo_1()

        self.scene.setSceneRect(-400, -300, 1000, 800)
        self.view.fitInView(self.scene.sceneRect(), Qt.KeepAspectRatio)

        self.btn_recorrer.clicked.connect(self.on_recorrer_clicked)
        self.btn_reset.clicked.connect(self.reset_colores)
        self.btn_recorrer_manual.clicked.connect(self.on_recorrer_manual)  # --- NUEVO ---

        self.timer = QTimer()
        self.timer.setInterval(1000)
        self.timer.timeout.connect(self._animar_siguiente_paso)
        self._anim_lista = []
        self._anim_parent_edge = {}
        self._anim_index = 0

    def add_node(self, id_text, x, y):
        n = NodoItem(id_text, x, y)
        self.scene.addItem(n)
        self.nodos[id_text] = n
        return n

    def add_edge(self, a, b, directed=False):
        e = AristaItem(self.nodos[a], self.nodos[b], directed)
        self.scene.addItem(e)
        self.aristas.append(e)
        return e

    def _cargar_grafo_1(self):
        pos = {'1': (0, 120), '2': (-120, 60), '3': (0, 0), '4': (-40, -80), '5': (120, 20), '6': (120, 120), '7': (200, -40)}
        for k, v in pos.items():
            self.add_node(k, v[0], v[1])
        edges = [("1", "2"), ("1", "3"), ("2", "3"), ("2", "4"), ("3", "4"), ("3", "5"), ("5", "6"), ("5", "7")]
        for a, b in edges:
            self.add_edge(a, b, directed=False)

    # ------------------- NUEVO MÉTODO -------------------
    def on_recorrer_manual(self):
        texto = self.input_manual.text().strip()
        if not texto:
            self.text_output.setPlainText("Escribe un recorrido, por ejemplo: 1 3 5 7")
            return
        ids = texto.split()
        for i in ids:
            if i not in self.nodos:
                self.text_output.setPlainText(f"El nodo '{i}' no existe en el grafo.")
                return
        # reiniciar animación
        self.reset_colores()
        self._anim_lista = ids
        self._anim_parent_edge = {}
        for i in range(1, len(ids)):
            prev, curr = ids[i-1], ids[i]
            # buscar si hay una arista que los conecta
            for e in self.aristas:
                a = e.nodo_from.text.toPlainText()
                b = e.nodo_to.text.toPlainText()
                if (a == prev and b == curr) or (a == curr and b == prev):
                    self._anim_parent_edge[curr] = e
                    break
        self._anim_index = 0
        self.text_output.setPlainText(f"Recorrido manual: {' → '.join(ids)}")
        self.timer.start()
    # ----------------------------------------------------

    # Métodos originales (DFS y animación)
    def on_recorrer_clicked(self):
        selected = [n for n in self.nodos.values() if n.isSelected()]
        if not selected:
            self.text_output.setPlainText("Selecciona primero un nodo y luego pulsa Recorrer.")
            return
        start_node = selected[0]
        start_id = start_node.text.toPlainText()
        self.reset_colores()
        order, parent_edge = self._calcular_dfs_con_edges(start_id)
        self._anim_lista = order[:]
        self._anim_parent_edge = parent_edge
        self._anim_index = 0
        self._mostrar_anillos(order, parent_edge, start_id)
        if self._anim_lista:
            self.timer.start()

    def _calcular_dfs_con_edges(self, start_id):
        visited = set()
        order = []
        parent_edge = {}
        def dfs(node_id):
            visited.add(node_id)
            order.append(node_id)
            node = self.nodos[node_id]
            neighbors = []
            for e in node.edges:
                other = e.nodo_to if e.nodo_from is node else e.nodo_from
                other_id = other.text.toPlainText()
                neighbors.append((other_id, e))
            neighbors.sort(key=lambda x: x[0])
            for other_id, edge_obj in neighbors:
                if other_id not in visited:
                    parent_edge[other_id] = edge_obj
                    dfs(other_id)
        dfs(start_id)
        return order, parent_edge

    def _mostrar_anillos(self, order, parent_edge, start_id):
        niveles = {start_id: 0}
        for node_id in order:
            if node_id == start_id: continue
            edge = parent_edge.get(node_id)
            if edge:
                padre_node = edge.nodo_from if edge.nodo_to.text.toPlainText()==node_id else edge.nodo_to
                padre_id = padre_node.text.toPlainText()
                niveles[node_id] = niveles.get(padre_id, 0) + 1
            else:
                niveles[node_id] = 0
        maxnivel = max(niveles.values()) if niveles else 0
        lines = []
        for lvl in range(0, maxnivel+1):
            members = [nid for nid, nl in niveles.items() if nl==lvl]
            if members:
                lines.append(f"Nivel {lvl}: " + ", ".join(members))
        self.text_output.setPlainText("\n".join(lines))

    def _animar_siguiente_paso(self):
        if self._anim_index >= len(self._anim_lista):
            self.timer.stop()
            return
        node_id = self._anim_lista[self._anim_index]
        node = self.nodos[node_id]
        node.setBrush(QBrush(Qt.yellow))
        edge = self._anim_parent_edge.get(node_id)
        if edge:
            edge.setPen(QPen(Qt.red, 3))
        self._anim_index += 1

    def reset_colores(self):
        if self.timer.isActive():
            self.timer.stop()
        for n in self.nodos.values():
            n.setBrush(QBrush(Qt.white))
        for e in self.aristas:
            e.setPen(e.default_pen)
        self.text_output.clear()
        self._anim_lista = []
        self._anim_parent_edge = {}
        self._anim_index = 0

# ---------------- main ----------------
def main():
    app = QApplication(sys.argv)
    win = Grafo1Window()
    win.show()
    sys.exit(app.exec_())

if __name__ == "__main__":
    main()
