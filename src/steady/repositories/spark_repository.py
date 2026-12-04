from __future__ import annotations
from PySide6.QtGui import QImageReader
from pathlib import Path
from typing import Any
import shutil
import uuid
from steady.database import Database


class SparkRepository:
    def __init__(self, database: Database) -> None:
        self.database = database
        self.image_dir = database.path.parent / "spark_space_images"
        self.image_dir.mkdir(parents=True, exist_ok=True)

    def list_images(self) -> list[dict[str, Any]]:
        return [dict(r) for r in self.database.fetch_all(
            "SELECT id, filename, created_at FROM spark_images ORDER BY id DESC")]

    def add_image(self, source: str | Path) -> dict[str, Any]:
        src = Path(source).expanduser()

        if not src.is_file():
            raise ValueError("The selected image does not exist.")

        reader = QImageReader(str(src))
        reader.setDecideFormatFromContent(True)

        if not reader.canRead():
            raise ValueError(
                "Steady could not decode this image. It may be corrupted "
                "or its format may not be supported by the installed Qt plugins."
            )

        detected_format = bytes(reader.format()).decode(
            "ascii", errors="ignore"
        ).lower()

        extensions = {
            "jpeg": ".jpg",
            "jpg": ".jpg",
            "tiff": ".tif",
            "tif": ".tif",
            "svg+xml": ".svg",
        }
        extension = extensions.get(
            detected_format, "." + detected_format
        )

        if not detected_format or not extension[1:].isalnum():
            raise ValueError("Steady could not identify a supported image format.")

        filename = uuid.uuid4().hex + extension
        target = self.image_dir / filename
        shutil.copy2(src, target)

        try:
            image_id = self.database.execute(
                "INSERT INTO spark_images(filename) VALUES (?)",
                (filename,)
            )
        except Exception:
            target.unlink(missing_ok=True)
            raise

        return {"id": image_id, "filename": filename, "path": str(target)}

    def delete_image(self, image_id: int) -> bool:
        rows = self.database.fetch_all("SELECT filename FROM spark_images WHERE id = ?", (int(image_id),))
        if not rows:
            return False
        filename = Path(str(rows[0]["filename"])).name
        self.database.execute("DELETE FROM spark_images WHERE id = ?", (int(image_id),))
        (self.image_dir / filename).unlink(missing_ok=True)
        return True

    def list_quotes(self) -> list[dict[str, Any]]:
        return [dict(r) for r in self.database.fetch_all(
            "SELECT id, text, created_at FROM spark_quotes ORDER BY id DESC")]

    def add_quote(self, text: str) -> int:
        value = str(text).strip()
        if not value or len(value) > 2000:
            raise ValueError("A quote must contain 1–2000 characters.")
        return self.database.execute("INSERT INTO spark_quotes(text) VALUES (?)", (value,))

    def update_quote(self, quote_id: int, text: str) -> bool:
        value = str(text).strip()
        if not value or len(value) > 2000:
            raise ValueError("A quote must contain 1–2000 characters.")
        self.database.execute("UPDATE spark_quotes SET text = ? WHERE id = ?", (value, int(quote_id)))
        return True

    def delete_quote(self, quote_id: int) -> bool:
        self.database.execute("DELETE FROM spark_quotes WHERE id = ?", (int(quote_id),))
        return True
