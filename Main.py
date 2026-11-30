from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QApplication, QWidget, QLabel, QPushButton, QSlider, QDoubleSpinBox,
    QGroupBox, QFrame, QVBoxLayout, QHBoxLayout, QFormLayout,
)

from about_window import AboutWindow
from graph_window import GraphWindow

# Slider range for the temperatures (the body itself is only limited to 0 and up)
MIN_TEMPERATURE = 0
MAX_TEMPERATURE = 200


class HeatTransfer(QWidget):

    def __init__(self):
        super().__init__()
        self.about_window = AboutWindow()
        self.graph_window = GraphWindow(self)
        # add other window variables here
        # add other needed variables
        # initialize the timer
        self.setupUI()

    def setupUI(self):
        self.setWindowTitle("Heat Transfer Simulation")
        self.setMinimumSize(720, 460)

        main_layout = QVBoxLayout(self)

        title_label = QLabel("Heat Transfer Between Two Bodies")
        title_label.setObjectName("title_label")
        title_label.setAlignment(Qt.AlignCenter)
        main_layout.addWidget(title_label)

        # The two bodies, side by side
        bodies_layout = QHBoxLayout()
        left_panel = self.create_body_panel("Body 1 (left)", 150, 5.0, 900.0)
        right_panel = self.create_body_panel("Body 2 (right)", 30, 5.0, 900.0)
        (self.left_body_group, self.left_color_frame, self.left_temperature_slider,
         self.left_temperature_display, self.left_mass_spinbox,
         self.left_heat_capacity_spinbox) = left_panel
        (self.right_body_group, self.right_color_frame, self.right_temperature_slider,
         self.right_temperature_display, self.right_mass_spinbox,
         self.right_heat_capacity_spinbox) = right_panel
        bodies_layout.addWidget(self.left_body_group)
        bodies_layout.addWidget(self.right_body_group)
        main_layout.addLayout(bodies_layout)

        # Buttons
        buttons_layout = QHBoxLayout()
        self.start_stop_button = QPushButton("Start")
        self.start_stop_button.setCheckable(True)      # toggle button (two states)
        self.start_stop_button.setMinimumHeight(40)
        self.about_button = QPushButton("About")
        self.about_button.setMinimumHeight(40)
        self.graph_button = QPushButton("Graphs")
        self.graph_button.setMinimumHeight(40)
        buttons_layout.addWidget(self.start_stop_button, 2)
        buttons_layout.addWidget(self.about_button, 1)
        buttons_layout.addWidget(self.graph_button, 1)
        main_layout.addLayout(buttons_layout)

        # Signals
        self.left_temperature_slider.valueChanged.connect(self.left_temperature_changed)
        self.right_temperature_slider.valueChanged.connect(self.right_temperature_changed)
        self.start_stop_button.toggled.connect(self.start_stop_button_method)
        self.about_button.clicked.connect(self.open_about_window)
        self.graph_button.clicked.connect(self.open_graph_window)

    def create_body_panel(self, title, start_temperature, start_mass, start_heat_capacity):
        """Builds the group box of one body and returns it with its widgets."""
        group = QGroupBox(title)
        layout = QVBoxLayout(group)

        # Shows the body (its color will follow the temperature later)
        color_frame = QFrame()
        color_frame.setObjectName("body_color_frame")
        color_frame.setMinimumHeight(110)
        layout.addWidget(color_frame)

        # Temperature: slider changes it, the number is read only
        temperature_slider = QSlider(Qt.Horizontal)
        temperature_slider.setRange(MIN_TEMPERATURE, MAX_TEMPERATURE)
        temperature_slider.setValue(start_temperature)

        temperature_display = QDoubleSpinBox()
        temperature_display.setRange(MIN_TEMPERATURE, MAX_TEMPERATURE)
        temperature_display.setDecimals(2)
        temperature_display.setSuffix(" °C")
        temperature_display.setValue(start_temperature)
        temperature_display.setReadOnly(True)
        temperature_display.setButtonSymbols(QDoubleSpinBox.NoButtons)

        form = QFormLayout()
        form.addRow("Temperature:", temperature_display)
        layout.addLayout(form)
        layout.addWidget(temperature_slider)

        # Physical properties
        mass_spinbox = QDoubleSpinBox()
        mass_spinbox.setRange(0.001, 1000.0)
        mass_spinbox.setDecimals(3)
        mass_spinbox.setSingleStep(0.5)
        mass_spinbox.setSuffix(" kg")
        mass_spinbox.setValue(start_mass)

        heat_capacity_spinbox = QDoubleSpinBox()
        heat_capacity_spinbox.setRange(0.01, 10000.0)
        heat_capacity_spinbox.setDecimals(2)
        heat_capacity_spinbox.setSingleStep(10.0)
        heat_capacity_spinbox.setSuffix(" J/(kg·°C)")
        heat_capacity_spinbox.setValue(start_heat_capacity)

        properties_form = QFormLayout()
        properties_form.addRow("Mass:", mass_spinbox)
        properties_form.addRow("Heat capacity:", heat_capacity_spinbox)
        layout.addLayout(properties_form)

        return (group, color_frame, temperature_slider, temperature_display,
                mass_spinbox, heat_capacity_spinbox)

    def left_temperature_changed(self, value):
        # TODO (stage 3): update the number and the color of the left body
        pass

    def right_temperature_changed(self, value):
        # TODO (stage 3): update the number and the color of the right body
        pass

    def start_stop_button_method(self, is_pressed):
        # TODO (stage 3): pressed - create the bodies and start the timer
        #                 depressed - stop the timer
        pass

    def open_about_window(self):
        self.about_window.show()

    def open_graph_window(self):
        self.graph_window.show()

    def closeEvent(self, event):
        # close the other windows together with the main window
        self.about_window.close()
        self.graph_window.close()

    # other methods will come here


if __name__ == "__main__":
    app = QApplication()
    style_file = Path(__file__).with_name("style.qss")
    if style_file.exists():
        app.setStyleSheet(style_file.read_text(encoding="utf-8"))
    window = HeatTransfer()
    window.show()
    app.exec()
