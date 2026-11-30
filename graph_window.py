from PySide6.QtWidgets import (
    QWidget, QLabel, QPushButton, QComboBox, QVBoxLayout, QHBoxLayout,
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

    def plot_clicked(self):
        # TODO (stage 4): add the selected body's temperature to the graph
        pass

    def clear_clicked(self):
        # TODO (stage 4): clear the graph
        pass

    def export_clicked(self):
        # TODO (stage 4): save time, temperature 1, temperature 2 to a CSV
        #                 file and open it in Excel
        pass
