from __future__ import annotations
from pathlib import Path
from PySide6.QtCore import Qt, QUrl
from PySide6.QtGui import QDesktopServices, QKeySequence, QPixmap, QShortcut
from PySide6.QtWidgets import (QApplication, QFileDialog, QFrame, QHBoxLayout, QLabel, QMessageBox,
    QPushButton, QTextEdit, QVBoxLayout, QWidget, QInputDialog, QDialog, QScrollArea)
from steady.repositories.spark_repository import SparkRepository
from .base_page import BasePage


class DropArea(QFrame):
    def __init__(self, callback, parent=None):
        super().__init__(parent)
        self.callback = callback
        self.setAcceptDrops(True)
        self.setObjectName("card")
        layout = QVBoxLayout(self)
        label = QLabel("Drop image files here")
        label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        label.setObjectName("muted")
        layout.addWidget(label)

    def dragEnterEvent(self, event):
        if event.mimeData().hasUrls():
            event.acceptProposedAction()
        else:
            event.ignore()

    def dropEvent(self, event):
        self.callback([u.toLocalFile() for u in event.mimeData().urls() if u.isLocalFile()])
        event.acceptProposedAction()


class GalleryImageViewer(QDialog):
    """Built-in image viewer for the Steady Inspiration Gallery."""

    def __init__(self, images, current_index=0, parent=None):
        super().__init__(parent)
        self.images = [Path(image) for image in images]
        self.current_index = current_index
        self.zoom = 1.0
        self.fit_mode = True

        self.setWindowTitle("Steady — Image Viewer")
        self.resize(1000, 760)
        self.setMinimumSize(500, 400)

        layout = QVBoxLayout(self)

        self.image_label = QLabel()
        self.image_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.image_label.setBackgroundRole(
            self.image_label.backgroundRole()
        )

        self.scroll = QScrollArea()
        self.scroll.setWidget(self.image_label)
        self.scroll.setWidgetResizable(False)
        self.scroll.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.scroll, 1)

        controls = QHBoxLayout()

        self.previous_button = QPushButton("Previous")
        self.next_button = QPushButton("Next")
        self.zoom_out_button = QPushButton("−")
        self.zoom_in_button = QPushButton("+")
        self.fit_button = QPushButton("Fit to window")
        close_button = QPushButton("Close")

        self.previous_button.clicked.connect(self.previous_image)
        self.next_button.clicked.connect(self.next_image)
        self.zoom_out_button.clicked.connect(lambda: self.change_zoom(0.8))
        self.zoom_in_button.clicked.connect(lambda: self.change_zoom(1.25))
        self.fit_button.clicked.connect(self.fit_image)
        close_button.clicked.connect(self.accept)

        for button in (
            self.previous_button, self.next_button,
            self.zoom_out_button, self.zoom_in_button,
            self.fit_button, close_button
        ):
            controls.addWidget(button)

        layout.addLayout(controls)
        self.load_image()

    def load_image(self):
        if not self.images:
            self.image_label.setText("No images available")
            return

        path = self.images[self.current_index]
        pixmap = QPixmap(str(path))

        if pixmap.isNull():
            self.image_label.setText("Unable to display this image.")
            return

        self.original_pixmap = pixmap
        self.setWindowTitle(
            f"Steady — Image Viewer ({self.current_index + 1}/{len(self.images)})"
        )
        self.previous_button.setEnabled(self.current_index > 0)
        self.next_button.setEnabled(self.current_index < len(self.images) - 1)
        self.fit_image()

    def fit_image(self):
        if not hasattr(self, "original_pixmap"):
            return

        viewport = self.scroll.viewport().size()
        if viewport.width() <= 0 or viewport.height() <= 0:
            return

        self.fit_mode = True
        self.zoom = min(
            viewport.width() / self.original_pixmap.width(),
            viewport.height() / self.original_pixmap.height()
        )
        self._render_image()

    def change_zoom(self, factor):
        if not hasattr(self, "original_pixmap"):
            return

        if self.fit_mode:
            self.fit_mode = False
        self.zoom = max(0.1, min(self.zoom * factor, 8.0))
        self._render_image()

    def _render_image(self):
        size = self.original_pixmap.size() * self.zoom
        scaled = self.original_pixmap.scaled(
            size,
            Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.SmoothTransformation
        )
        self.image_label.setPixmap(scaled)
        self.image_label.resize(scaled.size())

    def previous_image(self):
        if self.current_index > 0:
            self.current_index -= 1
            self.load_image()

    def next_image(self):
        if self.current_index < len(self.images) - 1:
            self.current_index += 1
            self.load_image()

    def resizeEvent(self, event):
        super().resizeEvent(event)
        if self.fit_mode:
            self.fit_image()


class SparkSpacePage(BasePage):
    def __init__(self, database, parent=None):
        super().__init__("The Spark Space",
            "A personal space for inspiration, meaningful images, and words worth keeping.", parent)
        self.repo = SparkRepository(database)
        self._build()
        self.refresh()
        self._paste_shortcut = QShortcut(QKeySequence.StandardKey.Paste, self)
        self._paste_shortcut.activated.connect(self.paste_image)

    def _build(self):
        # Top row: permanent ADHD guide + personal inspiration gallery.
        top_row = QHBoxLayout()
        top_row.setSpacing(14)

        # ADHD Field Guide
        guide_card = QFrame()
        guide_card.setObjectName("card")
        guide_card.setMinimumHeight(500)
        gl = QVBoxLayout(guide_card)

        heading = QLabel("ADHD Field Guide")
        heading.setStyleSheet("font-size: 15pt; font-weight: 800;")
        gl.addWidget(heading)

        guide_path = Path(__file__).resolve().parents[2] / "assets" / "adhd_field_guide.png"
        self.guide_label = QLabel()
        self.guide_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.guide_label.setMinimumHeight(440)
        self.guide_label.setObjectName("muted")

        if guide_path.is_file():
            pix = QPixmap(str(guide_path))
            if not pix.isNull():
                self.guide_label.setPixmap(
                    pix.scaled(
                        920, 520,
                        Qt.AspectRatioMode.KeepAspectRatio,
                        Qt.TransformationMode.SmoothTransformation
                    )
                )
            else:
                self.guide_label.setText("The ADHD Field Guide image could not be loaded.")
        else:
            self.guide_label.setText(
                "Add the permanent infographic at "
                "src/steady/assets/adhd_field_guide.png to display it here."
            )

        gl.addWidget(self.guide_label, 1)
        top_row.addWidget(guide_card, 2)

        # Inspiration Gallery
        gallery_card = QFrame()
        gallery_card.setObjectName("card")
        gallery_card.setMinimumHeight(500)
        layout = QVBoxLayout(gallery_card)

        toolbar = QHBoxLayout()
        title = QLabel("Inspiration Gallery")
        title.setStyleSheet("font-size: 15pt; font-weight: 800;")

        add = QPushButton("Add images")
        add.setObjectName("primaryButton")
        add.clicked.connect(self.choose_images)

        paste = QPushButton("Paste image")
        paste.setObjectName("subtleButton")
        paste.clicked.connect(self.paste_image)

        toolbar.addWidget(title)
        toolbar.addStretch(1)
        toolbar.addWidget(paste)
        toolbar.addWidget(add)
        layout.addLayout(toolbar)

        hint = QLabel(
            "Drag and drop, paste from clipboard, or choose files. "
            "Your originals are copied, not moved."
        )
        hint.setObjectName("muted")
        hint.setWordWrap(True)
        layout.addWidget(hint)

        drop_area = DropArea(self.add_files)
        drop_area.setMinimumHeight(110)
        layout.addWidget(drop_area)

        self.gallery = QHBoxLayout()
        layout.addLayout(self.gallery, 1)

        top_row.addWidget(gallery_card, 1)
        self.layout.addLayout(top_row)

        # Words That Move You: full width below the top row.
        quotes_card = QFrame()
        quotes_card.setObjectName("card")
        ql = QVBoxLayout(quotes_card)

        qtitle = QLabel("Words That Move You")
        qtitle.setStyleSheet("font-size: 15pt; font-weight: 800;")
        ql.addWidget(qtitle)

        self.quote_input = QTextEdit()
        self.quote_input.setAcceptRichText(False)
        self.quote_input.setMaximumHeight(90)
        self.quote_input.setPlaceholderText(
            "Write a quote or reminder you want to keep…"
        )
        ql.addWidget(self.quote_input)

        save = QPushButton("Save quote")
        save.setObjectName("primaryButton")
        save.clicked.connect(self.save_quote)
        ql.addWidget(save, alignment=Qt.AlignmentFlag.AlignRight)

        self.quotes = QVBoxLayout()
        ql.addLayout(self.quotes)

        self.layout.addWidget(quotes_card)
        self.layout.addStretch(1)

    def choose_images(self):
        files, _ = QFileDialog.getOpenFileNames(
            self,
            "Add inspiration images",
            str(Path.home()),
            "All files (*)"
        )
        if files:
            self.add_files(files)

    def add_files(self, files):
        for file in files:
            try:
                self.repo.add_image(file)
            except (ValueError, OSError) as exc:
                QMessageBox.warning(self, "Could not add image", str(exc))
        self.refresh_gallery()

    def paste_image(self):
        clipboard = QApplication.clipboard()
        mime = clipboard.mimeData()

        # Case 1: An actual image was copied from an editor or browser.
        if mime.hasImage():
            image = clipboard.image()
            if not image.isNull():
                temp = self.repo.image_dir / "clipboard-temporary.png"
                if not image.save(str(temp), "PNG"):
                    QMessageBox.warning(
                        self, "Paste failed",
                        "Could not save the clipboard image."
                    )
                    return
                try:
                    self.repo.add_image(temp)
                except (ValueError, OSError) as exc:
                    QMessageBox.warning(self, "Paste failed", str(exc))
                finally:
                    temp.unlink(missing_ok=True)
                self.refresh_gallery()
                return

        # Case 2: Image files were copied from the file manager.
        if mime.hasUrls():
            files = [
                url.toLocalFile()
                for url in mime.urls()
                if url.isLocalFile()
            ]
            if files:
                self.add_files(files)
                return

        QMessageBox.information(
            self, "No image copied",
            "Copy an image or image file first, then select Paste image."
        )

    def save_quote(self):
        try:
            self.repo.add_quote(self.quote_input.toPlainText())
            self.quote_input.clear()
            self.refresh_quotes()
        except ValueError as exc:
            QMessageBox.warning(self, "Could not save quote", str(exc))

    def _clear(self, layout):
        while layout.count():
            item = layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

    def refresh(self):
        self.refresh_gallery()
        self.refresh_quotes()

    def refresh_gallery(self):
        self._clear(self.gallery)
        records = self.repo.list_images()
        if not records:
            label = QLabel("Your gallery is empty. Add an image that inspires you.")
            label.setObjectName("muted")
            self.gallery.addWidget(label)
            return
        for rec in records:
            path = self.repo.image_dir / Path(rec["filename"]).name
            card = QFrame()
            card.setObjectName("card")
            cl = QVBoxLayout(card)
            preview = QLabel()
            preview.setAlignment(Qt.AlignmentFlag.AlignCenter)
            pix = QPixmap(str(path))
            if not pix.isNull():
                preview.setPixmap(pix.scaled(180, 130, Qt.AspectRatioMode.KeepAspectRatio,
                                             Qt.TransformationMode.SmoothTransformation))
            else:
                preview.setText("Image unavailable")
            cl.addWidget(preview)
            buttons = QHBoxLayout()
            open_button = QPushButton("Open")
            open_button.setObjectName("subtleButton")
            open_button.clicked.connect(lambda _=False, p=path: self.open_gallery_image(p))
            remove = QPushButton("Delete")
            remove.setObjectName("subtleButton")
            remove.clicked.connect(lambda _=False, i=rec["id"]: self.delete_image(i))
            buttons.addWidget(open_button)
            buttons.addWidget(remove)
            cl.addLayout(buttons)
            self.gallery.addWidget(card)
        self.gallery.addStretch(1)

    def open_gallery_image(self, selected_path):
        records = self.repo.list_images()
        paths = [
            self.repo.image_dir / record["filename"]
            for record in records
        ]

        selected_path = Path(selected_path)
        try:
            index = paths.index(selected_path)
        except ValueError:
            index = 0

        viewer = GalleryImageViewer(paths, index, self)
        viewer.exec()

    def delete_image(self, image_id):
        answer = QMessageBox.question(self, "Delete image?", "Remove this image from your gallery?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.Cancel,
            QMessageBox.StandardButton.Cancel)
        if answer == QMessageBox.StandardButton.Yes:
            self.repo.delete_image(image_id)
            self.refresh_gallery()

    def refresh_quotes(self):
        self._clear(self.quotes)
        records = self.repo.list_quotes()
        for rec in records:
            row = QFrame()
            row.setObjectName("card")
            rl = QHBoxLayout(row)
            label = QLabel(rec["text"])
            label.setWordWrap(True)
            label.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
            rl.addWidget(label, 1)
            edit = QPushButton("Edit")
            edit.setObjectName("subtleButton")
            edit.clicked.connect(lambda _=False, r=rec: self.edit_quote(r))
            delete = QPushButton("Delete")
            delete.setObjectName("subtleButton")
            delete.clicked.connect(lambda _=False, i=rec["id"]: self.delete_quote(i))
            rl.addWidget(edit)
            rl.addWidget(delete)
            self.quotes.addWidget(row)
        if not records:
            empty = QLabel("Your saved words will appear here.")
            empty.setObjectName("muted")
            self.quotes.addWidget(empty)

    def edit_quote(self, rec):
        value, ok = QInputDialog.getMultiLineText(self, "Edit quote", "Quote", rec["text"])
        if ok:
            try:
                self.repo.update_quote(rec["id"], value)
                self.refresh_quotes()
            except ValueError as exc:
                QMessageBox.warning(self, "Could not update quote", str(exc))

    def delete_quote(self, quote_id):
        answer = QMessageBox.question(self, "Delete quote?", "Delete this saved quote?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.Cancel,
            QMessageBox.StandardButton.Cancel)
        if answer == QMessageBox.StandardButton.Yes:
            self.repo.delete_quote(quote_id)
            self.refresh_quotes()
