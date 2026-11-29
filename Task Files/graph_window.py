import csv
import os
from pathlib import Path
from PySide6.QtWidgets import QComboBox, QHBoxLayout, QLabel, QPushButton, QVBoxLayout, QWidget
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure

class GraphWindow(QWidget):
    def __init__(self, main_window) -> None:
        super().__init__()
        self.main_window = main_window
        self.setWindowTitle("Heat Transfer - Graphs")
        self.setMinimumSize(700, 500)

        layout = QVBoxLayout(self)
        controls_layout = QHBoxLayout()

        self.body_selector = QComboBox()
        self.body_selector.addItems(["Body 1", "Body 2"])

        self.plot_button = QPushButton("Plot")
        self.clear_button = QPushButton("Clear")
        self.export_button = QPushButton("Export CSV")

        self.plot_button.clicked.connect(self.plot_selected_body)
        self.clear_button.clicked.connect(self.clear_plot)
        self.export_button.clicked.connect(self.export_to_csv)

        controls_layout.addWidget(self.body_selector)
        controls_layout.addWidget(self.plot_button)
        controls_layout.addWidget(self.clear_button)
        controls_layout.addWidget(self.export_button)
        layout.addLayout(controls_layout)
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

    def plot_selected_body(self) -> None:
        times = self.main_window.time_history
        if not times:
            return
        choice = self.body_selector.currentText()
        if choice == "Body 1":
            self.ax.plot(times, self.main_window.body1_temp_history, label="Body 1", linewidth=2)
        else:
            self.ax.plot(times, self.main_window.body2_temp_history, label="Body 2", linewidth=2)

        self.ax.set_title("Body Temperatures Over Time")
        self.ax.set_xlabel("Time (s)")
        self.ax.set_ylabel("Temperature (°C)")
        self.ax.grid(True, linestyle="--", alpha=0.6)
        self.ax.legend()
        self.canvas.draw()

    def clear_plot(self) -> None:
        self.ax.clear()
        self.ax.set_title("Body Temperatures Over Time")
        self.ax.set_xlabel("Time (s)")
        self.ax.set_ylabel("Temperature (°C)")
        self.ax.grid(True, linestyle="--", alpha=0.6)
        self.canvas.draw()

    def export_to_csv(self) -> None:
        times = self.main_window.time_history
        if not times:
            return

        file_path = Path(__file__).with_name("heat_transfer_results.csv")
        with open(file_path, "w", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["Time (s)", "Temperature 1 (°C)", "Temperature 2 (°C)"])
            for t, t1, t2 in zip(
                self.main_window.time_history,
                self.main_window.body1_temp_history,
                self.main_window.body2_temp_history,
        ):
                writer.writerow([t, round(t1, 2), round(t2, 2)])

        os.startfile(file_path)