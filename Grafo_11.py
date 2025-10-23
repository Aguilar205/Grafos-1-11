#!/usr/bin/env python3
# grafo11_interactivo_recorrido_manual.py

from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QGraphicsView, QGraphicsScene,
    QVBoxLayout, QLabel, QPushButton, QHBoxLayout, QInputDialog, QLineEdit
)
from PyQt5.QtGui import QBrush, QPen, QPainterPath, QFont, QPainter
from PyQt5.QtCore import Qt, QPointF, QTimer
from PyQt5.QtWidgets import QGraphicsEllipseItem, QGraphicsTextItem, QGraphicsPathItem
import sys

class NodoItem(QGraphicsEllipseItem):
    def __init__(self, id_text, x, y, radius=30):
        self.edges = []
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

    def add_edge(self, edge):
        self.edges.append(edge)

    def remove_edge(self, edge):
        if edge in self.edges:
            self.edges.remove(edge)

    def itemChange(self, change, value):
        if change == QGraphicsEllipseItem.ItemPositionChange:
            for e in getattr(self, 'edges', []):
                e.update_position()
        return super().itemChange(change, value)

    def mouseDoubleClickEvent(self, event):
        text, ok = QInputDialog.getText(None, "Editar nodo", "Etiqueta:", text=self.text.toPlainText())
        if ok and text.strip() != "":
            self.text.setPlainText(text)
            rect = self.text.boundingRect()
            self.text.setPos(-rect.width()/2, -rect.height()/2)
        super().mouseDoubleClickEvent(event)

class AristaItem(QGraphicsPathItem):
    def __init__(self, nodo_from, nodo_to, directed=False):
        super().__init__()
        self.nodo_from = nodo_from
        self.nodo_to = nodo_to
        self.directed = directed
        pen = QPen(Qt.black, 3)
        self.setPen(pen)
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

    def mouseDoubleClickEvent(self, event):
        self.directed = not self.directed
        self.update()
        super().mouseDoubleClickEvent(event)

class Grafo11Window(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Grafo 11 - Interactivo")
        self.resize(1000, 700)

        central = QWidget()
        self.setCentralWidget(central)
        layout = QVBoxLayout()
        central.setLayout(layout)

        self.lbl = QLabel("Doble clic en nodo para editar, doble clic en arista para alternar flecha.")
        layout.addWidget(self.lbl)

        self.view = QGraphicsView()
        self.scene = QGraphicsScene()
        self.view.setScene(self.scene)
        self.view.setRenderHints(QPainter.Antialiasing)
        layout.addWidget(self.view)

        # ---- Botones principales ----
        self.hbox = QHBoxLayout()
        self.recorrer_btn = QPushButton("Recorrer DFS")
        self.reset_btn = QPushButton("Reset")
        self.hbox.addWidget(self.recorrer_btn)
        self.hbox.addWidget(self.reset_btn)
        layout.addLayout(self.hbox)

        # ---- NUEVA SECCIÓN: recorrido manual ----
        manual_box = QHBoxLayout()
        self.manual_input = QLineEdit()
        self.manual_input.setPlaceholderText("Ejemplo: A,B,C,E")
        self.manual_btn = QPushButton("Mostrar recorrido manual")
        manual_box.addWidget(QLabel("Recorrido manual:"))
        manual_box.addWidget(self.manual_input)
        manual_box.addWidget(self.manual_btn)
        layout.addLayout(manual_box)
        # -----------------------------------------

        self.result_lbl = QLabel("Recorrido:")
        layout.addWidget(self.result_lbl)

        self.nodos = {}
        self.aristas = []

        self._cargar_grafo_11()

        self.recorrer_btn.clicked.connect(self.iniciar_recorrido)
        self.reset_btn.clicked.connect(self.reset_colores)
        self.manual_btn.clicked.connect(self.recorrido_manual)  # nuevo evento

        self.scene.setSceneRect(-400, -300, 1000, 800)
        self.view.fitInView(self.scene.sceneRect(), Qt.KeepAspectRatio)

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

    def _cargar_grafo_11(self):
        pos = {'A': (-120, -20), 'B': (120, -20), 'C': (-120, 120), 'D': (120, 120), 'E': (0, 180)}
        for k, v in pos.items():
            self.add_node(k, v[0], v[1])
        edges = [('A', 'A'), ('A', 'B'), ('A', 'D'), ('A', 'C'), ('C', 'D'), ('C', 'E')]
        for a, b in edges:
            self.add_edge(a, b)

    def reset_colores(self):
        for nodo in self.nodos.values():
            nodo.setBrush(QBrush(Qt.white))
        self.result_lbl.setText("Recorrido:")

    def iniciar_recorrido(self):
        start_node_id, ok = QInputDialog.getText(self, "Nodo inicio", "Ingrese nodo inicial:")
        if not ok or start_node_id not in self.nodos:
            return
        self.reset_colores()
        self.recorrido = []
        self.visited = set()
        self._dfs(self.nodos[start_node_id])

    def _dfs(self, nodo):
        self.visited.add(nodo)
        self.recorrido.append(nodo.text.toPlainText())
        nodo.setBrush(QBrush(Qt.yellow))
        self.result_lbl.setText("Recorrido: " + " -> ".join(self.recorrido))

        for edge in nodo.edges:
            vecino = edge.nodo_to if edge.nodo_from == nodo else edge.nodo_from
            if vecino not in self.visited:
                QTimer.singleShot(1000, lambda n=vecino: self._dfs(n))

    # ---- NUEVA FUNCIÓN ----
    def recorrido_manual(self):
        texto = self.manual_input.text().strip()
        if not texto:
            return
        nodos_ids = [t.strip().upper() for t in texto.split(",") if t.strip() != ""]
        self.reset_colores()
        valido = True
        recorrido_real = []
        for nid in nodos_ids:
            if nid in self.nodos:
                self.nodos[nid].setBrush(QBrush(Qt.green))
                recorrido_real.append(nid)
            else:
                valido = False
        if valido:
            self.result_lbl.setText("Recorrido manual: " + " -> ".join(recorrido_real))
        else:
            self.result_lbl.setText("Error: uno o más nodos no existen.")
    # ------------------------

def main():
    app = QApplication(sys.argv)
    win = Grafo11Window()
    win.show()
    sys.exit(app.exec_())

if __name__ == "__main__":
    main()
