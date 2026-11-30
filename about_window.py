from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtGui import QPixmap
from PySide6.QtWidgets import QWidget, QLabel, QVBoxLayout

GITHUB_URL = "https://github.com/yuvald96-oss/HW5"


class AboutWindow(QWidget):

    def __init__(self):
        super().__init__()
        self.initUI()

    def initUI(self):
        self.setWindowTitle("About - Heat Transfer Simulation")
        self.setFixedWidth(520)

        layout = QVBoxLayout(self)
        layout.setSpacing(12)

        # Picture
        image_label = QLabel()
        image_path = Path(__file__).with_name("about_image.png")
        pixmap = QPixmap(str(image_path))
        image_label.setPixmap(pixmap.scaledToWidth(480, Qt.SmoothTransformation))
        image_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(image_label)

        # Title and description
        title_label = QLabel("Heat Transfer Simulation")
        title_label.setObjectName("title_label")
        title_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(title_label)

        description_label = QLabel(
            "Two bodies with different temperatures exchange heat until they "
            "reach the same temperature. Set the temperature of each body with "
            "its slider, choose its mass and heat capacity, then press Start "
            "to watch the heat flow from the hotter body to the colder one."
        )
        description_label.setWordWrap(True)
        description_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(description_label)

        course_label = QLabel("Practical Programming course - Dr. Tal Alon")
        course_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(course_label)

        # Link to the project on GitHub
        self.github_label = QLabel(f'<a href="{GITHUB_URL}">Project on GitHub</a>')
        self.github_label.setOpenExternalLinks(True)
        self.github_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(self.github_label)
