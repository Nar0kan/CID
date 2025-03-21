import json
import os
from PyQt5.QtWidgets import (QApplication, QMainWindow, QAction, QFileDialog, QMessageBox, QToolBar, QPushButton, QLabel, QColorDialog, QVBoxLayout, QWidget, QDialog, QListWidget, QHBoxLayout, QFrame)
from PyQt5.QtGui import QPainter, QPen, QColor, QPixmap, QMouseEvent
from PyQt5.QtCore import Qt, QPoint

# Configuration Manager
class ConfigManager:
    CONFIG_FILE = "config.json"
    
    def __init__(self):
        self.config = {
            "brush_size": 5,
            "color": "#000000",
            "hotkeys": {
                "undo": "Ctrl+Z",
                "redo": "Ctrl+Y",
                "copy": "Ctrl+C",
                "paste": "Ctrl+V"
            }
        }
        self.load_config()
    
    def load_config(self):
        if os.path.exists(self.CONFIG_FILE):
            with open(self.CONFIG_FILE, "r") as file:
                self.config.update(json.load(file))
    
    def save_config(self):
        with open(self.CONFIG_FILE, "w") as file:
            json.dump(self.config, file, indent=4)

# Layer Manager
class LayerManager:
    def __init__(self):
        self.layers = [QPixmap(800, 600)]  # Default layer
        self.layers[0].fill(Qt.white)
        self.current_layer_index = 0
    
    def add_layer(self):
        new_layer = QPixmap(800, 600)
        new_layer.fill(Qt.transparent)
        self.layers.append(new_layer)
    
    def remove_layer(self, index):
        if len(self.layers) > 1:
            del self.layers[index]
            if self.current_layer_index >= len(self.layers):
                self.current_layer_index = len(self.layers) - 1
    
    def clear_layers(self):
        self.layers = [QPixmap(800, 600)]
        self.layers[0].fill(Qt.white)
        self.current_layer_index = 0

# Main UI Class
class PaintApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.config = ConfigManager()
        self.layer_manager = LayerManager()
        self.current_tool = "None"
        self.current_color = QColor("#000000")
        self.last_selected_color_button = None
        self.drawing = False
        self.last_point = QPoint()
        self.color_slots = []
        self.initUI()
    
    def initUI(self):
        self.setWindowTitle("Python Paint")
        self.setGeometry(100, 100, 800, 600)
        self.create_menu()
        self.create_paint_menu()
        self.create_color_slots()
        self.create_current_tool_display()
        self.canvas = QLabel(self)
        self.canvas.setGeometry(50, 50, 700, 500)
        self.canvas.setPixmap(self.layer_manager.layers[0])
    
    def create_menu(self):
        menubar = self.menuBar()
        file_menu = menubar.addMenu("File")
        
        open_action = QAction("Open", self)
        open_action.triggered.connect(self.open_image)
        file_menu.addAction(open_action)
        
        save_action = QAction("Save", self)
        save_action.triggered.connect(self.save_image)
        file_menu.addAction(save_action)
    
    def create_paint_menu(self):
        toolbar = QToolBar("Paint Tools")
        self.addToolBar(toolbar)
        
        tools = ["Brush", "Pencil", "Eraser", "Selector", "Hand", "Loop"]
        for tool in tools:
            btn = QPushButton(tool)
            btn.clicked.connect(lambda _, t=tool: self.select_tool(t))
            toolbar.addWidget(btn)
    
    def create_color_slots(self):
        colors = ["#000000", "#FF0000", "#00FF00", "#0000FF", "#FFFF00", "#FF00FF", "#00FFFF", "#808080", "#C0C0C0", "#FFFFFF"]
        self.color_slots = []
        
        for index, color in enumerate(colors):
            btn = QPushButton("", self)
            btn.setStyleSheet(f"background-color: {color}; border: 2px solid black;")
            btn.setGeometry(50 + index * 40, 560, 30, 30)
            btn.clicked.connect(lambda _, c=color, b=btn: self.select_color(c, b))
            self.color_slots.append(btn)
    
    def select_color(self, color, button):
        self.current_color = QColor(color)
        if self.last_selected_color_button:
            self.last_selected_color_button.setStyleSheet(f"background-color: {self.last_selected_color_button.property('color')}; border: 2px solid black;")
        button.setStyleSheet(f"background-color: {color}; border: 3px solid black;")
        button.setProperty('color', color)
        self.last_selected_color_button = button
    
    def create_current_tool_display(self):
        self.current_label = QLabel("Current Tool: None", self)
        self.current_label.setGeometry(500, 550, 150, 30)
        self.current_label.show()
        
        self.current_layer_label = QLabel("Current Layer: 1", self)
        self.current_layer_label.setGeometry(650, 550, 150, 30)
        self.current_layer_label.show()
    
    def update_current_layer_display(self):
        self.current_layer_label.setText(f"Current Layer: {self.layer_manager.current_layer_index + 1}")
    
    def select_tool(self, tool):
        self.current_tool = tool
        self.current_label.setText(f"Current Tool: {tool}")
    
    def mousePressEvent(self, event: QMouseEvent):
        if event.button() == Qt.LeftButton and self.current_tool in ["Brush", "Pencil"]:
            self.drawing = True
            self.last_point = event.pos() - self.canvas.pos() - QPoint(0, self.config.config["brush_size"] // 2)
    
    def mouseMoveEvent(self, event: QMouseEvent):
        if self.drawing and self.current_tool in ["Brush", "Pencil"]:
            painter = QPainter(self.layer_manager.layers[self.layer_manager.current_layer_index])
            pen = QPen(self.current_color, self.config.config["brush_size"], Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin)
            painter.setPen(pen)
            current_point = event.pos() - self.canvas.pos() - QPoint(0, self.config.config["brush_size"] // 2)
            painter.drawLine(self.last_point, current_point)
            self.last_point = current_point
            painter.end()
            self.canvas.setPixmap(self.layer_manager.layers[self.layer_manager.current_layer_index])
    
    def mouseReleaseEvent(self, event: QMouseEvent):
        if event.button() == Qt.LeftButton:
            self.drawing = False
    
    def open_image(self):
        pass
    
    def save_image(self):
        pass

if __name__ == "__main__":
    app = QApplication([])
    window = PaintApp()
    window.show()
    app.exec_()
