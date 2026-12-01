import math
from pathlib import Path

from PySide6.QtCore import QTimer, Qt
from PySide6.QtWidgets import (
    QApplication, QWidget, QLabel, QPushButton, QSlider, QDoubleSpinBox,
    QGroupBox, QFrame, QVBoxLayout, QHBoxLayout, QFormLayout,
)

from about_window import AboutWindow
from graph_window import GraphWindow
from Body import Body

# Slider range for the temperatures (the body itself is only limited to 0 and up)
MIN_TEMPERATURE = 0
MAX_TEMPERATURE = 200


class HeatTransfer(QWidget):

    def __init__(self):
        super().__init__()
        self.about_window = AboutWindow()
        self.graph_window = GraphWindow(self)
        self.i_heat = 1.23
        self.dt = 0.1
        self.elapsed_time = 0.0
        # Stop the simulation once the bodies are this close (in °C)
        self.equilibrium_threshold = 0.1
        self.body1 = None
        self.body2 = None
        self.heater1_power = 0.0
        self.heater2_power = 0.0

        self.time_history = []
        self.body1_temp_history = []
        self.body2_temp_history = []

        self.timer = QTimer(self)
        self.timer.setInterval(100)
        self.timer.timeout.connect(self.timer_method)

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
         self.left_heat_capacity_spinbox, self.left_heater_power_spinbox) = left_panel
        (self.right_body_group, self.right_color_frame, self.right_temperature_slider,
         self.right_temperature_display, self.right_mass_spinbox,
         self.right_heat_capacity_spinbox, self.right_heater_power_spinbox) = right_panel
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

        # Heater: extra heat added to this body every second (bonus)
        heater_power_spinbox = QDoubleSpinBox()
        heater_power_spinbox.setRange(0.0, 1000.0)
        heater_power_spinbox.setDecimals(1)
        heater_power_spinbox.setSingleStep(10.0)
        heater_power_spinbox.setSuffix(" W")
        heater_power_spinbox.setValue(0.0)

        properties_form = QFormLayout()
        properties_form.addRow("Mass:", mass_spinbox)
        properties_form.addRow("Heat capacity:", heat_capacity_spinbox)
        properties_form.addRow("Heater power:", heater_power_spinbox)
        layout.addLayout(properties_form)

        return (group, color_frame, temperature_slider, temperature_display,
                mass_spinbox, heat_capacity_spinbox, heater_power_spinbox)

    def left_temperature_changed(self, value):
        temp = float(self.left_temperature_slider.value())
        self.left_temperature_display.setValue(temp)
        self._update_body_color(self.left_color_frame, temp)

    def right_temperature_changed(self, value):
        temp = float(self.right_temperature_slider.value())
        self.right_temperature_display.setValue(temp)
        self._update_body_color(self.right_color_frame, temp)

    def start_stop_button_method(self, is_pressed):
        if self.start_stop_button.isChecked():
            # יצירת אובייקטים חדשים של Body עם הערכים הנוכחיים מהמסך
            t1 = self.left_temperature_display.value()
            t2 = self.right_temperature_display.value()
            self.body1 = Body(
                mass=self.left_mass_spinbox.value(),
                heat_capacity=self.left_heat_capacity_spinbox.value(),
                temperature=t1,
            )
            self.body2 = Body(
                mass=self.right_mass_spinbox.value(),
                heat_capacity=self.right_heat_capacity_spinbox.value(),
                temperature=t2,
            )
            # Heater power of each body in watts (J added per second)
            self.heater1_power = self.left_heater_power_spinbox.value()
            self.heater2_power = self.right_heater_power_spinbox.value()
            # Start a fresh recording from time 0
            self.elapsed_time = 0.0
            self.time_history.clear()
            self.body1_temp_history.clear()
            self.body2_temp_history.clear()
            self._record_history()

            self.start_stop_button.setText("Stop")
            self._set_inputs_enabled(False)
            self.timer.start()
        else:
            self.timer.stop()
            self.start_stop_button.setText("Start")
            self._set_inputs_enabled(True)

    def timer_method(self):
        sigma = self.i_heat

        # Each step shrinks the gap by a factor (1 - k), where
        # k = sigma * step * (1/C1 + 1/C2). If k > 1 the temperatures overshoot,
        # if k > 2 they blow up, so split dt into small sub-steps with k <= 0.5.
        c1 = self.body1.mass * self.body1.heat_capacity
        c2 = self.body2.mass * self.body2.heat_capacity
        k = sigma * self.dt * (1 / c1 + 1 / c2)
        sub_steps = max(1, math.ceil(k / 0.5))
        step = self.dt / sub_steps

        for _ in range(sub_steps):
            t1 = self.body1.temperature
            t2 = self.body2.temperature
            i1 = sigma * (t2 - t1)
            i2 = sigma * (t1 - t2)
            # Heat from the other body plus heat from the heater (P * step)
            self.body1.add_heat(i1 * step + self.heater1_power * step)
            self.body2.add_heat(i2 * step + self.heater2_power * step)

        new_t1 = self.body1.temperature
        new_t2 = self.body2.temperature

        self.left_temperature_slider.blockSignals(True)
        self.right_temperature_slider.blockSignals(True)
        self.left_temperature_slider.setValue(int(round(new_t1)))
        self.right_temperature_slider.setValue(int(round(new_t2)))
        self.left_temperature_slider.blockSignals(False)
        self.right_temperature_slider.blockSignals(False)

        self.left_temperature_display.setValue(new_t1)
        self.right_temperature_display.setValue(new_t2)
        self._update_body_color(self.left_color_frame, new_t1)
        self._update_body_color(self.right_color_frame, new_t2)

        # Record the data for the graph window
        self.elapsed_time += self.dt
        self._record_history()

        # Automatic stop. Releasing the button runs start_stop_button_method,
        # which stops the timer and re-enables the inputs.
        # 1) A heater keeps adding energy, so a body can pass the maximum the
        #    slider, display and color can show - stop when it gets there.
        reached_max = max(new_t1, new_t2) >= MAX_TEMPERATURE
        # 2) Thermal equilibrium only exists without heaters (with a heater the
        #    temperatures keep rising and the gap does not go to 0). The gap
        #    only approaches 0, so compare with a threshold instead of ==.
        heaters_off = self.heater1_power == 0 and self.heater2_power == 0
        reached_equilibrium = (heaters_off and
                               abs(new_t1 - new_t2) < self.equilibrium_threshold)
        if reached_max or reached_equilibrium:
            self.start_stop_button.setChecked(False)

    def _record_history(self):
        self.time_history.append(self.elapsed_time)
        self.body1_temp_history.append(self.body1.temperature)
        self.body2_temp_history.append(self.body2.temperature)

    def open_about_window(self):
        self.about_window.show()

    def open_graph_window(self):
        self.graph_window.show()

    def closeEvent(self, event):
        # close the other windows together with the main window
        self.about_window.close()
        self.graph_window.close()

    def _set_inputs_enabled(self, enabled):
        """Locks/unlocks the body inputs while the simulation is running."""
        for widget in (self.left_temperature_slider, self.right_temperature_slider,
                       self.left_mass_spinbox, self.right_mass_spinbox,
                       self.left_heat_capacity_spinbox, self.right_heat_capacity_spinbox,
                       self.left_heater_power_spinbox, self.right_heater_power_spinbox):
            widget.setEnabled(enabled)

    def _update_body_color(self, frame, temperature):
        clamped_temp = max(0.0, min(200.0, float(temperature)))
        red_value = int((clamped_temp / 200.0) * 255)
        frame.setStyleSheet(
            f"background-color: rgb({red_value}, 0, 0); "
            "border: 2px solid #475569; border-radius: 4px;"
        )


if __name__ == "__main__":
    app = QApplication()
    style_file = Path(__file__).with_name("style.qss")
    if style_file.exists():
        app.setStyleSheet(style_file.read_text(encoding="utf-8"))
    window = HeatTransfer()
    window.show()
    app.exec()
