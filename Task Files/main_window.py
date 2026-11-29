"""Main visual interface for the heat transfer simulation."""

from __future__ import annotations
from graph_window import GraphWindow
from About_me import AboutWindow
import sys
from pathlib import Path
from Body import Body
from PySide6.QtCore import Qt,QTimer
from PySide6.QtWidgets import (
    QApplication,
    QDoubleSpinBox,
    QFrame,
    QGridLayout,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QPushButton,
    QSlider,
    QVBoxLayout,
    QWidget,
)


class MainWindow(QMainWindow):
    """Main window containing the two bodies and their connection controls."""

    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("Heat Transfer Simulation")
        self.setMinimumSize(1000, 680)
        self.resize(1240, 780)

        self._create_widgets()
        self._create_layout()
        self._update_body_display(
            self.body1_visual,
            self.body1_temperature_value,
            self.body1_temperature_slider.value(),
        )
        self._update_body_display(
            self.body2_visual,
            self.body2_temperature_value,
            self.body2_temperature_slider.value(),
        )
        self.about_window = None
        self.graph_window = None
        self.about_button.clicked.connect(self.open_about_window)
        self.graphs_button.clicked.connect(self.open_graph_window)
        self.body1 = None
        self.body2 = None
        self.dt = 0.1
        self.timer = QTimer(self)
        self.timer.timeout.connect(self._simulation_step)
        self.start_stop_button.toggled.connect(self._toggle_simulation)
        self.current_time = 0.0
        self.time_history = []
        self.body1_temp_history = []
        self.body2_temp_history = []

    def _create_widgets(self) -> None:
        self.header_title = QLabel("Heat Transfer Simulation")
        self.header_title.setObjectName("headerTitle")
        self.header_subtitle = QLabel(
            "Configure two thermal bodies and the connection between them."
        )
        self.header_subtitle.setObjectName("headerSubtitle")
        self.header_badge = QLabel("VISUAL MODE")
        self.header_badge.setObjectName("headerBadge")

        (
            self.body1_group,
            self.body1_visual,
            self.body1_mass_input,
            self.body1_specific_heat_input,
            self.body1_temperature_slider,
            self.body1_temperature_value,
        ) = self._create_body_panel("Body 1", "bodyOne", "01", 200)
        (
            self.body2_group,
            self.body2_visual,
            self.body2_mass_input,
            self.body2_specific_heat_input,
            self.body2_temperature_slider,
            self.body2_temperature_value,
        ) = self._create_body_panel("Body 2", "bodyTwo", "02", 20)

        self.bridge_group = QGroupBox("Connection")
        self.bridge_group.setObjectName("bridgeGroup")
        self.bridge_title = QLabel("Thermal bridge")
        self.bridge_title.setObjectName("bridgeTitle")
        self.bridge_description = QLabel("Set the shared transfer parameters.")
        self.bridge_description.setObjectName("mutedLabel")

        self.bridge_visual = QFrame()
        self.bridge_visual.setObjectName("bridgeVisual")
        self.bridge_left_label = QLabel("BODY 1")
        self.bridge_right_label = QLabel("BODY 2")
        self.bridge_arrow = QLabel("↔")
        self.bridge_arrow.setObjectName("bridgeArrow")
        self.bridge_left_label.setObjectName("bridgeEndpoint")
        self.bridge_right_label.setObjectName("bridgeEndpoint")

        self.thermal_conductivity_input = self._create_positive_input(
            " W/°C", 401.0, 100000.0
        )
        self.thermal_conductivity_label = QLabel("Thermal conductivity")
        self.thermal_conductivity_label.setObjectName("fieldLabel")
        self.thermal_conductivity_input.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.footer_status = QLabel("Ready to configure")
        self.footer_status.setObjectName("footerStatus")
        self.start_stop_button = QPushButton("Start / Stop")
        self.start_stop_button.setObjectName("startButton")
        self.start_stop_button.setCheckable(True)
        self.graphs_button = QPushButton("Graphs")
        self.graphs_button.setObjectName("secondaryButton")
        self.about_button = QPushButton("About")
        self.about_button.setObjectName("secondaryButton")

    def _create_layout(self) -> None:
        central_widget = QWidget()
        central_widget.setObjectName("centralWidget")
        self.setCentralWidget(central_widget)

        main_layout = QVBoxLayout(central_widget)
        main_layout.setContentsMargins(30, 26, 30, 24)
        main_layout.setSpacing(22)

        header_layout = QHBoxLayout()
        title_layout = QVBoxLayout()
        title_layout.setSpacing(5)
        title_layout.addWidget(self.header_title)
        title_layout.addWidget(self.header_subtitle)
        header_layout.addLayout(title_layout)
        header_layout.addStretch(1)
        header_layout.addWidget(self.header_badge, alignment=Qt.AlignmentFlag.AlignTop)
        main_layout.addLayout(header_layout)

        self.header_separator = QFrame()
        self.header_separator.setObjectName("separator")
        self.header_separator.setFrameShape(QFrame.Shape.HLine)
        main_layout.addWidget(self.header_separator)

        panels_layout = QHBoxLayout()
        panels_layout.setSpacing(18)
        panels_layout.addWidget(self.body1_group, 4)
        panels_layout.addWidget(self.bridge_group, 3)
        panels_layout.addWidget(self.body2_group, 4)
        main_layout.addLayout(panels_layout, 1)

        footer_layout = QHBoxLayout()
        footer_layout.setSpacing(10)
        footer_layout.addWidget(self.footer_status)
        footer_layout.addStretch(1)
        footer_layout.addWidget(self.start_stop_button)
        footer_layout.addWidget(self.graphs_button)
        footer_layout.addWidget(self.about_button)
        main_layout.addLayout(footer_layout)

        self._create_bridge_layout()

    def _create_bridge_layout(self) -> None:
        layout = QVBoxLayout(self.bridge_group)
        layout.setContentsMargins(18, 22, 18, 18)
        layout.setSpacing(14)
        layout.addWidget(self.bridge_title)
        layout.addWidget(self.bridge_description)

        visual_layout = QHBoxLayout(self.bridge_visual)
        visual_layout.setContentsMargins(12, 8, 12, 8)
        visual_layout.addWidget(self.bridge_left_label)
        visual_layout.addStretch(1)
        visual_layout.addWidget(self.bridge_arrow)
        visual_layout.addStretch(1)
        visual_layout.addWidget(self.bridge_right_label)
        layout.addWidget(self.bridge_visual)

        parameters_layout = QGridLayout()
        parameters_layout.setVerticalSpacing(9)
        parameters_layout.addWidget(
            self.thermal_conductivity_label,
            0,
            0,
            alignment=Qt.AlignmentFlag.AlignHCenter,
        )
        parameters_layout.addWidget(
            self.thermal_conductivity_input,
            1,
            0,
            alignment=Qt.AlignmentFlag.AlignHCenter,
        )
        layout.addLayout(parameters_layout)
        layout.addStretch(1)

    def _create_body_panel(
        self,
        title: str,
        visual_object_name: str,
        body_number: str,
        initial_temperature: int,
    ) -> tuple[QGroupBox, QFrame, QDoubleSpinBox, QDoubleSpinBox, QSlider, QLabel]:
        group = QGroupBox(title)
        group.setObjectName("bodyGroup")
        layout = QVBoxLayout(group)
        layout.setContentsMargins(20, 22, 20, 20)
        layout.setSpacing(16)

        identifier = QLabel(f"THERMAL BODY  /  {body_number}")
        identifier.setObjectName("bodyIdentifier")
        layout.addWidget(identifier)

        body_visual = QFrame()
        body_visual.setObjectName(visual_object_name)
        body_visual.setMinimumHeight(130)
        visual_layout = QVBoxLayout(body_visual)
        visual_layout.setContentsMargins(18, 14, 18, 14)
        visual_layout.addStretch(1)
        visual_name = QLabel(title.upper())
        visual_name.setObjectName("bodyVisualTitle")
        visual_hint = QLabel("SOLID BODY")
        visual_hint.setObjectName("bodyVisualHint")
        visual_layout.addWidget(visual_name)
        visual_layout.addWidget(visual_hint)
        layout.addWidget(body_visual, 1)

        temperature_header = QHBoxLayout()
        temperature_title = QLabel("Temperature")
        temperature_title.setObjectName("fieldTitle")
        temperature_value = QLabel(f"{initial_temperature} °C")
        temperature_value.setObjectName("temperatureValue")
        temperature_header.addWidget(temperature_title)
        temperature_header.addStretch(1)
        temperature_header.addWidget(temperature_value)
        layout.addLayout(temperature_header)

        temperature_slider = QSlider(Qt.Orientation.Horizontal)
        temperature_slider.setObjectName(f"{visual_object_name}TemperatureSlider")
        temperature_slider.setRange(0, 200)
        temperature_slider.setValue(initial_temperature)
        temperature_slider.setTickPosition(QSlider.TickPosition.TicksBelow)
        temperature_slider.setTickInterval(50)
        temperature_slider.setAccessibleName(f"{title} temperature")
        temperature_slider.valueChanged.connect(
            lambda value: self._update_body_display(body_visual, temperature_value, value)
        )
        layout.addWidget(temperature_slider)

        fields_layout = QGridLayout()
        fields_layout.setHorizontalSpacing(14)
        fields_layout.setVerticalSpacing(8)
        mass_label = QLabel("Mass")
        mass_label.setObjectName("fieldLabel")
        heat_capacity_label = QLabel("Specific heat capacity")
        heat_capacity_label.setObjectName("fieldLabel")
        mass_input = self._create_positive_input(" kg", 1.0, 1000000.0)
        specific_heat_input = self._create_positive_input(
            " J/(kg·°C)", 4186.0, 1000000.0
        )
        fields_layout.addWidget(mass_label, 0, 0)
        fields_layout.addWidget(heat_capacity_label, 0, 1)
        fields_layout.addWidget(mass_input, 1, 0)
        fields_layout.addWidget(specific_heat_input, 1, 1)
        layout.addLayout(fields_layout)

        return group,body_visual, mass_input, specific_heat_input, temperature_slider, temperature_value 
    def _update_body_display(self, body_visual: QFrame, temp_label: QLabel, temp: float) -> None:
        temp_label.setText(f"{temp:.1f} °C")
        red = max(0, min(255, int((temp / 200) * 255)))
        body_visual.setStyleSheet(f"background-color: rgb({red}, 0, 0);")

    def _create_positive_input(
        self, suffix: str, initial_value: float, maximum: float
    ) -> QDoubleSpinBox:
        input_box = QDoubleSpinBox()
        input_box.setRange(0.01, maximum)
        input_box.setDecimals(2)
        input_box.setSingleStep(0.1)
        input_box.setValue(initial_value)
        input_box.setSuffix(suffix)
        input_box.setKeyboardTracking(False)
        return input_box
    def open_about_window(self) -> None:
        if self.about_window is None:
            self.about_window = AboutWindow()
        self.about_window.show()
        self.about_window.raise_()
        self.about_window.activateWindow()
    def open_graph_window(self) -> None:
        if self.graph_window is None:
            self.graph_window = GraphWindow(self)
        self.graph_window.show()
        self.graph_window.raise_()
        self.graph_window.activateWindow()

    def _toggle_simulation(self, running: bool) -> None:
        if running:
            self.body1 = Body(
                self.body1_mass_input.value(),
                self.body1_specific_heat_input.value(),
                self.body1_temperature_slider.value(),
            )
            self.body2 = Body(
                self.body2_mass_input.value(),
                self.body2_specific_heat_input.value(),
                self.body2_temperature_slider.value(),
            )
            self.current_time = 0.0
            self.time_history = [0.0]
            self.body1_temp_history = [self.body1.temperature]
            self.body2_temp_history = [self.body2.temperature]
            self.start_stop_button.setText("Stop")
            self.timer.start(int(self.dt * 1000))
        else:
            self.timer.stop()
            self.start_stop_button.setText("Start")
    
    
    def _simulation_step(self) -> None:
        sigma = self.thermal_conductivity_input.value()
        i1 = sigma * (self.body2.temperature - self.body1.temperature)
        i2 = sigma * (self.body1.temperature - self.body2.temperature)
        dq1 = i1 * self.dt
        dq2 = i2 * self.dt
        t1 = self.body1.add_heat(dq1)
        t2 = self.body2.add_heat(dq2)
        self.current_time += self.dt
        self.time_history.append(round(self.current_time, 3))
        self.body1_temp_history.append(t1)
        self.body2_temp_history.append(t2)
        self._update_body_display(self.body1_visual, self.body1_temperature_value, t1)
        self._update_body_display(self.body2_visual, self.body2_temperature_value, t2)


def main() -> None:
    """Launch the main window with the shared application stylesheet."""
    app = QApplication(sys.argv)
    stylesheet_path = Path(__file__).with_name("style.css")
    try:
        app.setStyleSheet(stylesheet_path.read_text(encoding="utf-8"))
    except OSError as error:
        raise RuntimeError(f"Could not load stylesheet: {stylesheet_path}") from error

    window = MainWindow()
    window.show()
    sys.exit(app.exec())
if __name__ == "__main__":
    main()
