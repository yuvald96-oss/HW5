import csv
import os
from datetime import datetime
from pathlib import Path

from PySide6.QtWidgets import (
    QWidget, QLabel, QPushButton, QComboBox, QVBoxLayout, QHBoxLayout,
    QMessageBox,
)
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg
from matplotlib.figure import Figure


class GraphWindow(QWidget):

    def __init__(self, main_window=None):
        super().__init__()
        self.main_window = main_window    # remember who the main window is
        self.initUI()

    def initUI(self):
        self.setWindowTitle("Temperature Graphs")
        self.setMinimumSize(760, 560)

        main_layout = QVBoxLayout(self)

        # Controls row: choose a body and the three buttons
        controls_layout = QHBoxLayout()
        controls_layout.addWidget(QLabel("Body to plot:"))

        self.body_combobox = QComboBox()
        self.body_combobox.addItems(["Body 1 (left)", "Body 2 (right)"])
        controls_layout.addWidget(self.body_combobox)
        controls_layout.addStretch()

        self.plot_button = QPushButton("Plot")
        self.clear_button = QPushButton("Clear")
        self.export_button = QPushButton("Export to CSV")
        for button in (self.plot_button, self.clear_button, self.export_button):
            button.setMinimumHeight(36)
            controls_layout.addWidget(button)
        main_layout.addLayout(controls_layout)

        # The graph area
        self.figure = Figure(figsize=(7, 4.5), dpi=100)
        self.canvas = FigureCanvasQTAgg(self.figure)
        self.axes = self.figure.add_subplot(1, 1, 1)
        self.style_axes()
        main_layout.addWidget(self.canvas)

        # Signals
        self.plot_button.clicked.connect(self.plot_clicked)
        self.clear_button.clicked.connect(self.clear_clicked)
        self.export_button.clicked.connect(self.export_clicked)

    def style_axes(self):
        """Titles, labels and a clean look. Call it again after clearing the axes."""
        self.axes.set_title("Temperature as a function of time", fontsize=14,
                            color=(0.2, 0.2, 0.2))
        self.axes.set_xlabel("Time [s]")
        self.axes.set_ylabel("Temperature [°C]")
        self.axes.grid(True, color=(0.9, 0.9, 0.9))
        self.axes.spines["top"].set_visible(False)
        self.axes.spines["right"].set_visible(False)
        self.figure.tight_layout()

    def _get_history(self):
        """Copies of the main window's lists (the simulation may still be adding to them)."""
        if self.main_window is None:
            return [], [], []
        n = min(len(self.main_window.time_history),
                len(self.main_window.body1_temp_history),
                len(self.main_window.body2_temp_history))
        return (list(self.main_window.time_history[:n]),
                list(self.main_window.body1_temp_history[:n]),
                list(self.main_window.body2_temp_history[:n]))

    def plot_clicked(self):
        """Add the selected body's temperature to the graph (does not erase earlier lines)."""
        times, temps1, temps2 = self._get_history()
        if not times:
            QMessageBox.warning(self, "No data",
                                "There is no data yet. Run the simulation first.")
            return

        if self.body_combobox.currentIndex() == 0:
            temps, label, color = temps1, "Body 1 (left)", "tab:blue"
        else:
            temps, label, color = temps2, "Body 2 (right)", "tab:red"

        # set_ylim/set_xlim turn autoscaling off, so turn it back on before adding a line
        self.axes.autoscale(enable=True)
        self.axes.plot(times, temps, label=label, color=color, linewidth=2)
        self.axes.set_xlim(left=0)
        self.axes.set_ylim(bottom=0)      # the Y axis starts from 0
        self.axes.legend()
        self.canvas.draw()

    def clear_clicked(self):
        self.axes.clear()
        self.style_axes()
        self.canvas.draw()

    def export_clicked(self):
        """Save time, temperature 1, temperature 2 to a CSV file and open it in Excel."""
        times, temps1, temps2 = self._get_history()
        if not times:
            QMessageBox.warning(self, "No data",
                                "There is no data to export. Run the simulation first.")
            return

        # A unique name (date and time), so a file already open in Excel is never overwritten
        file_name = datetime.now().strftime("temperatures_%Y-%m-%d_%H-%M-%S.csv")
        file_path = Path(__file__).resolve().parent / file_name

        try:
            with open(file_path, "w", newline="", encoding="utf-8") as csv_file:
                writer = csv.writer(csv_file)
                writer.writerow(["Time [s]", "Temperature 1 [C]", "Temperature 2 [C]"])
                for t, temp1, temp2 in zip(times, temps1, temps2):
                    writer.writerow([round(t, 4), round(temp1, 4), round(temp2, 4)])
        except OSError as error:
            QMessageBox.critical(self, "Export failed",
                                 f"Could not write the file:\n{file_path}\n\n{error}")
            return

        try:
            os.startfile(file_path)       # Windows: opens the file in Excel
        except (OSError, AttributeError) as error:
            QMessageBox.information(self, "File saved",
                                    f"The file was saved to:\n{file_path}\n\n"
                                    f"but could not be opened automatically:\n{error}")
