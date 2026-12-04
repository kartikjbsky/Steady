from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtGui import QPixmap
from PySide6.QtWidgets import QLabel, QVBoxLayout, QWidget


class WelcomeScreen(QWidget):
    """Steady welcome page with the supplied transparent quote artwork."""

    BACKGROUND = "#BDAA86"

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setObjectName("steadyWelcomeScreen")
        self.setStyleSheet(
            f"QWidget#steadyWelcomeScreen {{ background-color: {self.BACKGROUND}; }}"
            "QLabel { background: transparent; border: none; }"
        )

        layout = QVBoxLayout(self)
        layout.setContentsMargins(34, 20, 34, 24)
        layout.setSpacing(12)
        layout.addStretch(1)

        self.logo_label = QLabel()
        self.logo_label.setAccessibleName("Steady logo")
        self.logo_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.logo_label.setFixedHeight(170)

        assets = Path(__file__).resolve().parents[1] / "assets"
        self.logo_pixmap = QPixmap(str(assets / "steady_welcome_logo.png"))
        if not self.logo_pixmap.isNull():
            self.logo_label.setPixmap(
                self.logo_pixmap.scaled(
                    170, 170,
                    Qt.AspectRatioMode.KeepAspectRatio,
                    Qt.TransformationMode.SmoothTransformation,
                )
            )
        else:
            self.logo_label.setText("Steady")
            self.logo_label.setStyleSheet("color: #63391F; font-size: 27pt; font-weight: 900;")
        layout.addWidget(self.logo_label, alignment=Qt.AlignmentFlag.AlignHCenter)

        self.quote_label = QLabel()
        self.quote_label.setObjectName("fearlessQuoteArtwork")
        self.quote_label.setAccessibleName(
            "One who stands fearless in the face of defeat is the one who is truly undefeated."
        )
        self.quote_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.quote_label.setMinimumHeight(180)
        self.quote_pixmap = QPixmap(str(assets / "fearless_quote.png"))
        layout.addWidget(self.quote_label, alignment=Qt.AlignmentFlag.AlignHCenter)

        layout.addStretch(2)
        self._fit_quote_artwork()

    def resizeEvent(self, event) -> None:
        super().resizeEvent(event)
        self._fit_quote_artwork()

    def _fit_quote_artwork(self) -> None:
        if self.quote_pixmap.isNull() or not hasattr(self, "quote_label"):
            return
        available_width = max(300, int(self.width() * 0.95))
        available_height = max(160, int(self.height() * 0.52))
        scaled = self.quote_pixmap.scaled(
            available_width,
            available_height,
            Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.SmoothTransformation,
        )
        self.quote_label.setPixmap(scaled)
        self.quote_label.setFixedSize(scaled.size())
