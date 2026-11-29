from PySide6.QtWidgets import QLabel, QPushButton, QVBoxLayout, QWidget
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure

class GraphWindow(QWidget):
    def __init__(self, main_window) -> None:
        super().__init__()
        self.main_window = main_window
        self.setWindowTitle("Heat Transfer - Graphs")
        self.setMinimumSize(700, 500)

        layout = QVBoxLayout(self)
        
        self.title_label = QLabel("Temperature vs. Time")
        self.title_label.setObjectName("headerTitle")
        layout.addWidget(self.title_label)
        self.figure = Figure(figsize=(6, 4))
        self.canvas = FigureCanvas(self.figure)
        self.ax = self.figure.add_subplot(111)
        self.ax.set_title("Body Temperatures Over Time")
        self.ax.set_xlabel("Time (s)")
        self.ax.set_ylabel("Temperature (°C)")
        self.ax.grid(True)
        layout.addWidget(self.canvas, 1)

        self.close_button = QPushButton("Close")
        self.close_button.setObjectName("secondaryButton")
        self.close_button.clicked.connect(self.close)
        layout.addWidget(self.close_button)
        self.canvas.draw()